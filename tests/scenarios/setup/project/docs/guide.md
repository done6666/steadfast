# plantlog guide

## Adding a plant

```
python3 -m plantlog add NAME --every DAYS
```

`DAYS` is how long the plant can go without water. The plant counts as watered on the day you add it. Adding a name that already exists is an error.

## Watering

```
python3 -m plantlog water NAME
```

Records today's date. If you forgot to log it, give the day yourself:

```
python3 -m plantlog water NAME --on 2026-03-02
```

A date in the future is refused.

## What needs water

```
python3 -m plantlog due
```

Lists the plants that are due today or overdue, the most overdue first, with the number of days. It prints nothing when every plant is fine, so you can use it in a shell prompt or a cron mail.

## Where the log lives

The log is `~/.plantlog.json`. To share it between two computers, put it in a synced folder and point `PLANTLOG_FILE` at it on both. Two writes at the same moment are not merged; the last one wins.
