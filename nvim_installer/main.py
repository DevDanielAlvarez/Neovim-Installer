from __future__ import annotations

import sys

import questionary

from nvim_installer.detect import detect
from nvim_installer.github_releases import get_latest_releases
from nvim_installer.platforms.base import InstallerStrategy
from nvim_installer.platforms.registry import get_strategy


def _run_install(strategy: InstallerStrategy) -> None:
    releases = get_latest_releases(count=50)
    if not releases:
        print("Não foi possível obter releases do Neovim no GitHub.")
        sys.exit(1)

    choice = questionary.select(
        "Escolha a versão do Neovim para instalar:",
        choices=[r.tag_name for r in releases],
    ).ask()
    if choice is None:
        print("Cancelado.")
        return

    release = next(r for r in releases if r.tag_name == choice)

    try:
        asset = strategy.resolve_asset(release)
    except LookupError as exc:
        print(f"Erro: {exc}")
        sys.exit(1)

    confirmed = questionary.confirm(f"Instalar {asset.name} ({release.tag_name})?").ask()
    if not confirmed:
        print("Cancelado.")
        return

    strategy.install(asset, release)

    if strategy.verify():
        print("Instalação verificada com sucesso (nvim --version funcionando).")
    else:
        print("Aviso: não consegui verificar 'nvim --version' automaticamente. Confira seu PATH.")


def _run_uninstall(strategy: InstallerStrategy) -> None:
    installed = strategy.list_installed()
    if not installed:
        print("Nenhuma versão instalada por este instalador foi encontrada.")
        return

    choice = questionary.select(
        "Escolha a versão do Neovim para desinstalar:",
        choices=installed,
    ).ask()
    if choice is None:
        print("Cancelado.")
        return

    confirmed = questionary.confirm(f"Remover o Neovim {choice}?").ask()
    if not confirmed:
        print("Cancelado.")
        return

    strategy.uninstall(choice)


def main() -> None:
    detection = detect()
    print(f"Sistema detectado: {detection.os_name} (distro={detection.distro_id or '-'})")

    try:
        strategy = get_strategy(detection)
    except NotImplementedError as exc:
        print(f"Erro: {exc}")
        sys.exit(1)

    action = questionary.select(
        "O que você quer fazer?",
        choices=["Instalar uma versão", "Desinstalar uma versão"],
    ).ask()
    if action is None:
        print("Cancelado.")
        sys.exit(0)

    if action == "Instalar uma versão":
        _run_install(strategy)
    else:
        _run_uninstall(strategy)


if __name__ == "__main__":
    main()
