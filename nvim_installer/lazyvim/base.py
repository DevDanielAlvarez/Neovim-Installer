from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from nvim_installer.detect import Detection


class LazyVimStrategy(ABC):
    def __init__(self, detection: Detection) -> None:
        self.detection = detection

    @abstractmethod
    def is_supported(self) -> bool:
        ...

    @abstractmethod
    def config_dir(self) -> Path:
        ...

    @abstractmethod
    def is_installed(self) -> bool:
        ...

    @abstractmethod
    def backup_existing(self) -> Path | None:
        ...

    @abstractmethod
    def install(self) -> None:
        ...

    @abstractmethod
    def verify(self) -> bool:
        ...

    @abstractmethod
    def uninstall(self) -> None:
        ...
