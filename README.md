<p align="center">
  <img src="https://img.shields.io/badge/version-1.0.0-ff4d6a?style=for-the-badge" alt="Version">
  <img src="https://img.shields.io/badge/python-3.6+-4fc3f7?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/platform-Linux-69f0ae?style=for-the-badge&logo=linux&logoColor=white" alt="Linux">
  <img src="https://img.shields.io/badge/GUI-Tkinter-b388ff?style=for-the-badge" alt="Tkinter">
  <img src="https://img.shields.io/badge/license-MIT-ffd740?style=for-the-badge" alt="License">
</p>

<h1 align="center">🍅 Pomodoro Timer</h1>

<p align="center">
  <strong>Aplicativo desktop de produtividade para Linux</strong><br>
  <em>Pomodoro • Timer • Cronômetro — tudo em uma janela só</em>
</p>

<p align="center">
  <sub>Desenvolvido por <strong>rorampy</strong></sub>
</p>

---

## ✨ O que é?

Um timer de produtividade completo, com visual dark moderno e três modos de trabalho integrados. Desenvolvido em Python/Tkinter, roda nativamente no Linux sem dependências externas pesadas.

Ideal pra quem quer aplicar a **Técnica Pomodoro** ou simplesmente precisa de um timer/cronômetro sempre visível na tela.

---

## 🎯 Funcionalidades

<table>
<tr>
<td width="33%" valign="top">

### 🍅 Pomodoro
- Ciclos automáticos de foco e pausa
- 25min → 5min → a cada 4 ciclos → 15min
- Indicadores visuais de ciclo
- Todos os tempos configuráveis

</td>
<td width="33%" valign="top">

### ⏱ Timer
- Contagem regressiva livre
- Ajuste com botões -5/-1/+1/+5
- Alarme sonoro + visual ao zerar
- Tempo padrão configurável

</td>
<td width="33%" valign="top">

### ⏲ Cronômetro
- Contagem progressiva sem limite
- Arco circular gira a cada 60s
- Ideal pra medir tarefas
- Sem teto de tempo

</td>
</tr>
</table>

### 📊 Histórico de Sessões
- Todas as sessões são salvas automaticamente
- Resumo: tempo hoje, na semana, total geral
- Contagem de ciclos Pomodoro completados
- Últimas 80 sessões com modo, data e duração

### ⚙ Configurações
- Tempos de foco, pausa curta, pausa longa
- Ciclos antes da pausa longa
- Timer padrão, opacidade da janela
- Toggle de som de notificação
- Persistência em JSON

### 🔔 Notificações
- Notificação do sistema (`notify-send`)
- Som de alarme (`canberra-gtk-play` / `paplay`)
- Flash visual na janela

---

## 🖥 Interface

```
┌──────────────────────────────────────────────────────────┐
│  TIMER  │  CONFIGURACOES  │  HISTORICO  │         FIXAR  │
├──────────────────────────────────────────────────────────┤
│    ┌─ POMODORO ─┐  ┌─ TIMER ─┐  ┌─ CRONOMETRO ─┐       │
│                                                          │
│                    ╭─────────╮                           │
│                   ╱  ·····    ╲                          │
│                  │   25:00     │                         │
│                  │    FOCO     │                         │
│                   ╲  ● ○ ○ ○ ╱                          │
│                    ╰─────────╯                           │
│                                                          │
│          [ Iniciar ]  [ Reset ]  [ Pular ]               │
│                                                          │
│                  Pronto para focar                        │
│                                                          │
│  ⚡ rorampy                                    v1.0.0    │
└──────────────────────────────────────────────────────────┘
```

---

## 🚀 Instalação

### Rápida (com script)

```bash
# Clone o repositório
git clone https://github.com/rorampy/pomodoro-timer.git
cd pomodoro-timer

# Instale
chmod +x install.sh
./install.sh

# Execute
pomodoro
```

### Manual

```bash
# Instale a dependência
sudo apt install python3-tk

# Execute direto
python3 pomodoro.py
```

### Requisitos

| Dependência | Observação |
|-------------|------------|
| Python 3.6+ | Pré-instalado no Linux Mint / Ubuntu |
| python3-tk | `sudo apt install python3-tk` |
| notify-send | Pré-instalado no Linux Mint |

> **Zero dependências pip.** Tudo usa a biblioteca padrão do Python.

---

## 📁 Estrutura

```
pomodoro-timer/
├── pomodoro.py        # Código fonte principal
├── install.sh         # Instalador automatizado
├── INSTALACAO.md      # Manual de instalação
├── DOCUMENTACAO.md    # Documentação técnica completa
├── CHANGELOG.md       # Histórico de versões
└── README.md          # Este arquivo
```

### Arquivos gerados após instalação

```
~/.local/share/pomodoro-timer/    # App + ícone
~/.local/bin/pomodoro              # Launcher
~/.local/share/applications/       # Desktop entry
~/.config/pomodoro-timer/          # Config + histórico (JSON)
```

---

## 🗑 Desinstalação

```bash
rm -rf ~/.local/share/pomodoro-timer
rm -f ~/.local/bin/pomodoro
rm -f ~/.local/share/applications/pomodoro-timer.desktop
rm -rf ~/.config/pomodoro-timer
```

---

## 🎨 Paleta de Cores

| Elemento | Hex | Preview |
|----------|-----|---------|
| Fundo | `#0b0e1a` | ![#0b0e1a](https://via.placeholder.com/12/0b0e1a/0b0e1a.png) |
| Foco | `#ff4d6a` | ![#ff4d6a](https://via.placeholder.com/12/ff4d6a/ff4d6a.png) |
| Pausa curta | `#69f0ae` | ![#69f0ae](https://via.placeholder.com/12/69f0ae/69f0ae.png) |
| Pausa longa | `#ffd740` | ![#ffd740](https://via.placeholder.com/12/ffd740/ffd740.png) |
| Timer | `#4fc3f7` | ![#4fc3f7](https://via.placeholder.com/12/4fc3f7/4fc3f7.png) |
| Cronômetro | `#b388ff` | ![#b388ff](https://via.placeholder.com/12/b388ff/b388ff.png) |

---

## 🛠 Tecnologias

- **Python 3** — Linguagem principal
- **Tkinter** — Interface gráfica nativa
- **Canvas** — Relógio circular com arco animado
- **JSON** — Persistência de configurações e histórico
- **notify-send** — Notificações do sistema
- **canberra-gtk-play / paplay** — Sons de alarme

---

## 📋 Roadmap

- [ ] Atalhos de teclado (Espaço = iniciar/pausar, R = reset)
- [ ] Temas claro/escuro alternáveis
- [ ] Exportar histórico em CSV
- [ ] Gráficos de produtividade semanal
- [ ] Integração com calendário
- [ ] Versão em inglês

---

## 🤝 Contribuindo

1. Fork o projeto
2. Crie sua branch (`git checkout -b feature/minha-feature`)
3. Commit suas mudanças (`git commit -m 'Adiciona minha feature'`)
4. Push pra branch (`git push origin feature/minha-feature`)
5. Abra um Pull Request

---

## 📄 Licença

Este projeto é distribuído sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

---

<p align="center">
  <strong>🍅 Bom foco!</strong><br>
  <sub>Feito com ❤️ por <a href="https://github.com/rorampy">rorampy</a></sub>
</p>
