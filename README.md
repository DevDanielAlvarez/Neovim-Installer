<p align="center">
  <img src="logo.png" alt="nvim-installer" width="180">
</p>

# nvim-installer

Instalador interativo de Neovim via terminal. Busca as versões direto dos
[releases oficiais no GitHub](https://github.com/neovim/neovim/releases)
(sem depender do pacote, geralmente desatualizado, do gerenciador de
pacotes da sua distro) e te deixa escolher qual instalar ou remover, num
menu simples.

Baseado na [doc oficial de instalação](https://neovim.io/doc/install/) do
Neovim.

## Instalação

```bash
git clone <url-do-repo> nvim-installer
cd nvim-installer
./install.sh
```

O `install.sh` usa [`pipx`](https://pipx.pypa.io/) se estiver disponível
(instalação isolada, recomendado). Se não tiver `pipx`, ele cria um `.venv`
local dentro do próprio projeto e coloca um `nvim-installer` em
`~/.local/bin` (garanta que essa pasta está no seu `PATH`).

Requisitos: Python 3.10+.

## Uso

```bash
nvim-installer
```

O comando primeiro pergunta o idioma (**English**, **Español** ou
**Português (Brasil)**), detecta seu sistema operacional/distro, e
mostra um menu com quatro opções:

- **Instalar uma versão do Neovim** — lista as últimas 50 versões do
  Neovim (buscadas ao vivo na API do GitHub) pra você escolher e
  baixar.
- **Desinstalar uma versão do Neovim** — lista só as versões que este
  instalador colocou no seu sistema, pra você remover.
- **Instalar o LazyVim starter kit** — faz backup da sua config atual
  (se houver) e clona o [starter oficial do LazyVim](https://github.com/LazyVim/starter)
  na pasta de config do Neovim.
- **Desinstalar o LazyVim starter kit** — remove a config clonada
  (o backup, se você tiver feito um, não é apagado).

## Plataformas suportadas

| SO / distro | Status |
|---|---|
| Debian, Ubuntu, Mint, Pop!_OS (`ID_LIKE=debian`) | ✅ |
| Arch, Manjaro | ⏳ planejado |
| Fedora, RHEL | ⏳ planejado |
| macOS | ⏳ planejado |
| Windows | ⏳ planejado |

Cada linha da tabela acima vira, na prática, um arquivo isolado dentro de
`nvim_installer/platforms/` responsável só por aquele ambiente — instalar
e desinstalar variam de sistema pra sistema (gerenciador de pacotes vs.
binário oficial, onde fica o PATH, etc.), então não existe lógica
genérica compartilhada entre eles.

## Como funciona por baixo (resumo)

```
nvim_installer/
├── main.py                 # menu interativo
├── detect.py                # detecta OS e, no Linux, a distro
├── github_releases.py       # busca + cacheia as releases do GitHub
├── i18n/                    # traduções (en.json, es.json, pt_BR.json)
├── platforms/
│   ├── base.py              # interface comum (InstallerStrategy)
│   ├── registry.py          # escolhe a estratégia certa pra sua máquina
│   └── linux/debian.py      # estratégia pra distros baseadas em Debian
└── lazyvim/
    ├── base.py              # interface comum (LazyVimStrategy)
    ├── registry.py          # escolhe a estratégia certa pro seu OS
    ├── linux.py             # instala/remove o LazyVim no Linux
    ├── macos.py             # idem, macOS
    └── windows.py           # idem, Windows
```

Detalhes de arquitetura e como adicionar suporte a uma distro/OS nova
estão em
[`.claude/skills/nvim-installer-architecture/SKILL.md`](.claude/skills/nvim-installer-architecture/SKILL.md)
(instalação do binário) e
[`.claude/skills/nvim-installer-lazyvim/SKILL.md`](.claude/skills/nvim-installer-lazyvim/SKILL.md)
(LazyVim starter kit).

## Desenvolvimento

```bash
python3 -m venv .venv
.venv/bin/pip install -e .
.venv/bin/nvim-installer
```
