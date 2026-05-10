from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any


_LIST_ID_PATTERN = re.compile(
    r"(?:x\.com|twitter\.com)/i/lists/(\d{1,19})"
)
_USER_FIELDS_DEFAULT = (
    "created_at,description,location,"
    "profile_image_url,public_metrics,verified"
)
_BASE_URL = "https://api.x.com/2"


def extract_list_id(raw: str) -> str:
    m = _LIST_ID_PATTERN.search(raw)
    if m:
        return m.group(1)
    if raw.isdigit() and 1 <= len(raw) <= 19:
        return raw
    raise ValueError(
        f"Could not extract a valid list ID from: {raw!r}. "
        "Please provide a numeric list ID or a full X list URL."
    )


@dataclass
class ListInfo:
    id: str
    name: str
    description: str = ""
    member_count: int = 0
    follower_count: int = 0


@dataclass
class FetchResult:
    users: list[dict[str, Any]] = field(default_factory=list)
    total_count: int = 0
    request_count: int = 0
    rate_limit_remaining: int | None = None
    rate_limit_reset: float | None = None
    list_info: ListInfo | None = None


class XApiError(Exception):
    def __init__(self, status: int, body: str) -> None:
        self.status = status
        self.body = body
        try:
            details = json.loads(body)
            msg = details.get("detail", details.get("title", body))
        except json.JSONDecodeError:
            msg = body
        super().__init__(f"HTTP {status}: {msg}")


class XListMembersClient:
    def __init__(self, bearer_token: str) -> None:
        self._token = bearer_token

    # ── public API ──────────────────────────────────────────────

    def get_list_info(self, list_id: str) -> ListInfo:
        data = self._request(f"/lists/{list_id}")
        d = data.get("data") or {}
        return ListInfo(
            id=d.get("id", list_id),
            name=d.get("name", list_id),
            description=d.get("description", ""),
            member_count=d.get("member_count", 0),
            follower_count=d.get("follower_count", 0),
        )

    def fetch_all_members(
        self,
        list_id: str,
        fields: str = _USER_FIELDS_DEFAULT,
        max_results: int = 100,
        delay: float = 0.5,
    ) -> FetchResult:
        result = FetchResult()
        next_token: str | None = None

        while True:
            params = (
                f"user.fields={fields}"
                f"&max_results={min(max_results, 100)}"
            )
            if next_token:
                params += f"&pagination_token={next_token}"

            data = self._request(f"/lists/{list_id}/members?{params}")
            result.request_count += 1
            result.rate_limit_remaining = getattr(self, "_rate_limit_remaining", None)
            result.rate_limit_reset = getattr(self, "_rate_limit_reset", None)

            users = data.get("data") or []
            result.users.extend(users)

            meta = data.get("meta") or {}
            result.total_count = meta.get("result_count", 0)
            next_token = meta.get("next_token")

            if not next_token:
                break

            time.sleep(delay)

        return result

    # ── internal helpers ───────────────────────────────────────

    def _request(self, path: str) -> dict[str, Any]:
        url = f"{_BASE_URL}{path}"
        req = urllib.request.Request(url)
        req.add_header("Authorization", f"Bearer {self._token}")

        try:
            with urllib.request.urlopen(req) as resp:
                self._capture_rate_limits(resp)
                body = resp.read().decode("utf-8")
                return json.loads(body)
        except urllib.error.HTTPError as exc:
            self._capture_rate_limits(exc)
            body_bytes = exc.read()
            body = body_bytes.decode("utf-8") if body_bytes else exc.reason or ""
            if exc.code == 429:
                retry_after = self._get_retry_after(exc)
                time.sleep(retry_after)
                return self._request(path)
            raise XApiError(exc.code, body) from exc

    def _capture_rate_limits(self, resp: Any) -> None:
        self._rate_limit_remaining = resp.headers.get("x-rate-limit-remaining")
        self._rate_limit_reset = resp.headers.get("x-rate-limit-reset")

    @staticmethod
    def _get_retry_after(exc: urllib.error.HTTPError) -> float:
        raw = exc.headers.get("Retry-After") or exc.headers.get("x-rate-limit-reset")
        if raw:
            try:
                wait = int(raw)
            except ValueError:
                return 60.0
            if wait < 300:
                return float(wait) + 1.0
            return float(max(wait - time.time(), 5))
        return 60.0
