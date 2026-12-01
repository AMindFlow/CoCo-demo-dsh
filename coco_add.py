"""Installable entry point for the acceptance fixture."""

import re
import sys


def main() -> None:
    args = sys.argv[1:]
    if len(args) != 2:
        print("coco-add: expected exactly two integer arguments", file=sys.stderr)
        raise SystemExit(2)

    if any(re.fullmatch(r"[+-]?[0-9]+", arg) is None for arg in args):
        print("coco-add: arguments must be signed decimal integers", file=sys.stderr)
        raise SystemExit(2)

    # Python 3.12 limits decimal conversions by default; every regex-matching
    # decimal argument is valid for this CLI, regardless of its digit count.
    sys.set_int_max_str_digits(0)
    print(int(args[0]) + int(args[1]))
