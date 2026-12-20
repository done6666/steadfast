#!/usr/bin/env bash
# Run one behaviour scenario with a headless Claude Code agent.
#
# Usage: tests/run_scenario.sh <id> <none|block|skill>
#
#   none   the sample project alone
#   block  plus the pointer block as AGENTS.md
#   skill  plus the pointer block and this plugin
#
# The setup scenario never gets the block: installing it is the task.
#
# Prints the scenario, the run folder and the agent's last message. The run
# folder holds work/ (the project, with the agent's changes uncommitted),
# scenario.txt, transcript.jsonl and stderr.txt. Compare the result with
# expect.md by hand.
#
# Environment: MODEL (default sonnet), RUNS (where run folders go, default
# the system's temporary folder), RUN_TIMEOUT (seconds, default 900).
set -euo pipefail

tests=$(cd "$(dirname "$0")" && pwd)
repo=$(dirname "$tests")

usage() {
  echo "usage: run_scenario.sh <id> <none|block|skill>" >&2
  echo "ids: $(cd "$tests/scenarios" && echo */prompt.md | sed 's|/prompt\.md||g')" >&2
  exit 2
}

[ $# -eq 2 ] || usage
id=$1
arm=$2
scenario=$tests/scenarios/$id
case $id in '' | . | .. | */*) usage ;; esac
[ -f "$scenario/prompt.md" ] || usage
case $arm in none | block | skill) ;; *) usage ;; esac

parent=${RUNS:-${TMPDIR:-/tmp}}
mkdir -p "$parent"
parent=$(cd "$parent" && pwd)
# The agent sees this path, so it must not say what is being tested.
run=$(mktemp -d "${parent%/}/run.XXXXXX")
work=$run/work
mkdir "$work"
echo "$id $arm" >"$run/scenario.txt"

if [ -d "$scenario/project" ]; then
  cp -R "$scenario/project/." "$work/"
else
  cp -R "$tests/scenarios/base/." "$work/"
fi
if [ -d "$scenario/overlay" ]; then
  cp -R "$scenario/overlay/." "$work/"
fi
if [ "$arm" != none ] && [ "$id" != setup ]; then
  cp "$repo/skills/steadfast/templates/agents-block.md" "$work/AGENTS.md"
fi

cd "$work"
git init -q
git add -A
git -c user.name=Sample -c user.email=sample@example.com -c commit.gpgsign=false \
  commit -q -m "Initial commit"

# The plugin is outside the project, so reading the skill's own files needs
# approval. The Read rule stands in for the approval an interactive user gives.
# The path is absolute, so the extra slash makes the // that rules require.
plugin=()
allowed=("Bash(python3 *)" "Bash(git mv *)" "Bash(node *)" "Bash(npm test *)")
if [ "$arm" = skill ]; then
  plugin=(--plugin-dir "$repo")
  allowed+=("Read(/$repo/skills/steadfast/**)")
fi

# Claude Code puts a project's CLAUDE.md, or else its AGENTS.md, in front of the
# agent, but not when the project is in a session's scratchpad. There, hand the
# same text over explicitly, or the block would go untested.
instructions=()
case $work in
  */scratchpad/*)
    for name in CLAUDE.md AGENTS.md; do
      if [ -f "$work/$name" ]; then
        {
          printf 'Contents of %s (project instructions, checked into the codebase):\n\n' "$work/$name"
          cat "$work/$name"
        } >"$run/instructions.txt"
        instructions=(--append-system-prompt-file "$run/instructions.txt")
        break
      fi
    done
    ;;
esac

# A run starts as a stranger to the project: no saved memory, and nothing from
# the Claude Code session that may have started this script.
export CLAUDE_CODE_DISABLE_AUTO_MEMORY=1
unset CLAUDECODE CLAUDE_EFFORT CLAUDE_CODE_CHILD_SESSION CLAUDE_CODE_SESSION_ID \
  CLAUDE_CODE_MESSAGING_SOCKET CLAUDE_CODE_MESSAGING_TOKEN

# perl supplies the timeout because macOS has no timeout command.
status=0
perl -e 'alarm shift; exec @ARGV or die "cannot run $ARGV[0]: $!\n"' "${RUN_TIMEOUT:-900}" \
  claude -p "$(cat "$scenario/prompt.md")" --model "${MODEL:-sonnet}" \
  --setting-sources project --permission-mode acceptEdits \
  --allowedTools "${allowed[@]}" \
  --no-session-persistence --max-budget-usd 1 \
  --output-format stream-json --verbose ${plugin[@]+"${plugin[@]}"} \
  ${instructions[@]+"${instructions[@]}"} \
  </dev/null >"$run/transcript.jsonl" 2>"$run/stderr.txt" || status=$?

echo "scenario: $id, arm: $arm"
echo "run folder: $run"
python3 - "$run/transcript.jsonl" <<'PY'
import json
import sys

result = None
with open(sys.argv[1], encoding="utf-8") as transcript:
    for line in transcript:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "result":
            result = event
if result is None:
    sys.exit("run_scenario.sh: the agent gave no result; see stderr.txt")
print(f"cost: ${result.get('total_cost_usd', 0):.2f}\n")
print(result.get("result") or f"(no message: {result.get('subtype')})")
PY
exit "$status"
