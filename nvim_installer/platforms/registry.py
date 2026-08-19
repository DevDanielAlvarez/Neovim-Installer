from __future__ import annotations

from nvim_installer.detect import Detection
from nvim_installer.platforms.base import InstallerStrategy
from nvim_installer.platforms.linux.debian import DebianInstaller

_STRATEGIES: tuple[type[InstallerStrategy], ...] = (DebianInstaller,)


def get_strategy(detection: Detection) -> InstallerStrategy:
    for strategy_cls in _STRATEGIES:
        strategy = strategy_cls(detection)
        if strategy.is_supported():
            return strategy

    raise NotImplementedError(
        f"Nenhum instalador especialista para {detection.os_name} "
        f"(distro_id={detection.distro_id!r}, distro_like={set(detection.distro_like)!r}) ainda. "
        "Veja .claude/skills/nvim-installer-architecture/SKILL.md para adicionar suporte."
    )
