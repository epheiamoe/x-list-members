from __future__ import annotations

import sys

from .api import XListMembersClient, extract_list_id
from .cli import parse
from .exporters import (
    ensure_output_dir,
    write_metadata,
    write_summary_csv,
    write_users_json,
    write_usernames_txt,
)


def _echo(msg: str, quiet: bool) -> None:
    if not quiet:
        print(msg, file=sys.stderr)


def main() -> None:
    ns = parse()

    quiet = ns.quiet

    list_id = extract_list_id(ns.list_id_or_url)
    name_prefix = ns.name or f"list_{list_id}"
    output_dir = ns.output_dir

    client = XListMembersClient(bearer_token=ns.bearer_token)

    _echo(f"Fetching members of list {list_id} ...", quiet)

    result = client.fetch_all_members(
        list_id=list_id,
        fields=ns.fields,
        max_results=ns.max_results,
        delay=ns.delay,
    )

    users = result.users
    count = len(users)

    if count == 0:
        _echo("No members found.", quiet)
    else:
        _echo(f"Fetched {count} member(s) in {result.request_count} request(s).", quiet)

    base = ensure_output_dir(f"{output_dir}/{name_prefix}")

    if not ns.no_txt and users:
        p = f"{base}_usernames.txt"
        write_usernames_txt(users, p)
        _echo(f"  wrote {p}", quiet)

    if not ns.no_json and users:
        p = f"{base}_users.json"
        write_users_json(users, p)
        _echo(f"  wrote {p}", quiet)

    if not ns.no_csv and users:
        p = f"{base}_summary.csv"
        write_summary_csv(users, p)
        _echo(f"  wrote {p}", quiet)

    p = f"{base}_metadata.json"
    sanitized_args = {k: v for k, v in vars(ns).items() if k != "bearer_token"}
    write_metadata(
        p,
        list_id=list_id,
        list_name=name_prefix,
        total_users=count,
        request_count=result.request_count,
        rate_limit_remaining=result.rate_limit_remaining,
        rate_limit_reset=result.rate_limit_reset,
        fields=ns.fields,
        user_args=sanitized_args,
    )
    _echo(f"  wrote {p}", quiet)


if __name__ == "__main__":
    main()
