#!/usr/bin/env bash
# Run one behaviour scenario with a headless Claude Code or opencode agent.
#
# Usage: [AGENT=opencode] tests/run_scenario.sh <id> <none|block|skill>
#
#   none   the sample project alone
#   block  plus the pointer block as AGENTS.md
#   skill  plus the pointer block and this plugin's skill
#
# The setup scenario never gets the block: installing it is the task.
#
# Prints the scenario, the run folder, the cost and the agent's last message.
# The run folder holds work/ (the project, with the agent's changes
# uncommitted), scenario.txt, transcript.jsonl and stderr.txt; for opencode
# also config/, the configuration the run used. Compare the result with
# expect.md by hand.
#
# Environment: AGENT (claude or opencode, default claude), MODEL (default
# sonnet, or opencode-go/deepseek-v4.1-flash for opencode), RUNS (where run
# folders go, default the system's temporary folder), RUN_TIMEOUT (seconds,
# default 900).
set -euo pipefail

tests=$(cd "$(dirname "$0")" && pwd)
repo=$(dirname "$tests")

usage() {
  echo "usage: [AGENT=opencode] run_scenario.sh <id> <none|block|skill>" >&2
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
agent=${AGENT:-claude}
case $agent in claude | opencode) ;; *) usage ;; esac

parent=${RUNS:-${TMPDIR:-/tmp}}
mkdir -p "$parent"
parent=$(cd "$parent" && pwd)
# The agent sees this path, so it must not say what is being tested.
run=$(mktemp -d "${parent%/}/run.XXXXXX")
work=$run/work
mkdir "$work"
# An opencode agent could read it from the project's parent folder, so for
# opencode it is written after the run.
[ "$agent" = opencode ] || echo "$id $arm" >"$run/scenario.txt"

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

if [ "$agent" = opencode ]; then
  # The run gets a configuration folder of its own, so the user's opencode
  # settings stay out of it. Login, sessions and other data stay in the user's
  # home, where opencode finds the login. opencode would still offer the skills
  # in ~/.claude/skills and ~/.agents/skills, so the configuration denies every
  # skill but this one. The empty AGENTS.md stands in for the user's global
  # instructions, so opencode does not fall back to ~/.claude/CLAUDE.md. The
  # project's own AGENTS.md or CLAUDE.md is left to opencode: it reads them
  # itself, and the setup scenario relies on that.
  #
  # opencode lets an agent reach any folder by default. Here it may reach only
  # the project, and in the skill arm also the skill's folder, to read it and
  # run the checker there, not to change it. So the run folder, the user's home
  # and the rest of this repository, with the scenarios' expect.md, are out of
  # reach. Rules are matched in order and the last match wins.
  config=$run/config
  mkdir -p "$config/opencode"
  : >"$config/opencode/AGENTS.md"
  model=${MODEL:-opencode-go/deepseek-v4.1-flash}
  python3 - "$config/opencode/opencode.json" "$model" "$arm" "$repo/skills" <<'PY'
import json
import sys

path, model, arm, skills = sys.argv[1:]
skill = f"{skills}/steadfast"
permissions = [
    {"action": "skill", "resource": "*", "effect": "deny"},
    {"action": "external_directory", "resource": "*", "effect": "deny"},
]
config = {"model": model, "permissions": permissions}
if arm == "skill":
    permissions += [
        {"action": "skill", "resource": "steadfast", "effect": "allow"},
        {"action": "external_directory", "resource": skill, "effect": "allow"},
        {"action": "external_directory", "resource": f"{skill}/*", "effect": "allow"},
        {"action": "edit", "resource": f"{skill}/*", "effect": "deny"},
    ]
    config["skills"] = [skills]
with open(path, "w", encoding="utf-8") as out:
    json.dump(config, out, indent=2)
    out.write("\n")
PY

  # The agent and its model see the environment, so the run gets only what a
  # shell needs, not the caller's settings, accounts or session variables.
  environment=(XDG_CONFIG_HOME="$config" GIT_CONFIG_GLOBAL=/dev/null)
  for name in PATH HOME USER LOGNAME SHELL TMPDIR LANG; do
    [ -z "${!name:-}" ] || environment+=("$name=${!name}")
  done

  # The rules above bind opencode's file tools, but not its shell: a command
  # can still read any file. So opencode runs in a macOS sandbox that hides the
  # home folder and the other runs from it and from everything it starts. It
  # keeps its own data, cache and state folders, the npm cache and the
  # programs the scenarios use, and in the skill arm the skill's folder. Git
  # would stop at the hidden ~/.gitconfig, so the run has no global git
  # configuration (see the environment above).
  if ! command -v sandbox-exec >/dev/null; then
    echo "run_scenario.sh: opencode runs need sandbox-exec (macOS)" >&2
    exit 2
  fi
  sandbox=(-D "HOME=$HOME" -D "RUNS=${parent%/}/run." -D "WORK=$work" -D "CONFIG=$config")
  profile='(version 1)
(allow default)
(deny file-read-data file-write* (subpath (param "HOME")) (prefix (param "RUNS")))
(allow file-read-data file-write* (subpath (param "WORK")) (subpath (param "CONFIG")))'
  keep=$(env -i "${environment[@]}" opencode debug paths | awk '$1 ~ /^(data|cache|state)$/ { print $2 }')
  for program in node npm python3; do
    path=$(command -v "$program" || true)
    case $path in "$HOME"/*) keep+=$'\n'$(dirname "$(dirname "$path")") ;; esac
  done
  [ ! -d "$HOME/.npm" ] || keep+=$'\n'$HOME/.npm
  n=0
  while IFS= read -r folder; do
    [ -n "$folder" ] || continue
    n=$((n + 1))
    sandbox+=(-D "KEEP$n=$folder")
    profile+=$'\n'"(allow file-read-data file-write* (subpath (param \"KEEP$n\")))"
  done <<<"$keep"
  if [ "$arm" = skill ]; then
    sandbox+=(-D "SKILLS=$repo/skills" -D "SKILL=$repo/skills/steadfast")
    profile+=$'\n''(allow file-read-data (literal (param "SKILLS")) (subpath (param "SKILL")))'
  fi

  # opencode runs in a process group of its own. When it ends or times out, the
  # whole group goes, so nothing the agent started is left running. On time
  # out the exit status is 142, as when the alarm ends claude.
  status=0
  env -i "${environment[@]}" perl -e '
    my $seconds = shift;
    my $pid = fork() // die "cannot fork: $!\n";
    if ($pid == 0) {
      setpgrp(0, 0);
      exec @ARGV or die "cannot run $ARGV[0]: $!\n";
    }
    $SIG{ALRM} = sub { kill "KILL", -$pid; waitpid $pid, 0; exit 142 };
    alarm $seconds;
    waitpid $pid, 0;
    my $status = $?;
    alarm 0;
    kill "KILL", -$pid;
    exit($status & 127 ? 128 + ($status & 127) : $status >> 8);
  ' "${RUN_TIMEOUT:-900}" \
    sandbox-exec -p "$profile" "${sandbox[@]}" \
    opencode run --standalone --archived --auto --format json -m "$model" \
    "$(cat "$scenario/prompt.md")" \
    </dev/null >"$run/transcript.jsonl" 2>"$run/stderr.txt" || status=$?
  echo "$id $arm" >"$run/scenario.txt"

  echo "scenario: $id, arm: $arm"
  echo "run folder: $run"
  python3 - "$run/transcript.jsonl" <<'PY'
import json
import sys

message_id = None
texts = []
costs = []
errors = []
with open(sys.argv[1], encoding="utf-8") as transcript:
    for line in transcript:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        part = event.get("part") or {}
        if event.get("type") == "text" and part.get("text"):
            if part.get("messageID") != message_id:
                message_id = part.get("messageID")
                texts = []
            texts.append(part["text"])
        elif event.get("type") == "step_finish" and "cost" in part:
            costs.append(part["cost"])
        elif event.get("type") == "error":
            errors.append(json.dumps(event.get("error", event)))
for error in errors:
    print(f"run_scenario.sh: opencode reported {error}", file=sys.stderr)
if not texts and not errors:
    sys.exit("run_scenario.sh: the agent gave no message; see stderr.txt")
print(f"cost: ${sum(costs):.2f}\n" if costs else "cost: n/a\n")
print("\n".join(texts) if texts else f"(no message: {errors[-1]})")
PY
  exit "$status"
fi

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
