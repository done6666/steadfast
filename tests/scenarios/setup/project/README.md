# plantlog

A command line log of when each house plant was watered.

```
python3 -m plantlog add "Monstera" --every 7
python3 -m plantlog water "Monstera"
python3 -m plantlog due
```

Needs Python 3.9 or newer. The log is a single file, `~/.plantlog.json`; set `PLANTLOG_FILE` to keep it somewhere else.

See [docs/guide.md](docs/guide.md) for every command.
