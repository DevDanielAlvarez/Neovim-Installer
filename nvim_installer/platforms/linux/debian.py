from __future__ import annotations

import os
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

import requests

from nvim_installer.github_releases import Asset, Release
from nvim_installer.platforms.base import InstallerStrategy


class DebianInstaller(InstallerStrategy):
    def is_supported(self) -> bool:
        d = self.detection
        return d.os_name == "Linux" and (
            d.distro_id == "debian" or "debian" in d.distro_like
        )

    def resolve_asset(self, release: Release) -> Asset:
        for asset in release.assets:
            name = asset.name.lower()
            if name.endswith(".tar.gz") and "linux" in name and "arm" not in name:
                return asset
        raise LookupError(
            f"Nenhum asset linux x86_64 (.tar.gz) encontrado na release {release.tag_name}"
        )

    def install(self, asset: Asset, release: Release) -> None:
        install_root, bin_dir, is_user_install = self._targets()
        version_dir = install_root / release.tag_name
        if version_dir.exists():
            shutil.rmtree(version_dir)
        version_dir.mkdir(parents=True, exist_ok=True)

        with tempfile.NamedTemporaryFile(suffix=".tar.gz", delete=False) as tmp:
            tmp_path = Path(tmp.name)
        try:
            self._download(asset.url, tmp_path)
            with tarfile.open(tmp_path) as tar:
                top_level = tar.getnames()[0].split("/")[0]
                tar.extractall(version_dir, filter="data")
        finally:
            tmp_path.unlink(missing_ok=True)

        nvim_bin = version_dir / top_level / "bin" / "nvim"
        if not nvim_bin.exists():
            raise FileNotFoundError(
                f"bin/nvim não encontrado dentro do pacote extraído em {nvim_bin}"
            )

        bin_dir.mkdir(parents=True, exist_ok=True)
        symlink = bin_dir / "nvim"
        if symlink.exists() or symlink.is_symlink():
            symlink.unlink()
        symlink.symlink_to(nvim_bin)

        print(f"Neovim {release.tag_name} instalado em {version_dir}")
        print(f"Link criado: {symlink} -> {nvim_bin}")
        if is_user_install:
            print(
                f"Garanta que {bin_dir} está no seu PATH "
                f'(ex: adicione \'export PATH="{bin_dir}:$PATH"\' ao seu ~/.bashrc).'
            )

    def verify(self) -> bool:
        try:
            result = subprocess.run(
                ["nvim", "--version"], capture_output=True, text=True, timeout=10
            )
        except FileNotFoundError:
            return False
        return result.returncode == 0

    def list_installed(self) -> list[str]:
        install_root, _, _ = self._targets()
        if not install_root.exists():
            return []
        return sorted(
            (p.name for p in install_root.iterdir() if p.is_dir()), reverse=True
        )

    def uninstall(self, version: str) -> None:
        install_root, bin_dir, _ = self._targets()
        version_dir = install_root / version
        if not version_dir.exists():
            raise FileNotFoundError(f"Versão {version} não está instalada em {version_dir}")

        symlink = bin_dir / "nvim"
        if symlink.is_symlink() and version_dir in symlink.resolve().parents:
            symlink.unlink()
            print(f"Link {symlink} removido (apontava para a versão desinstalada).")

        shutil.rmtree(version_dir)
        print(f"Neovim {version} removido de {version_dir}")

    def _targets(self) -> tuple[Path, Path, bool]:
        if os.geteuid() == 0:
            return Path("/opt/nvim-installer"), Path("/usr/local/bin"), False
        return (
            Path.home() / ".local/share/nvim-installer",
            Path.home() / ".local/bin",
            True,
        )

    @staticmethod
    def _download(url: str, destination: Path) -> None:
        with requests.get(url, stream=True, timeout=30) as response:
            response.raise_for_status()
            total = int(response.headers.get("content-length", 0))
            downloaded = 0
            with destination.open("wb") as fh:
                for chunk in response.iter_content(chunk_size=1024 * 256):
                    fh.write(chunk)
                    downloaded += len(chunk)
                    if total:
                        pct = downloaded * 100 // total
                        print(f"\rBaixando... {pct}%", end="", flush=True)
            print()
