"""Offline CLI. All writes are exclusive and external to the institutional tree."""

import argparse
import json
import sys
from pathlib import Path

from .evidence import review
from .example import example
from .paper import contract, replay
from .steo import pilot


def read(path):
    def unique(items):
        data = dict(items)
        if len(data) != len(items):
            raise ValueError("Repeated JSON key")
        return data

    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique)


def write(data, path):
    raw = json.dumps(data, ensure_ascii=False, allow_nan=False, sort_keys=True, indent=2) + "\n"
    if path:
        dest = Path(path).resolve()
        if dest.is_relative_to(Path(__file__).resolve().parents[1]):
            raise ValueError("Keep research output outside the repository")
        with dest.open("x", encoding="utf-8") as file:
            file.write(raw)
    else:
        sys.stdout.write(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("example", "demo", "run", "pin", "steo", "corpus"):
        sub = commands.add_parser(name)
        sub.add_argument("--out")
        if name == "run":
            sub.add_argument("input")
            sub.add_argument("--previous", help="Require an unaltered prefix from this journal")
        if name == "pin":
            sub.add_argument("universe", help="Standalone dated membership JSON")
        if name == "steo":
            sub.add_argument(
                "--issue", nargs=2, action="append", required=True, metavar=("XLSX", "RECEIVED_UTC")
            )
    args = parser.parse_args()
    if args.command == "steo":
        data = pilot(args.issue)
    elif args.command == "corpus":
        data = review()
    elif args.command == "pin":
        data = {"contract_sha256": contract(read(args.universe))}
    elif args.command == "run":
        data = replay(read(args.input), read(args.previous) if args.previous else None)
    elif args.command == "demo":
        data = replay(example())
    else:
        data = example()
    write(data, args.out)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, IndexError) as error:
        raise SystemExit(f"IL-R003: {error}") from error
