from __future__ import annotations

import os
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

from nvim_installer.lazyvim.base import LazyVimStrategy

_STARTER_REPO_URL = "https://github.com/LazyVim/starter"


class WindowsLazyVimInstaller(LazyVimStrategy):
    def is_supported(self) -> bool:
        return self.detection.os_name == "Windows"

    def config_dir(self) -> Path:
        return Path(os.environ["LOCALAPPDATA"]) / "nvim"

    def is_installed(self) -> bool:
        return self.config_dir().exists()

    def backup_existing(self) -> Path | None:
        config_dir = self.config_dir()
        if not config_dir.exists():
            return None
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup_path = config_dir.with_name(f"nvim.bak-{timestamp}")
        shutil.move(str(config_dir), str(backup_path))
        return backup_path

    def install(self) -> None:
        config_dir = self.config_dir()
        config_dir.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["git", "clone", "--depth", "1", _STARTER_REPO_URL, str(config_dir)],
            check=True,
        )
        shutil.rmtree(config_dir / ".git", ignore_errors=True)

    def verify(self) -> bool:
        return (self.config_dir() / "lua" / "config" / "lazy.lua").exists()

    def uninstall(self) -> None:
        config_dir = self.config_dir()
        if not config_dir.exists():
            raise FileNotFoundError(f"Nenhuma config do Neovim encontrada em {config_dir}")
        shutil.rmtree(config_dir)
