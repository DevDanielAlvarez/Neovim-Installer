from __future__ import annotations

from abc import ABC, abstractmethod

from nvim_installer.detect import Detection
from nvim_installer.github_releases import Asset, Release


class InstallerStrategy(ABC):
    def __init__(self, detection: Detection) -> None:
        self.detection = detection

    @abstractmethod
    def is_supported(self) -> bool:
        ...

    @abstractmethod
    def resolve_asset(self, release: Release) -> Asset:
        ...

    @abstractmethod
    def install(self, asset: Asset, release: Release) -> None:
        ...

    @abstractmethod
    def verify(self) -> bool:
        ...

    @abstractmethod
    def list_installed(self) -> list[str]:
        ...

    @abstractmethod
    def uninstall(self, version: str) -> None:
        ...
