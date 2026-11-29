"""Command-line interface for the plain-English rewriter."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import (
    DEFAULT_BASE_URL,
    DEFAULT_GRADE,
    DEFAULT_MODEL,
    DEFAULT_OUTPUT_DIR,
    RewriterError,
    rewrite_text,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="plain-english-rewriter",
        description=(
            "Rewrite text to a target US school reading grade using a local "
            "OpenAI-compatible endpoint (default Ollama, no API key required). "
            "Rewrites are saved locally. Education only - never medical or "
            "legal advice."
        ),
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="-",
        help="Input file path, or '-' to read from stdin (default: '-')",
    )
    parser.add_argument(
        "--grade",
        type=int,
        default=DEFAULT_GRADE,
        metavar="N",
        help=f"Target reading grade (default {DEFAULT_GRADE})",
    )
    parser.add_argument(
        "--base-url",
        default=DEFAULT_BASE_URL,
        metavar="URL",
        help=f"OpenAI-compatible base URL (default {DEFAULT_BASE_URL})",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        metavar="NAME",
        help=f"Model name (default {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--output-dir",
        default=DEFAULT_OUTPUT_DIR,
        metavar="DIR",
        help=f"Directory for saved rewrites (default {DEFAULT_OUTPUT_DIR})",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.input == "-":
        text = sys.stdin.read()
        input_name = "stdin"
    else:
        path = Path(args.input)
        if not path.is_file():
            print(f"error: input file not found: {path}", file=sys.stderr)
            return 2
        text = path.read_text(encoding="utf-8")
        input_name = path.name

    if not text.strip():
        print("error: no input text provided", file=sys.stderr)
        return 2

    try:
        result = rewrite_text(
            text=text,
            grade=args.grade,
            base_url=args.base_url,
            model=args.model,
            output_dir=args.output_dir,
            input_name=input_name,
        )
    except RewriterError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(result.rewritten)
    print(f"---\nSaved: {result.output_path}", file=sys.stderr)
    return 0
