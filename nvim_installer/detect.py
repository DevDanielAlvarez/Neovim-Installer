from __future__ import annotations

import platform
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Detection:
    os_name: str  # "Linux", "Darwin", "Windows"
    distro_id: str | None = None
    distro_like: frozenset[str] = field(default_factory=frozenset)


def _parse_os_release(path: Path = Path("/etc/os-release")) -> dict[str, str]:
    if not path.exists():
        return {}
    data: dict[str, str] = {}
    for line in path.read_text().splitlines():
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        data[key] = value.strip().strip('"')
    return data


def detect() -> Detection:
    os_name = platform.system()
    if os_name != "Linux":
        return Detection(os_name=os_name)

    os_release = _parse_os_release()
    distro_id = os_release.get("ID")
    distro_like = frozenset(os_release.get("ID_LIKE", "").split())
    return Detection(os_name=os_name, distro_id=distro_id, distro_like=distro_like)
