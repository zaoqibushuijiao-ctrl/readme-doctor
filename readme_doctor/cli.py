"""Command line interface for readme-doctor."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .core import (
    DEMO_README,
    analyze_readme,
    fetch_readme,
    parse_repo_input,
    render_json,
    render_markdown,
    render_text,
)

_RENDERERS = {"text": render_text, "markdown": render_markdown, "json": render_json}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="readme-doctor",
        description=(
            "Check README quality: score 0-100, grade, what's missing, "
            "and how to fix it. / 检查 README 质量：0-100 分、等级、"
            "缺什么、怎么改。"
        ),
    )
    parser.add_argument(
        "target",
        nargs="?",
        help="Local README file path, owner/repo, or a GitHub URL. "
        "Use - to read from stdin.",
    )
    parser.add_argument(
        "--lang",
        choices=["zh", "en"],
        default="en",
        help="Output language: zh (Chinese) or en (English, default).",
    )
    parser.add_argument(
        "--format",
        choices=["text", "markdown", "json"],
        default="text",
        help="Output format (default: text).",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Check a built-in sample README (offline, no network).",
    )
    parser.add_argument(
        "--version", action="version", version=f"readme-doctor {__version__}"
    )
    return parser


def _load_target(target: str) -> tuple[str, str]:
    """Return (readme_text, source_label) for a file / repo / URL / stdin."""
    if target == "-":
        return sys.stdin.read(), "stdin"
    path = Path(target)
    if path.is_file():
        return path.read_text(encoding="utf-8", errors="replace"), str(path)
    repo = parse_repo_input(target)
    if repo is not None:
        owner, name = repo
        return fetch_readme(owner, name), f"{owner}/{name}"
    raise RuntimeError(
        f"Cannot read {target!r}: not an existing file and not "
        "owner/repo or a GitHub URL."
    )


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.demo:
        text, source = DEMO_README, "demo (built-in sample README)"
    elif args.target:
        try:
            text, source = _load_target(args.target)
        except RuntimeError as exc:
            print(f"readme-doctor: error: {exc}", file=sys.stderr)
            return 1
    else:
        build_parser().print_help()
        return 2
    report = analyze_readme(text, source=source)
    sys.stdout.write(_RENDERERS[args.format](report, lang=args.lang))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
