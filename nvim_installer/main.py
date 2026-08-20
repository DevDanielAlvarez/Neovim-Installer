from __future__ import annotations

import sys

import questionary

from nvim_installer.detect import Detection, detect
from nvim_installer.github_releases import get_latest_releases
from nvim_installer.i18n import SUPPORTED_LOCALES, set_locale, t
from nvim_installer.lazyvim.registry import get_strategy as get_lazyvim_strategy
from nvim_installer.platforms.base import InstallerStrategy
from nvim_installer.platforms.registry import get_strategy
from nvim_installer.ui import print_banner, print_error, print_info, print_success, print_warning

_LANGUAGE_PROMPT = "Select your language / Selecciona tu idioma / Selecione seu idioma:"


def _select_language() -> None:
    choice = questionary.select(
        _LANGUAGE_PROMPT,
        choices=list(SUPPORTED_LOCALES.values()),
    ).ask()
    if choice is None:
        set_locale("en")
        return

    for locale, name in SUPPORTED_LOCALES.items():
        if name == choice:
            set_locale(locale)
            return
    set_locale("en")


def _run_install(strategy: InstallerStrategy) -> None:
    releases = get_latest_releases(count=50)
    if not releases:
        print_error(t("releases_fetch_failed"))
        sys.exit(1)

    choice = questionary.select(
        t("install_choose_version"),
        choices=[r.tag_name for r in releases],
    ).ask()
    if choice is None:
        print_warning(t("cancelled"))
        return

    release = next(r for r in releases if r.tag_name == choice)

    try:
        asset = strategy.resolve_asset(release)
    except LookupError as exc:
        print_error(str(exc))
        sys.exit(1)

    confirmed = questionary.confirm(
        t("install_confirm", asset=asset.name, version=release.tag_name)
    ).ask()
    if not confirmed:
        print_warning(t("cancelled"))
        return

    strategy.install(asset, release)

    if strategy.verify():
        print_success(t("install_verified"))
    else:
        print_warning(t("install_verify_failed"))


def _run_uninstall(strategy: InstallerStrategy) -> None:
    installed = strategy.list_installed()
    if not installed:
        print_warning(t("uninstall_none_found"))
        return

    choice = questionary.select(
        t("uninstall_choose_version"),
        choices=installed,
    ).ask()
    if choice is None:
        print_warning(t("cancelled"))
        return

    confirmed = questionary.confirm(t("uninstall_confirm", version=choice)).ask()
    if not confirmed:
        print_warning(t("cancelled"))
        return

    strategy.uninstall(choice)


def _run_lazyvim(detection: Detection) -> None:
    try:
        strategy = get_lazyvim_strategy(detection)
    except NotImplementedError as exc:
        print_error(str(exc))
        return

    config_dir = strategy.config_dir()

    if strategy.is_installed():
        proceed = questionary.confirm(
            t("lazyvim_install_confirm_overwrite", config_dir=config_dir)
        ).ask()
    else:
        proceed = questionary.confirm(
            t("lazyvim_install_confirm", config_dir=config_dir)
        ).ask()
    if not proceed:
        print_warning(t("cancelled"))
        return

    backup_path = strategy.backup_existing()
    if backup_path:
        print_info(t("lazyvim_backup_created_title"), str(backup_path))

    try:
        strategy.install()
    except Exception as exc:
        print_error(t("lazyvim_install_failed", error=exc))
        return

    if strategy.verify():
        print_success(t("lazyvim_install_success"))
    else:
        print_warning(t("lazyvim_install_verify_failed", config_dir=config_dir))


def _run_lazyvim_uninstall(detection: Detection) -> None:
    try:
        strategy = get_lazyvim_strategy(detection)
    except NotImplementedError as exc:
        print_error(str(exc))
        return

    config_dir = strategy.config_dir()

    if not strategy.is_installed():
        print_warning(t("lazyvim_uninstall_none", config_dir=config_dir))
        return

    confirmed = questionary.confirm(
        t("lazyvim_uninstall_confirm", config_dir=config_dir)
    ).ask()
    if not confirmed:
        print_warning(t("cancelled"))
        return

    try:
        strategy.uninstall()
    except Exception as exc:
        print_error(t("lazyvim_uninstall_failed", error=exc))
        return

    print_success(t("lazyvim_uninstall_success", config_dir=config_dir))


def main() -> None:
    print_banner()
    _select_language()

    detection = detect()

    print_info(
        t("system_detected_title"),
        t(
            "system_detected_body",
            os_name=detection.os_name,
            distro=detection.distro_id or "-",
        ),
    )

    labels = {
        "install_nvim": t("menu_install_nvim"),
        "uninstall_nvim": t("menu_uninstall_nvim"),
        "install_lazyvim": t("menu_install_lazyvim"),
        "uninstall_lazyvim": t("menu_uninstall_lazyvim"),
    }
    action_label = questionary.select(
        t("main_menu_prompt"), choices=list(labels.values())
    ).ask()
    if action_label is None:
        print_warning(t("cancelled"))
        sys.exit(0)

    action = next(key for key, label in labels.items() if label == action_label)

    if action == "install_lazyvim":
        _run_lazyvim(detection)
        return

    if action == "uninstall_lazyvim":
        _run_lazyvim_uninstall(detection)
        return

    try:
        strategy = get_strategy(detection)
    except NotImplementedError as exc:
        print_error(str(exc))
        sys.exit(1)

    if action == "install_nvim":
        _run_install(strategy)
    else:
        _run_uninstall(strategy)


if __name__ == "__main__":
    main()
