from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path

import requests

API_URL = "https://api.github.com/repos/neovim/neovim/releases"
CACHE_PATH = Path.home() / ".cache" / "nvim-installer" / "releases.json"
CACHE_TTL_SECONDS = 15 * 60

# "stable" and "nightly" are rolling aliases GitHub keeps pointed at a real
# tagged release (e.g. "stable" duplicates the latest "vX.Y.Z") — not
# versions in their own right, so they're excluded from the version list.
_ROLLING_TAGS = {"stable", "nightly"}


@dataclass(frozen=True)
class Asset:
    name: str
    url: str


@dataclass(frozen=True)
class Release:
    tag_name: str
    name: str
    published_at: str
    prerelease: bool
    assets: tuple[Asset, ...]


def _from_cache() -> list[dict] | None:
    if not CACHE_PATH.exists():
        return None
    if time.time() - CACHE_PATH.stat().st_mtime > CACHE_TTL_SECONDS:
        return None
    try:
        return json.loads(CACHE_PATH.read_text())
    except json.JSONDecodeError:
        return None


def _save_cache(data: list[dict]) -> None:
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    CACHE_PATH.write_text(json.dumps(data))


def _fetch_raw() -> list[dict]:
    cached = _from_cache()
    if cached is not None:
        return cached

    # 100 is GitHub's max per_page; the repo currently has ~54 releases total,
    # so a single page always covers it without needing pagination.
    response = requests.get(API_URL, params={"per_page": 100}, timeout=15)
    response.raise_for_status()
    data = response.json()
    _save_cache(data)
    return data


def get_latest_releases(count: int = 5, include_prerelease: bool = False) -> list[Release]:
    raw = _fetch_raw()
    releases = [
        Release(
            tag_name=item["tag_name"],
            name=item.get("name") or item["tag_name"],
            published_at=item.get("published_at", ""),
            prerelease=item.get("prerelease", False),
            assets=tuple(
                Asset(name=a["name"], url=a["browser_download_url"])
                for a in item.get("assets", [])
            ),
        )
        for item in raw
        if item["tag_name"] not in _ROLLING_TAGS
        and (include_prerelease or not item.get("prerelease", False))
    ]
    return releases[:count]
