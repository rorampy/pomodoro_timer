#!/bin/bash
# ─────────────────────────────────────────────────────
# Instalador — Pomodoro Timer v1.0.0 por rorampy
# ─────────────────────────────────────────────────────

set -e

APP_NAME="pomodoro-timer"
INSTALL_DIR="$HOME/.local/share/$APP_NAME"
BIN_DIR="$HOME/.local/bin"
DESKTOP_DIR="$HOME/.local/share/applications"

echo ""
echo "  Pomodoro Timer v1.0.0 — Instalador"
echo "  por rorampy"
echo "  ─────────────────────────────────────"
echo ""

# 1. Dependencias
echo "  [1/6] Verificando dependencias..."
if ! command -v python3 &> /dev/null; then
    echo "  ERRO: Python3 nao encontrado."
    echo "  Execute: sudo apt install python3"
    exit 1
fi

python3 -c "import tkinter" 2>/dev/null || {
    echo "  tkinter nao encontrado. Instalando..."
    sudo apt install -y python3-tk
}
echo "  OK: Python3 + tkinter"

# 2. Diretorios
echo "  [2/6] Criando diretorios..."
mkdir -p "$INSTALL_DIR"
mkdir -p "$BIN_DIR"
mkdir -p "$DESKTOP_DIR"

# 3. Copia script
echo "  [3/6] Instalando aplicacao..."
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cp "$SCRIPT_DIR/pomodoro.py" "$INSTALL_DIR/pomodoro.py"
chmod +x "$INSTALL_DIR/pomodoro.py"

# 4. Launcher
echo "  [4/6] Criando launcher..."
cat > "$BIN_DIR/pomodoro" << EOF
#!/bin/bash
exec python3 "$INSTALL_DIR/pomodoro.py" "\$@"
EOF
chmod +x "$BIN_DIR/pomodoro"

# 5. Icone SVG
echo "  [5/6] Criando icone..."
cat > "$INSTALL_DIR/pomodoro.svg" << 'SVGEOF'
<?xml version="1.0" encoding="UTF-8"?>
<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="g" cx="40%" cy="35%">
      <stop offset="0%" stop-color="#ff6b81"/>
      <stop offset="100%" stop-color="#e94560"/>
    </radialGradient>
  </defs>
  <circle cx="32" cy="36" r="24" fill="url(#g)"/>
  <circle cx="32" cy="36" r="20" fill="none" stroke="#ff8a9e" stroke-width="0.5" opacity="0.4"/>
  <rect x="30" y="8" width="4" height="10" rx="2" fill="#4a9e4a"/>
  <path d="M34 12 Q40 6 46 10" stroke="#4a9e4a" stroke-width="2.5" fill="none" stroke-linecap="round"/>
  <text x="32" y="42" text-anchor="middle" font-family="monospace" font-weight="bold" font-size="13" fill="white">25</text>
</svg>
SVGEOF

# 6. Desktop entry
echo "  [6/6] Registrando no menu..."
cat > "$DESKTOP_DIR/$APP_NAME.desktop" << EOF
[Desktop Entry]
Name=Pomodoro Timer
Comment=Pomodoro | Timer | Cronometro — Widget de produtividade por rorampy
Exec=python3 $INSTALL_DIR/pomodoro.py
Icon=$INSTALL_DIR/pomodoro.svg
Terminal=false
Type=Application
Categories=Utility;Clock;Productivity;
Keywords=pomodoro;timer;cronometro;foco;produtividade;
StartupNotify=false
StartupWMClass=pomodoro-timer
EOF
chmod +x "$DESKTOP_DIR/$APP_NAME.desktop"

# PATH check
if [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
    echo ""
    echo "  AVISO: ~/.local/bin nao esta no PATH."
    echo "  Execute uma vez:"
    echo '  echo '\''export PATH="$HOME/.local/bin:$PATH"'\'' >> ~/.bashrc && source ~/.bashrc'
fi

echo ""
echo "  ─────────────────────────────────────"
echo "  INSTALADO COM SUCESSO!"
echo ""
echo "  Executar:"
echo "    Terminal:  pomodoro"
echo "    Menu:      Busque 'Pomodoro Timer'"
echo ""
echo "  Desinstalar:"
echo "    rm -rf $INSTALL_DIR"
echo "    rm -f $BIN_DIR/pomodoro"
echo "    rm -f $DESKTOP_DIR/$APP_NAME.desktop"
echo "    rm -rf ~/.config/pomodoro-timer"
echo ""
echo "  Bom foco! — rorampy"
echo ""
