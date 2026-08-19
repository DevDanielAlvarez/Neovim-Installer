---
name: nvim-installer-architecture
description: "Arquitetura obrigatória do instalador interativo de Neovim (Python). Use SEMPRE que for criar, editar ou revisar: o menu interativo de versões, a lógica de detecção de OS/distro, ou qualquer 'arquivo especialista' de instalação (ex: platforms/linux/debian.py, platforms/linux/arch.py, platforms/macos.py, platforms/windows.py). Dispare quando o pedido envolver 'adicionar suporte a', 'nova distro', 'novo OS', 'baixar versão do nvim', 'listar releases', 'instalar neovim em X'. Cobre: fonte de versões (GitHub Releases API), interface comum InstallerStrategy, dispatcher de detecção, e a regra de que cada distro/OS tem seu próprio arquivo isolado. Não use para features fora do escopo do instalador (ex: configuração do próprio Neovim/dotfiles)."
---

# Arquitetura — Instalador Interativo de Neovim

Stack: **Python**. Referências oficiais do projeto:
- Doc de instalação: https://neovim.io/doc/install/
- Releases: https://github.com/neovim/neovim/releases (API: `https://api.github.com/repos/neovim/neovim/releases`)

## Regra inegociável

**Cada distro/OS tem um "arquivo especialista" isolado.** Toda a lógica de como
baixar e instalar o Neovim naquele ambiente específico (nome do asset,
gerenciador de pacotes vs binário oficial, onde extrair, como colocar no
PATH) vive **só** naquele arquivo. Nunca centralize `if distro == "arch"` /
`elif distro == "debian"` dentro de um único módulo gigante — isso é o que
essa arquitetura existe para evitar.

Quando for adicionar suporte a uma distro/OS nova (ex: Arch), a tarefa é
criar **um novo arquivo** implementando a interface comum — não editar os
arquivos existentes.

## Estrutura de diretórios (convenção)

```
nvim_installer/
├── main.py                     # entry point: menu interativo (escolher versão, confirmar OS detectado)
├── detect.py                   # detecção de OS e, no caso Linux, de distro
├── github_releases.py          # busca + cache das releases via GitHub API
├── platforms/
│   ├── base.py                 # InstallerStrategy (interface/ABC comum)
│   ├── registry.py             # dispatcher: mapeia (os, distro) -> strategy
│   ├── linux/
│   │   ├── debian.py           # Debian, Ubuntu, Mint, Pop!_OS, etc (apt/apt-get, ID_LIKE=debian)
│   │   ├── arch.py             # (futuro) Arch, Manjaro — pacman/AUR
│   │   └── fedora.py           # (futuro) Fedora, RHEL — dnf
│   ├── macos.py                # (futuro) Homebrew ou binário oficial
│   └── windows.py              # (futuro) winget/choco ou binário oficial
pyproject.toml                     # empacotamento — expõe o comando `nvim-installer`
install.sh                         # bootstrap pro usuário final (ver seção "Distribuição")
```

## Fonte de versões — `github_releases.py`

- Busca a lista de releases em `https://api.github.com/repos/neovim/neovim/releases`.
- Nunca hardcodar números de versão — sempre buscar dinamicamente.
- Exibir **as últimas 50** no menu interativo (mais recente primeiro).
- Cachear a resposta (ex: arquivo local com TTL curto) para não estourar
  rate limit da API do GitHub em uso repetido.
- Cada release do GitHub expõe `assets[]` com os binários por plataforma
  (ex: `nvim-linux-x86_64.tar.gz`, `nvim-macos-x86_64.tar.gz`,
  `nvim-win64.zip`) — é isso que cada arquivo especialista consome.

## Detecção — `detect.py`

1. `platform.system()` → `"Linux"`, `"Darwin"`, `"Windows"`.
2. Se Linux: parsear `/etc/os-release` (`ID` e `ID_LIKE`) para decidir a
   família de distro (ex: `ID_LIKE=debian` cobre Ubuntu/Mint/Pop!_OS além
   de Debian puro).
3. O resultado da detecção é repassado ao `registry.py`, que escolhe qual
   arquivo especialista instanciar. Detecção nunca decide *como* instalar —
   só *qual estratégia* usar.

## Interface comum — `platforms/base.py`

Todo arquivo especialista implementa a mesma interface (`InstallerStrategy`),
aproximadamente:

- `is_supported() -> bool` — essa estratégia serve pro ambiente atual?
- `resolve_asset(version: str, releases: list) -> Asset` — qual asset da
  release baixar para esse OS/arquitetura.
- `install(asset: Asset) -> None` — baixa, extrai/instala, e garante que
  `nvim` fica no PATH.
- `verify() -> bool` — roda `nvim --version` pra confirmar sucesso.
- `list_installed() -> list[str]` — quais versões esse instalador já colocou
  no sistema (lê o próprio diretório de instalação, não pergunta ao SO).
- `uninstall(version: str) -> None` — remove uma versão instalada.

Isso garante que `main.py` e o `registry.py` nunca precisam saber os
detalhes de nenhuma distro específica — só chamam essa interface.

**Desinstalação segue a mesma regra de isolamento que a instalação**: não
existe um "uninstaller genérico" separado. `list_installed`/`uninstall`
vivem no mesmo arquivo especialista da distro/OS (ex: dentro de
`debian.py`), porque a forma de desinstalar também varia — remover uma
pasta e um symlink é diferente de rodar `pacman -R` ou reverter algo que
foi instalado via gerenciador de pacotes nativo. Ao adicionar uma
distro/OS nova, o arquivo especialista já nasce implementando os dois
lados (instalar e desinstalar) da interface.

## Debian-based (`platforms/linux/debian.py`) — primeira estratégia implementada

Cobre Debian, Ubuntu, Mint, Pop!_OS e qualquer distro com `ID_LIKE=debian`.
Preferir o binário oficial via GitHub Releases (`nvim-linux-x86_64.tar.gz`,
seguindo a doc oficial) em vez do pacote do `apt`, porque o `apt` costuma
ter uma versão desatualizada do Neovim nos repositórios padrão. Extrair em
algo como `/opt/nvim` (ou `~/.local/share/nvim-installer/<version>` se sem
sudo) e symlink do binário em um diretório já no PATH.

Desinstalar nesse caso é local e não envolve gerenciador de pacotes: cada
versão vive na sua própria pasta (`<install_root>/<tag>`), então
`uninstall` só apaga essa pasta e, se o symlink em `bin_dir/nvim` apontava
pra ela, remove o symlink também (sem tentar adivinhar/relinkar outra
versão automaticamente).

## Distribuição — `pyproject.toml` + `install.sh`

O objetivo é o usuário final rodar só `nvim-installer` no terminal, sem
saber que é Python por baixo. Isso é resolvido em duas camadas, não uma
gambiarra de PATH manual:

- `pyproject.toml` declara `[project.scripts] nvim-installer =
  "nvim_installer.main:main"` — é o jeito padrão do Python de expor um
  pacote como comando de terminal. Instalando o projeto (`pip install .`
  ou `pipx install .`) o próprio `pip`/`pipx` gera o executável
  `nvim-installer` dentro do venv/isolamento, com o shebang já apontando
  pro Python certo.
- `install.sh` é o bootstrap de um comando só pro usuário final: se tiver
  `pipx` instalado, usa (`pipx install .` — isolado, não precisa lembrar
  de venv). Senão, cria um `.venv` no próprio diretório do projeto,
  instala o pacote nele, e cria um symlink de
  `.venv/bin/nvim-installer` pra `~/.local/bin/nvim-installer` (mesma
  convenção de PATH que a instalação do próprio Neovim já usa).

Não recriar isso como um script bash escrito à mão chamando `python -m
nvim_installer.main` — isso já foi tentado e tem pegadinha de PATH/cwd
(o `python -m` só acha o pacote se o cwd for a raiz do projeto). Usar o
mecanismo padrão de `[project.scripts]` evita reinventar essa parte.

## Ao adicionar uma nova distro/OS (ex: Arch)

1. Criar `platforms/linux/arch.py` implementando `InstallerStrategy`.
2. Registrar em `registry.py` (mapear `ID`/`ID_LIKE` → nova classe).
3. Não tocar em `debian.py` nem em nenhum outro especialista existente.
