# Manual de Instalacao — Pomodoro Timer v1.0.0

## Requisitos

- **Python 3.6+** (pre-instalado no Linux Mint)
- **python3-tk** (tkinter)
- **notify-send** (pre-instalado no Linux Mint)
- Sistema operacional: Linux com X11 (Cinnamon, XFCE, GNOME, KDE, etc.)

---

## Passo 1 — Instalar dependencias

Abra o terminal e execute:

```bash
sudo apt update
sudo apt install -y python3-tk
```

> No Linux Mint, `python3` e `notify-send` ja vem instalados.
> O `python3-tk` pode ja estar presente — o comando acima garante.

---

## Passo 2 — Baixar os arquivos

Crie uma pasta para o projeto e copie os arquivos:

```bash
mkdir -p ~/pomodoro
cp /caminho/dos/downloads/pomodoro.py ~/pomodoro/
cp /caminho/dos/downloads/install.sh ~/pomodoro/
chmod +x ~/pomodoro/install.sh
chmod +x ~/pomodoro/pomodoro.py
```

---

## Passo 3 — Executar o instalador

```bash
cd ~/pomodoro
./install.sh
```

O instalador ira:

1. Verificar se Python3 e tkinter estao instalados
2. Criar o diretorio `~/.local/share/pomodoro-timer/`
3. Copiar `pomodoro.py` para o diretorio de instalacao
4. Criar o launcher `~/.local/bin/pomodoro`
5. Criar um icone SVG
6. Registrar o aplicativo no menu do sistema (`.desktop` file)

---

## Passo 4 — Executar o aplicativo

### Pelo terminal:

```bash
pomodoro
```

> Se o comando nao for encontrado, adicione `~/.local/bin` ao PATH:
> ```bash
> echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
> source ~/.bashrc
> ```

### Pelo menu do sistema:

Procure por **"Pomodoro Timer"** no menu de aplicativos do Cinnamon/XFCE/GNOME.

### Direto sem instalar:

```bash
python3 ~/pomodoro/pomodoro.py
```

---

## Verificar a instalacao

Apos instalar, os seguintes arquivos devem existir:

| Arquivo | Caminho |
|---------|---------|
| Aplicativo | `~/.local/share/pomodoro-timer/pomodoro.py` |
| Launcher | `~/.local/bin/pomodoro` |
| Icone | `~/.local/share/pomodoro-timer/pomodoro.svg` |
| Desktop entry | `~/.local/share/applications/pomodoro-timer.desktop` |

As configuracoes e historico sao criados automaticamente em:

| Arquivo | Caminho |
|---------|---------|
| Configuracoes | `~/.config/pomodoro-timer/config.json` |
| Historico | `~/.config/pomodoro-timer/history.json` |

---

## Desinstalacao completa

Para remover todos os vestigios da instalacao:

```bash
rm -rf ~/.local/share/pomodoro-timer
rm -f ~/.local/bin/pomodoro
rm -f ~/.local/share/applications/pomodoro-timer.desktop
rm -rf ~/.config/pomodoro-timer
```

---

## Atualizacao

Para atualizar para uma nova versao, basta substituir o arquivo principal:

```bash
cp /caminho/do/novo/pomodoro.py ~/.local/share/pomodoro-timer/pomodoro.py
```

Ou rode o `install.sh` novamente — ele sobrescreve os arquivos existentes.

---

*Pomodoro Timer v1.0.0 — Desenvolvido por rorampy*
