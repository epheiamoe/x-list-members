from __future__ import annotations

import argparse
import os

from .api import _USER_FIELDS_DEFAULT


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="x-list-members",
        description="Fetch all members from an X (Twitter) List.",
        epilog="Repository: https://github.com/epheiamoe/x-list-members",
    )
    p.add_argument(
        "list_id_or_url",
        help=(
            "X List numeric ID, or a full list URL "
            "(e.g. https://x.com/i/lists/1146654567674912769)"
        ),
    )
    p.add_argument(
        "-t", "--bearer-token",
        default=None,
        help="X API Bearer Token (default: $X_BEARER_TOKEN)",
    )
    p.add_argument(
        "-o", "--output-dir",
        default=".",
        help="Output directory (default: current directory)",
    )
    p.add_argument(
        "-n", "--name",
        default=None,
        help=(
            "Prefix for output filenames. "
            "If omitted, uses list_<id>."
        ),
    )
    p.add_argument(
        "-f", "--fields",
        default=_USER_FIELDS_DEFAULT,
        help=(
            "Comma-separated user.fields to request "
            f"(default: {_USER_FIELDS_DEFAULT})"
        ),
    )
    p.add_argument(
        "-m", "--max-results",
        type=int,
        default=100,
        choices=range(1, 101),
        metavar="[1-100]",
        help="Results per page, 1-100 (default: 100)",
    )
    p.add_argument(
        "--delay",
        type=float,
        default=0.5,
        help="Seconds between pagination requests (default: 0.5)",
    )
    p.add_argument(
        "--no-txt",
        action="store_true",
        help="Skip usernames.txt output",
    )
    p.add_argument(
        "--no-json",
        action="store_true",
        help="Skip users.json output",
    )
    p.add_argument(
        "--no-csv",
        action="store_true",
        help="Skip summary.csv output",
    )
    p.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="Suppress progress output",
    )
    p.add_argument(
        "--version",
        action="version",
        version=f"x-list-members {_get_version()}",
        help="Show version and exit",
    )
    return p


def parse(argv: list[str] | None = None) -> argparse.Namespace:
    p = build_parser()
    ns = p.parse_args(argv)

    if not ns.bearer_token:
        ns.bearer_token = os.environ.get("X_BEARER_TOKEN")
    if not ns.bearer_token:
        p.error(
            "Bearer token is required. Pass via --bearer-token "
            "or set the X_BEARER_TOKEN environment variable."
        )

    if ns.name is None:
        ns.name = extract_name(ns.list_id_or_url)

    return ns


def extract_name(raw: str) -> str:
    from .api import extract_list_id

    try:
        lid = extract_list_id(raw)
    except ValueError:
        lid = raw
    return f"list_{lid}"


def _get_version() -> str:
    try:
        from . import __version__
        return __version__
    except ImportError:
        return "0.1.0"
