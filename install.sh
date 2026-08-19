#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
BIN_DIR="$HOME/.local/bin"

if ! command -v python3 >/dev/null 2>&1; then
    echo "python3 não encontrado. Instale o Python 3 primeiro." >&2
    exit 1
fi

if command -v pipx >/dev/null 2>&1; then
    echo "pipx encontrado — instalando nvim-installer de forma isolada..."
    pipx install --force "$PROJECT_DIR"
else
    echo "pipx não encontrado — usando um venv local em $PROJECT_DIR/.venv"
    python3 -m venv "$PROJECT_DIR/.venv"
    "$PROJECT_DIR/.venv/bin/pip" install --quiet --upgrade pip
    "$PROJECT_DIR/.venv/bin/pip" install --quiet "$PROJECT_DIR"

    mkdir -p "$BIN_DIR"
    ln -sf "$PROJECT_DIR/.venv/bin/nvim-installer" "$BIN_DIR/nvim-installer"
fi

echo
echo "Instalado! Rode: nvim-installer"

if ! echo "$PATH" | tr ':' '\n' | grep -qxF "$BIN_DIR"; then
    echo
    echo "Aviso: $BIN_DIR não está no seu PATH ainda."
    echo "Adicione ao seu ~/.bashrc (ou ~/.zshrc) e abra um novo terminal:"
    echo "  export PATH=\"$BIN_DIR:\$PATH\""
fi
