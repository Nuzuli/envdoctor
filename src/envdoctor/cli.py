"""Command-line interface for envdoctor."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from envdoctor import __version__
from envdoctor.core import check


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="envdoctor",
        description="Diagnose a .env file: duplicates, empty values, "
        "placeholders, missing keys. Secret values are never printed.",
    )
    parser.add_argument("file", nargs="?", default=".env", help="file to check (default: .env)")
    parser.add_argument(
        "--example", metavar="FILE",
        help="also compare keys against this .env.example",
    )
    parser.add_argument(
        "--lang", choices=["en", "id"], default="en",
        help="report language: English (en) or Indonesian (id)",
    )
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    parser.add_argument("--version", action="version", version=f"envdoctor {__version__}")
    args = parser.parse_args(argv)

    try:
        text = Path(args.file).read_text(encoding="utf-8")
        example = (
            Path(args.example).read_text(encoding="utf-8") if args.example else None
        )
    except OSError as exc:
        print(f"envdoctor: {exc}", file=sys.stderr)
        return 2

    report = check(text, example)
    if args.json:
        print(json.dumps({
            "file": args.file,
            "score": report.score,
            "keys": len(report.keys),
            "issues": [
                {"level": i.level, "code": i.code, "line": i.line, "key": i.key,
                 "message": i.message(args.lang)}
                for i in report.issues
            ],
        }, indent=2))
    else:
        for issue in report.issues:
            mark = "ERROR" if issue.level == "error" else "WARN "
            where = f"line {issue.line}" if issue.line else "     -"
            print(f"{mark} {where}: {issue.message(args.lang)}")
        if args.lang == "id":
            print(f"\nSkor {report.score}/100 — {len(report.keys)} kunci, "
                  f"{len(report.errors)} error, {len(report.warnings)} peringatan.")
        else:
            print(f"\nScore {report.score}/100 — {len(report.keys)} keys, "
                  f"{len(report.errors)} errors, {len(report.warnings)} warnings.")
    return 1 if report.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
