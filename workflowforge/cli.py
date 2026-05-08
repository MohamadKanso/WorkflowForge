from __future__ import annotations

import argparse
import json
from pathlib import Path

from .engine import analyse_context


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="workflowforge",
        description="Turn messy operational context into structured workflow intelligence.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyse = subparsers.add_parser("analyse", help="Analyse a text file")
    analyse.add_argument("file", type=Path, help="Path to a text file")
    analyse.add_argument("--out", type=Path, help="Optional JSON output path")
    analyse.add_argument("--pretty", action="store_true", help="Print a readable summary")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "analyse":
        text = args.file.read_text(encoding="utf-8")
        result = analyse_context(text)
        payload = result.to_dict()

        if args.out:
            args.out.write_text(json.dumps(payload, indent=2), encoding="utf-8")

        if args.pretty:
            _print_pretty(payload)
        else:
            print(json.dumps(payload, indent=2))

    return 0


def _print_pretty(payload: dict) -> None:
    print(payload["summary"])
    print()
    print("Top opportunities:")
    for opportunity in payload["opportunities"][:3]:
        print(
            f"- {opportunity['title']} "
            f"(impact {opportunity['impact']}/10, feasibility {opportunity['feasibility']}/10)"
        )
    print()
    print("Workflow map:")
    print(payload["mermaid"])

