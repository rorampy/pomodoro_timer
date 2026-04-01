# Changelog — Pomodoro Timer

## v1.0.0 (2026-04-01)

**Release inicial.**

### Funcionalidades

#### Tres Modos de Trabalho

- **Modo Pomodoro:** Tecnica Pomodoro completa com ciclos automaticos de
  foco (25min), pausa curta (5min) e pausa longa (15min a cada 4 ciclos).
  Inclui indicadores visuais de ciclo (bolinhas) e transicao automatica
  entre fases.

- **Modo Timer:** Contagem regressiva livre com ajuste de tempo pelos botoes
  -5, -1, +1, +5 minutos. Notificacao sonora e visual ao zerar.
  Tempo padrao configuravel.

- **Modo Cronometro:** Contagem progressiva sem limite de tempo. Arco circular
  gira a cada 60 segundos. Ideal para medir duracao de tarefas.

#### Interface Grafica

- Janela unica 960x720 com barra de navegacao e tres paginas internas
  (Timer, Configuracoes, Historico)
- Relogio circular com arco de progresso animado, 60 marcadores de minuto,
  bolinha indicadora e cores dinamicas por modo/fase
- Classe `StyledButton` para botoes padronizados com hover em todo o app
- Tema dark com paleta de cores consistente
- Rodape com codenome do autor (rorampy) e versao

#### Navegacao

- Barra de navegacao: TIMER | CONFIGURACOES | HISTORICO | FIXAR
- Troca entre paginas sem popups ou janelas secundarias
- Botao FIXAR para toggle de always-on-top
- Barra de titulo nativa do sistema (compativel com Cinnamon, XFCE, GNOME)

#### Configuracoes

- Formulario com 6 campos editaveis: foco, pausa curta, pausa longa,
  ciclos, timer padrao e opacidade
- Checkbox de som de notificacao
- Validacao completa com feedback visual (sucesso/erro)
- Persistencia em JSON (`~/.config/pomodoro-timer/config.json`)
- Auto-retorno ao timer apos salvar

#### Historico de Sessoes

- Registro automatico de todas as sessoes dos 3 modos
- Resumo: tempo hoje, semana, total geral, sessoes e ciclos Pomodoro
- Lista das ultimas 80 sessoes com icone, data, duracao e cor do modo
- Scroll com mousewheel
- Opcao de limpar todo o historico
- Persistencia em JSON (`~/.config/pomodoro-timer/history.json`)
- Limite de 500 registros (FIFO)

#### Notificacoes

- Notificacao do sistema via `notify-send` (urgencia critica)
- Som de alarme via `canberra-gtk-play` ou `paplay` (fallback)
- Flash visual amarelo na janela

#### Controles do Timer

- Iniciar / Pausar / Continuar
- Reset (salva sessao ativa antes de resetar)
- Pular fase (apenas Pomodoro)
- Ajuste de minutos -5/-1/+1/+5 (apenas Timer)

#### Instalacao

- Script `install.sh` automatizado
- Cria launcher em `~/.local/bin/pomodoro`
- Registra no menu de aplicativos via `.desktop` file
- Icone SVG personalizado
- Desinstalacao documentada

### Requisitos

- Python 3.6+
- python3-tk (tkinter)
- Linux com X11
- notify-send (pre-instalado no Linux Mint)

### Limitacoes Conhecidas

- Nao suporta Wayland nativo (funciona via XWayland)
- Transparencia (opacidade) depende do compositor do window manager
- Sons dependem de `canberra-gtk-play` ou `paplay` estar disponivel

---

*Desenvolvido por rorampy*
