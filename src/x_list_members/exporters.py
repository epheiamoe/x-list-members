from __future__ import annotations

import csv
import json
import os
import time
from typing import Any


def write_usernames_txt(users: list[dict[str, Any]], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        for u in users:
            f.write(f"@{u.get('username', '')}\n")


def write_users_json(users: list[dict[str, Any]], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)


def write_summary_csv(users: list[dict[str, Any]], path: str) -> None:
    rows = []
    for u in users:
        pm = u.get("public_metrics") or {}
        rows.append({
            "id": u.get("id", ""),
            "username": u.get("username", ""),
            "name": u.get("name", ""),
            "description": (u.get("description") or "")[:200],
            "location": u.get("location") or "",
            "followers": pm.get("followers_count", 0),
            "following": pm.get("following_count", 0),
            "tweets": pm.get("tweet_count", 0),
            "listed": pm.get("listed_count", 0),
            "verified": u.get("verified", False),
            "verified_type": u.get("verified_type") or "",
            "created_at": u.get("created_at") or "",
            "profile_image_url": u.get("profile_image_url") or "",
        })
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        if not rows:
            f.write("")
            return
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_metadata(
    path: str,
    *,
    list_id: str,
    list_name: str | None = None,
    total_users: int,
    request_count: int,
    rate_limit_remaining: str | None = None,
    rate_limit_reset: str | None = None,
    fields: str = "",
    user_args: dict[str, Any] | None = None,
) -> None:
    meta: dict[str, Any] = {
        "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "tool_version": "0.1.0",
        "list_id": list_id,
        "list_name": list_name or list_id,
        "total_users": total_users,
        "request_count": request_count,
        "user_fields_requested": fields,
        "rate_limit_remaining": rate_limit_remaining,
        "rate_limit_reset": rate_limit_reset,
        "cli_args": user_args or {},
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)


def ensure_output_dir(path: str) -> str:
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    return path
