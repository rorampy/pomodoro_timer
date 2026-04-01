# Documentacao do Projeto — Pomodoro Timer v1.0.0

**Autor:** rorampy
**Versao:** 1.0.0
**Linguagem:** Python 3
**Framework GUI:** Tkinter
**Plataforma:** Linux (testado em Linux Mint 22.x com Cinnamon)

---

## Visao Geral

Pomodoro Timer eh um aplicativo desktop de produtividade para Linux que implementa
tres modos de gerenciamento de tempo em uma unica janela:

1. **Pomodoro** — Tecnica Pomodoro com ciclos automaticos
2. **Timer** — Contagem regressiva livre
3. **Cronometro** — Contagem progressiva sem limite

O aplicativo registra todas as sessoes em um historico persistente e permite
configuracao completa dos parametros de tempo.

---

## Arquitetura

### Janela Unica com Paginas

O aplicativo utiliza uma arquitetura de **pagina unica** (single-page application)
dentro de uma janela Tkinter nativa. Tres paginas sao alternadas dinamicamente
usando `pack_forget()` e `pack()`:

- **PAGE_TIMER** — Interface principal com relogio e controles
- **PAGE_SETTINGS** — Formulario de configuracoes
- **PAGE_HISTORY** — Historico de sessoes

A navegacao entre paginas eh feita pela barra de navegacao no topo da janela.

### Classe StyledButton

Componente reutilizavel que padroniza todos os botoes do aplicativo com:
- Cor de fundo e hover configuravel
- Largura fixa
- Fonte padronizada
- Cursor pointer

### Persistencia em JSON

Dois arquivos JSON em `~/.config/pomodoro-timer/`:

- `config.json` — Configuracoes do usuario
- `history.json` — Historico de sessoes (maximo 500 registros)

---

## Modos de Trabalho

### Modo Pomodoro

Implementacao classica da Tecnica Pomodoro:

- **Foco:** 25 minutos (configuravel)
- **Pausa curta:** 5 minutos (configuravel)
- **Pausa longa:** 15 minutos (configuravel)
- **Ciclos antes da pausa longa:** 4 (configuravel)

Fluxo automatico:
```
Foco → Pausa Curta → Foco → Pausa Curta → Foco → Pausa Curta → Foco → PAUSA LONGA → repete
```

Indicadores visuais:
- Bolinhas de ciclo preenchidas conforme avanca
- Bolinha atual pisca durante o foco
- Cores: vermelho (foco), verde (pausa curta), amarelo (pausa longa)

### Modo Timer

Contagem regressiva configuravel:
- Ajuste de tempo com botoes -5, -1, +1, +5 minutos
- Tempo padrao configuravel (default: 10 minutos)
- Notificacao sonora e visual ao zerar
- Cor: azul

### Modo Cronometro

Contagem progressiva sem limite:
- Conta para cima indefinidamente
- Arco circular gira a cada 60 segundos
- Ideal para medir duracao de tarefas
- Cor: roxo

---

## Interface Grafica

### Barra de Navegacao

Localizada abaixo da barra de titulo do sistema:

| Elemento | Funcao |
|----------|--------|
| TIMER | Abre a pagina do timer |
| CONFIGURACOES | Abre a pagina de configuracoes |
| HISTORICO | Abre a pagina de historico |
| FIXAR | Toggle "sempre por cima" (always-on-top) |

### Relogio Circular

Desenhado com Tkinter Canvas:
- 60 marcadores de minuto (ticks)
- Arco de progresso com cor dinamica por modo/fase
- Bolinha indicadora na ponta do arco
- Texto do timer centralizado
- Label da fase abaixo do timer
- Bolinhas de ciclo (apenas no modo Pomodoro)

### Controles

| Botao | Funcao |
|-------|--------|
| Iniciar / Pausar / Continuar | Controla o estado do timer |
| Reset | Volta ao estado inicial (salva sessao ativa) |
| Pular | Avanca para proxima fase (apenas Pomodoro) |
| -5, -1, +1, +5 | Ajusta minutos (apenas Timer) |

### Rodape

Exibe o codenome do autor (`rorampy`) e a versao (`v1.0.0`).

---

## Pagina de Configuracoes

### Campos

| Campo | Tipo | Padrao | Descricao |
|-------|------|--------|-----------|
| Foco (minutos) | int | 25 | Duracao do periodo de foco |
| Pausa curta (minutos) | int | 5 | Duracao da pausa curta |
| Pausa longa (minutos) | int | 15 | Duracao da pausa longa |
| Ciclos para pausa longa | int | 4 | Quantos ciclos antes da pausa longa |
| Timer padrao (minutos) | int | 10 | Tempo inicial do modo Timer |
| Opacidade (0.5 a 1.0) | float | 0.95 | Transparencia da janela |
| Som de notificacao | bool | true | Ativa/desativa sons |

### Validacao

- Campos inteiros: minimo 1, nao aceita vazio
- Opacidade: entre 0.5 e 1.0
- Feedback visual: mensagem verde (sucesso) ou vermelha (erro)
- Auto-retorno ao timer apos salvar com sucesso

### Persistencia

Salvo em `~/.config/pomodoro-timer/config.json`:

```json
{
  "work_minutes": 25,
  "short_break_minutes": 5,
  "long_break_minutes": 15,
  "cycles_before_long_break": 4,
  "timer_default_minutes": 10,
  "always_on_top": true,
  "opacity": 0.95,
  "sound_enabled": true,
  "last_mode": "pomodoro"
}
```

---

## Pagina de Historico

### Resumo

Exibe estatisticas agregadas:
- Tempo total hoje
- Tempo total na semana
- Tempo total geral
- Numero de sessoes
- Total de ciclos Pomodoro completados

### Lista de Sessoes

Exibe as ultimas 80 sessoes em ordem reversa (mais recente primeiro):
- Icone do modo: `[P]` Pomodoro, `[T]` Timer, `[C]` Cronometro
- Data e hora
- Duracao formatada
- Cor do modo

### Dados

Cada sessao registrada contem:

```json
{
  "date": "2025-01-15T14:30:00.000000",
  "mode": "pomodoro",
  "mode_label": "Pomodoro",
  "duration_seconds": 1500,
  "cycles": 1
}
```

Sessoes menores que 5 segundos sao ignoradas.
Maximo de 500 sessoes armazenadas (FIFO).

---

## Notificacoes

### Visual
- Flash amarelo na janela (4 ciclos de 200ms)

### Sistema
- `notify-send` com urgencia critica e icone de alarme

### Sonora (em ordem de prioridade)
1. `canberra-gtk-play -i complete` (Cinnamon/GNOME)
2. `paplay alarm-clock-elapsed.oga` (PulseAudio)
3. `paplay complete.oga` (fallback)

---

## Estrutura de Arquivos

### Codigo Fonte

```
pomodoro/
├── pomodoro.py          # Codigo fonte principal (846 linhas)
├── install.sh           # Script de instalacao
├── INSTALACAO.md        # Manual de instalacao
├── DOCUMENTACAO.md      # Este documento
└── CHANGELOG.md         # Historico de versoes
```

### Arquivos Instalados

```
~/.local/share/pomodoro-timer/
├── pomodoro.py          # Aplicativo
└── pomodoro.svg         # Icone

~/.local/bin/
└── pomodoro             # Launcher shell script

~/.local/share/applications/
└── pomodoro-timer.desktop  # Desktop entry

~/.config/pomodoro-timer/
├── config.json          # Configuracoes
└── history.json         # Historico de sessoes
```

---

## Dependencias

| Dependencia | Tipo | Instalacao |
|-------------|------|------------|
| Python 3.6+ | Runtime | Pre-instalado no Linux Mint |
| python3-tk | Biblioteca | `sudo apt install python3-tk` |
| notify-send | Utilitario | Pre-instalado no Linux Mint |
| canberra-gtk-play | Som (opcional) | Pre-instalado no Cinnamon |
| paplay | Som (fallback) | Pre-instalado com PulseAudio |

Nenhuma dependencia pip eh necessaria. Todas as bibliotecas usadas fazem
parte da biblioteca padrao do Python:

- `tkinter` — Interface grafica
- `math` — Calculos trigonometricos do arco
- `subprocess` — Notificacoes e som
- `json` — Persistencia
- `datetime` — Timestamps e calculos de data
- `pathlib` — Manipulacao de caminhos

---

## Paleta de Cores

| Elemento | Cor | Hex |
|----------|-----|-----|
| Fundo principal | Azul muito escuro | #0b0e1a |
| Painel | Azul escuro | #101425 |
| Card | Azul medio | #161a30 |
| Foco/Pomodoro | Vermelho | #ff4d6a |
| Pausa curta | Verde | #69f0ae |
| Pausa longa | Amarelo | #ffd740 |
| Timer | Azul claro | #4fc3f7 |
| Cronometro | Roxo | #b388ff |
| Texto principal | Branco azulado | #e8eaf6 |
| Texto secundario | Cinza azulado | #8890b5 |

---

*Pomodoro Timer v1.0.0 — Desenvolvido por rorampy*
