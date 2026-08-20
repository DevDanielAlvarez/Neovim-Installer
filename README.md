<p align="center">
  <img src="logo.png" alt="nvim-installer" width="180">
</p>

# nvim-installer

Interactive terminal installer for Neovim. Fetches versions straight from
the [official GitHub releases](https://github.com/neovim/neovim/releases)
(instead of relying on your distro's package manager, which is usually
outdated) and lets you pick which one to install or remove, from a simple
menu.

Based on the [official installation doc](https://neovim.io/doc/install/)
for Neovim.

## Installation

```bash
git clone <repo-url> nvim-installer
cd nvim-installer
./install.sh
```

`install.sh` uses [`pipx`](https://pipx.pypa.io/) if it's available
(isolated install, recommended). If `pipx` isn't found, it creates a local
`.venv` inside the project itself and puts a `nvim-installer` command in
`~/.local/bin` (make sure that folder is in your `PATH`).

Requirements: Python 3.10+.

## Usage

```bash
nvim-installer
```

The command first asks for a language (**English**, **Español**, or
**Português (Brasil)**), detects your OS/distro, and shows a menu with
four options:

- **Install a Neovim version** — lists the last 50 Neovim releases
  (fetched live from the GitHub API) for you to pick and download.
- **Uninstall a Neovim version** — lists only the versions this
  installer put on your system, for you to remove.
- **Install the LazyVim starter kit** — backs up your current config
  (if any) and clones the [official LazyVim starter](https://github.com/LazyVim/starter)
  into your Neovim config folder.
- **Uninstall the LazyVim starter kit** — removes the cloned config
  (any backup you made is left untouched).

## Supported platforms

| OS / distro | Status |
|---|---|
| Debian, Ubuntu, Mint, Pop!_OS (`ID_LIKE=debian`) | ✅ |
| Arch, Manjaro | ⏳ planned |
| Fedora, RHEL | ⏳ planned |
| macOS | ⏳ planned |
| Windows | ⏳ planned |

Each row in the table above becomes, in practice, an isolated file inside
`nvim_installer/platforms/` responsible only for that environment —
installing and uninstalling vary from system to system (package manager
vs. official binary, where the PATH lives, etc.), so there's no generic
logic shared between them.

## How it works under the hood (summary)

```
nvim_installer/
├── main.py                 # interactive menu
├── detect.py                # detects OS and, on Linux, the distro
├── github_releases.py       # fetches + caches GitHub releases
├── i18n/                    # translations (en.json, es.json, pt_BR.json)
├── platforms/
│   ├── base.py              # common interface (InstallerStrategy)
│   ├── registry.py          # picks the right strategy for your machine
│   └── linux/debian.py      # strategy for Debian-based distros
└── lazyvim/
    ├── base.py              # common interface (LazyVimStrategy)
    ├── registry.py          # picks the right strategy for your OS
    ├── linux.py             # installs/removes LazyVim on Linux
    ├── macos.py             # same, macOS
    └── windows.py           # same, Windows
```

Architecture details and how to add support for a new distro/OS live in
[`.claude/skills/nvim-installer-architecture/SKILL.md`](.claude/skills/nvim-installer-architecture/SKILL.md)
(binary installation) and
[`.claude/skills/nvim-installer-lazyvim/SKILL.md`](.claude/skills/nvim-installer-lazyvim/SKILL.md)
(LazyVim starter kit).

## Development

```bash
python3 -m venv .venv
.venv/bin/pip install -e .
.venv/bin/nvim-installer
```
