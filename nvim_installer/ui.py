from __future__ import annotations

import pyfiglet
from rich.align import Align
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()

_BANNER = pyfiglet.figlet_format("nvim-installer", font="small")


def print_banner() -> None:
    banner = Panel(
        Text(_BANNER.rstrip("\n"), style="bold green"),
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
