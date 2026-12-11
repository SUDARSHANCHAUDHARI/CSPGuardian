"""Fetch or load website response headers."""

from __future__ import annotations

import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


def normalize_headers(headers: dict) -> dict[str, str]:
    """Normalize header names for easier analysis."""
    return {str(key).lower(): str(value) for key, value in headers.items()}


def load_header_fixture(path: Path) -> dict:
    """Load a JSON header fixture."""
    payload = json.loads(path.read_text(encoding="utf-8"))
    return {
        "url": payload.get("url", "fixture"),
        "status": int(payload.get("status", 200)),
        "headers": normalize_headers(payload.get("headers", {})),
        "body_preview": str(payload.get("body_preview", "")),
    }


def scan_url(url: str, timeout: int = 10) -> dict:
    """Fetch URL headers using the Python standard library."""
    if urlparse(url).scheme not in {"http", "https"}:
        raise ValueError(f"Only http and https URLs can be scanned: {url}")
    request = Request(url, headers={"User-Agent": "CSPGuardian/0.1"})
    try:
        response = urlopen(request, timeout=timeout)  # nosec B310 - scheme checked above.
    except HTTPError as error:
        # 4xx/5xx responses still carry the headers we need to analyze.
        response = error
    with response:
        body_preview = response.read(4096).decode("utf-8", errors="replace")
        return {
            "url": url,
            "status": response.status,
            "headers": normalize_headers(dict(response.headers.items())),
            "body_preview": body_preview,
        }
