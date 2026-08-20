from __future__ import annotations

import pyfiglet
from rich.align import Align
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()

_BANNER_TOP = pyfiglet.figlet_format("nvim", font="ansi_shadow").rstrip("\n").splitlines()
_BANNER_BOTTOM = pyfiglet.figlet_format("installer", font="ansi_shadow").rstrip("\n").splitlines()
_BANNER_WIDTH = max(len(line) for line in _BANNER_TOP + _BANNER_BOTTOM)
_BANNER = "\n".join(
    [line.center(_BANNER_WIDTH) for line in _BANNER_TOP]
    + [""]
    + [line.center(_BANNER_WIDTH) for line in _BANNER_BOTTOM]
)


def print_banner() -> None:
    banner = Panel(
        Text(_BANNER, style="bold green"),
        border_style="bright_blue",
        padding=(0, 2),
        expand=False,
    )
    console.print(Align.center(banner))


def print_info(title: str, body: str) -> None:
    console.print(Panel(body, title=title, border_style="cyan", padding=(0, 1)))


def print_success(message: str) -> None:
    console.print(Panel(f"[bold green]✓[/] {message}", border_style="green", padding=(0, 1)))


def print_warning(message: str) -> None:
    console.print(Panel(f"[bold yellow]![/] {message}", border_style="yellow", padding=(0, 1)))


def print_error(message: str) -> None:
    console.print(Panel(f"[bold red]✗[/] {message}", border_style="red", padding=(0, 1)))
