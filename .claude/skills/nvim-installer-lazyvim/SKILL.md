---
name: nvim-installer-lazyvim
description: "Plano de arquitetura para a opção 'instalar o LazyVim starter kit' no instalador interativo de Neovim (Python). Use SEMPRE que for criar, editar ou revisar qualquer arquivo dentro de nvim_installer/lazyvim/, ou o item de menu de instalar o LazyVim starter kit. Dispare quando o pedido envolver 'lazyvim', 'starter kit', 'instalar config do neovim', 'clonar o starter'. Cobre: fonte oficial (lazyvim.org/installation, github.com/LazyVim/starter), a interface comum LazyVimStrategy, e a regra de que cada OS (Linux/macOS/Windows) tem seu próprio arquivo especialista — mesma regra de isolamento do skill nvim-installer-architecture, mas para um módulo diferente (lazyvim/, não platforms/). Não use para a lógica de baixar o binário do Neovim em si (isso é nvim-installer-architecture)."
---

# Plano — Instalar o LazyVim starter kit

Referências oficiais:
- https://www.lazyvim.org/
- https://www.lazyvim.org/installation
- Repo clonado na instalação: https://github.com/LazyVim/starter

## O que é, de fato, "instalar o LazyVim"

Não existe binário nem gerenciador de pacotes pro LazyVim em si — é uma
config pronta pro Neovim. Instalar é:

1. Fazer backup da config atual do Neovim (se existir).
2. `git clone https://github.com/LazyVim/starter <config_dir_do_nvim>`.
3. Apagar a pasta `.git` clonada (pra virar a config da pessoa, não um
   fork do starter).
4. Recomendar rodar `nvim` e depois `:LazyHealth` pra conferir se tudo
   carregou certo.

Requisitos (o instalador **avisa**, mas não instala por conta própria):
Neovim >= 0.11.2, git >= 2.19, e opcionalmente C compiler, `ripgrep`,
`fd`, `lazygit`, e uma Nerd Font (>= v3.0) pros ícones.

## O que varia por OS (e por quê cada um precisa de arquivo próprio)

O `git clone` em si é idêntico em qualquer lugar — o que muda é **onde**
a config do Neovim mora em cada OS, e é isso que já justifica, pela
mesma regra do `nvim-installer-architecture`, um arquivo especialista
por OS:

| OS | config dir | data dir | state dir | cache dir |
|---|---|---|---|---|
| Linux | `~/.config/nvim` | `~/.local/share/nvim` | `~/.local/state/nvim` | `~/.cache/nvim` |
| macOS | `~/.config/nvim` | `~/.local/share/nvim` | `~/.local/state/nvim` | `~/.cache/nvim` |
| Windows | `%LOCALAPPDATA%\nvim` | `%LOCALAPPDATA%\nvim-data` | (mesma) | (mesma) |

Linux e macOS usam os mesmos paths *hoje*, mas continuam sendo dois
arquivos separados — mesmo raciocínio do `debian.py` vs `arch.py`: no
dia que macOS precisar de algo específico (ex: lidar com Gatekeeper, ou
um path diferente pro Nerd Font), isso não deve tocar no arquivo do
Linux. Nunca fundir os dois com `if sistema == "Darwin"`.

Importante: **isso não varia por distro Linux.** LazyVim não liga pra
apt vs pacman vs dnf — só pro path da config, que é o mesmo em qualquer
distro. Por isso esse módulo é organizado por **OS**, não por distro
como `platforms/`.

## Por que é um módulo isolado de `platforms/`

`nvim_installer/platforms/` já existe e cuida de instalar o **binário**
do Neovim (varia por distro/gerenciador de pacote). Isso aqui cuida da
**configuração** (varia só por OS). São responsabilidades diferentes —
não reaproveitar `InstallerStrategy` nem misturar os dois num arquivo
só. Novo módulo: `nvim_installer/lazyvim/`.

## Estrutura de diretórios (convenção)

```
nvim_installer/
├── lazyvim/
│   ├── base.py            # LazyVimStrategy (ABC) — interface comum
│   ├── registry.py        # dispatcher: Detection -> specialist
│   ├── linux.py           # LinuxLazyVimInstaller
│   ├── macos.py           # MacLazyVimInstaller
│   └── windows.py         # WindowsLazyVimInstaller
```

## Interface comum — `lazyvim/base.py`

```python
class LazyVimStrategy(ABC):
    def is_supported(self) -> bool: ...
    def config_dir(self) -> Path: ...
    def is_installed(self) -> bool: ...            # já tem uma config aqui?
    def backup_existing(self) -> Path | None: ...  # move p/ <dir>.bak-<timestamp>; None se não tinha nada
    def install(self) -> None: ...                 # git clone starter -> config_dir, remove .git
    def verify(self) -> bool: ...                  # confere marcador do LazyVim (ex: lua/config/lazy.lua)
    def uninstall(self) -> None: ...                # remove config_dir (não mexe em backups já feitos)
```

Igual à regra do outro skill: `main.py`/`registry.py` só chamam essa
interface, nunca sabem o path exato de cada OS.

## Linux (`lazyvim/linux.py`) e macOS (`lazyvim/macos.py`)

- `config_dir()` = `~/.config/nvim`.
- `backup_existing()`: se `config_dir` existir, `mv` pra
  `~/.config/nvim.bak-<timestamp>`. Opcionalmente avisar sobre
  `~/.local/share/nvim`, `~/.local/state/nvim`, `~/.cache/nvim` (não é
  obrigatório apagar pra o starter funcionar, mas cache de plugin
  antigo pode confundir — mencionar na mensagem, sem forçar).
- `install()`: `git clone --depth 1
  https://github.com/LazyVim/starter <config_dir>`, depois
  `shutil.rmtree(config_dir / ".git")`.
- `verify()`: `(config_dir / "lua/config/lazy.lua").exists()`.
- `uninstall()`: `shutil.rmtree(config_dir)` (erro se não existir). Só
  remove o `config_dir` — não toca em backups (`nvim.bak-*`) nem em
  `~/.local/share/nvim` / `state` / `cache`, porque esses não são
  exclusivos do LazyVim e o instalador não tem certeza do que mais
  vive lá.
- Os dois arquivos começam com a mesma lógica porque os paths são
  iguais hoje — não é permissão pra um importar/herdar do outro; cada
  um implementa a interface do zero (mesma regra dos especialistas de
  `platforms/`).

## Windows (`lazyvim/windows.py`)

- `config_dir()` = `Path(os.environ["LOCALAPPDATA"]) / "nvim"` — nunca
  usar `~`/`Path.home()` aqui, porque no Windows isso não aponta pro
  lugar certo da config do Neovim.
- Resto do fluxo (backup/install/verify) segue a mesma lógica, só o
  path muda.

## Integração com `main.py`

Dois itens no menu principal: **"Instalar o LazyVim starter kit"** e
**"Desinstalar o LazyVim starter kit"**, irmãos de "Instalar uma
versão do Neovim" / "Desinstalar uma versão do Neovim".

Instalar:
1. `detect()` (já existe, reaproveitado — a detecção não muda).
2. `lazyvim.registry.get_strategy(detection)`.
3. Se `strategy.is_installed()`: avisar e confirmar antes de
   sobrescrever (a instalação sempre faz backup, nunca apaga direto).
4. Confirmar com o usuário, rodar `backup_existing()` + `install()`.
5. `verify()` → `print_success`/`print_warning`, e lembrar de rodar
   `:LazyHealth` dentro do Neovim.

Desinstalar:
1. `lazyvim.registry.get_strategy(detection)`.
2. Se `not strategy.is_installed()`: avisar que não há nada pra
   remover, sem perguntar nada.
3. Confirmar com o usuário (mensagem deixa claro que apaga
   `config_dir`).
4. `strategy.uninstall()` → `print_success`/`print_error`.

Ambos os fluxos resolvem a estratégia do LazyVim **antes e
independente** da estratégia de binário do Neovim (`platforms/`) — não
faz sentido travar o menu do LazyVim só porque o OS atual ainda não tem
um especialista de binário implementado.

Continua fora do escopo instalar Neovim junto — se a pessoa ainda não
tem `nvim`/`git` no PATH, avisar e apontar pro fluxo de instalação do
Neovim que já existe, não instalar por baixo dos panos.

## Fora de escopo (por enquanto)

- Instalar dependências externas (`git`, C compiler, `ripgrep`, `fd`,
  Nerd Font) — só avisar que são necessárias/recomendadas.
- Restaurar automaticamente um backup ao desinstalar. `uninstall()` só
  apaga; se a pessoa quiser voltar pro que tinha antes, o backup
  (`nvim.bak-<timestamp>`) continua no disco pra ela renomear na mão.

## Ao adicionar um OS novo aqui

1. Criar `lazyvim/<os>.py` implementando `LazyVimStrategy`.
2. Registrar em `lazyvim/registry.py`.
3. Não tocar nos outros arquivos de `lazyvim/` nem em `platforms/`.
