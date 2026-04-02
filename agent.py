"""
Auto_research Agent
====================
A command-line agent for rapid domain learning with multiple skills.

Usage:
    python agent.py init <domain>
    python agent.py learn <domain> [--advance]
    python agent.py deep <domain> [--subtopic <subtopic>]
    python agent.py search <domain> <query> [--download-pdf] [--max <n>]
    python agent.py status <domain>

Examples:
    python agent.py init machine_learning
    python agent.py learn machine_learning
    python agent.py learn machine_learning --advance
    python agent.py deep machine_learning --subtopic "transformer architecture"
    python agent.py search machine_learning "attention mechanism" --max 5
    python agent.py status machine_learning
"""

from __future__ import annotations

import argparse
import sys


def _cmd_init(args: argparse.Namespace) -> None:
    from skills.init_domain import init_domain

    init_domain(args.domain)


def _cmd_learn(args: argparse.Namespace) -> None:
    from skills.progressive_learn import progressive_learn

    progressive_learn(args.domain, advance=args.advance)


def _cmd_deep(args: argparse.Namespace) -> None:
    from skills.deep_learn import deep_learn

    deep_learn(args.domain, subtopic=args.subtopic)


def _cmd_search(args: argparse.Namespace) -> None:
    from skills.search_papers import search_papers

    search_papers(
        args.domain,
        args.query,
        max_results=args.max,
        download_pdf=args.download_pdf,
    )


def _cmd_status(args: argparse.Namespace) -> None:
    import os

    import config
    from pipelines.learning_pipeline import load_pipeline, stage_progress_summary

    domain_dir = os.path.join(config.BASE_WORKSPACE, args.domain)
    try:
        pipeline = load_pipeline(domain_dir)
    except FileNotFoundError as exc:
        print(f"[status] Error: {exc}", file=sys.stderr)
        sys.exit(1)

    print(stage_progress_summary(pipeline))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agent",
        description="Auto_research – Domain quick-start agent with multiple skills",
    )
    subparsers = parser.add_subparsers(dest="command", metavar="<command>")
    subparsers.required = True

    # --- init ---
    p_init = subparsers.add_parser("init", help="Initialize a domain workspace")
    p_init.add_argument("domain", help="Domain name (e.g. machine_learning)")
    p_init.set_defaults(func=_cmd_init)

    # --- learn ---
    p_learn = subparsers.add_parser("learn", help="Progressive beginner learning session")
    p_learn.add_argument("domain", help="Domain name")
    p_learn.add_argument(
        "--advance",
        action="store_true",
        default=False,
        help="Mark current stage complete and advance to the next stage",
    )
    p_learn.set_defaults(func=_cmd_learn)

    # --- deep ---
    p_deep = subparsers.add_parser("deep", help="Deep / advanced learning session")
    p_deep.add_argument("domain", help="Domain name")
    p_deep.add_argument(
        "--subtopic",
        default=None,
        metavar="SUBTOPIC",
        help="Optional sub-topic to focus on (e.g. 'transformer architecture')",
    )
    p_deep.set_defaults(func=_cmd_deep)

    # --- search ---
    p_search = subparsers.add_parser("search", help="Search and save papers from arXiv")
    p_search.add_argument("domain", help="Domain name")
    p_search.add_argument("query", help="Search query")
    p_search.add_argument(
        "--download-pdf",
        action="store_true",
        default=False,
        help="Download PDF files",
    )
    p_search.add_argument(
        "--max",
        type=int,
        default=None,
        metavar="N",
        help="Maximum number of results",
    )
    p_search.set_defaults(func=_cmd_search)

    # --- status ---
    p_status = subparsers.add_parser("status", help="Show learning progress for a domain")
    p_status.add_argument("domain", help="Domain name")
    p_status.set_defaults(func=_cmd_status)

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
