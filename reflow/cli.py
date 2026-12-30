import argparse
import sys
from pathlib import Path

from .jobs import convert


def main():
    parser = argparse.ArgumentParser(
        description="Convert a text-layer PDF into editable Word paragraphs"
    )
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument(
        "--timeout", type=float, default=60, help="worker timeout in seconds (60)"
    )
    parser.add_argument("--max-bytes", type=int, default=50_000_000)
    parser.add_argument("--max-pages", type=int, default=200)
    parser.add_argument(
        "--max-elements", type=int, default=50_000, help="objects per page"
    )
    args = parser.parse_args()
    try:
        convert(**vars(args))
    except (OSError, ValueError) as exc:
        print(f"conversion failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
