import argparse
import os
import sys
from datetime import date
from pathlib import Path

from plantlog import log


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="plantlog")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", help="add a plant")
    add.add_argument("name")
    add.add_argument("--every", type=int, required=True, metavar="DAYS")
    water = commands.add_parser("water", help="record a watering")
    water.add_argument("name")
    water.add_argument("--on", type=date.fromisoformat, metavar="DATE")
    commands.add_parser("due", help="list plants that need water")
    args = parser.parse_args(argv)

    path = Path(os.environ.get("PLANTLOG_FILE", "~/.plantlog.json")).expanduser()
    today = date.today()
    plants = log.load(path)
    try:
        if args.command == "add":
            log.add(plants, args.name, args.every, today)
        elif args.command == "water":
            log.water(plants, args.name, args.on or today, today)
        else:
            for name, days in log.due(plants, today):
                print(f"{name}: {'today' if days == 0 else f'{days} days overdue'}")
            return 0
    except log.LogError as error:
        print(f"plantlog: {error}", file=sys.stderr)
        return 1
    log.save(path, plants)
    return 0


if __name__ == "__main__":
    sys.exit(main())
