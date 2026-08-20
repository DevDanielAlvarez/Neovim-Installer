from __future__ import annotations

from nvim_installer.detect import Detection
from nvim_installer.lazyvim.base import LazyVimStrategy
from nvim_installer.lazyvim.linux import LinuxLazyVimInstaller
from nvim_installer.lazyvim.macos import MacLazyVimInstaller
from nvim_installer.lazyvim.windows import WindowsLazyVimInstaller

_STRATEGIES: tuple[type[LazyVimStrategy], ...] = (
    LinuxLazyVimInstaller,
    MacLazyVimInstaller,
    WindowsLazyVimInstaller,
)


def get_strategy(detection: Detection) -> LazyVimStrategy:
    for strategy_cls in _STRATEGIES:
        strategy = strategy_cls(detection)
        if strategy.is_supported():
            return strategy

    raise NotImplementedError(
        f"Nenhum instalador de LazyVim especialista para {detection.os_name} ainda. "
        "Veja .claude/skills/nvim-installer-lazyvim/SKILL.md para adicionar suporte."
    )
