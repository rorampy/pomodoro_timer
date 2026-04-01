#!/usr/bin/env python3
"""
Pomodoro Timer v1.0.0
Desenvolvido por rorampy

Janela unica com paginas internas:
  TIMER (Pomodoro | Timer | Cronometro) | CONFIGURACOES | HISTORICO
"""

import tkinter as tk
import math
import subprocess
import json
from datetime import datetime, timedelta
from pathlib import Path

# ═══════════════════════════════════════════════════════════════════════
# CONFIGURAÇÃO
# ═══════════════════════════════════════════════════════════════════════

APP_VERSION = "1.0.0"
APP_AUTHOR = "rorampy"
CONFIG_DIR = Path.home() / ".config" / "pomodoro-timer"
CONFIG_PATH = CONFIG_DIR / "config.json"
HISTORY_PATH = CONFIG_DIR / "history.json"

DEFAULT_CONFIG = {
    "work_minutes": 25,
    "short_break_minutes": 5,
    "long_break_minutes": 15,
    "cycles_before_long_break": 4,
    "timer_default_minutes": 10,
    "always_on_top": True,
    "opacity": 0.95,
    "sound_enabled": True,
    "last_mode": "pomodoro",
}


def load_json(path, default):
    try:
        if path.exists():
            with open(path, "r") as f:
                return json.load(f)
    except Exception:
        pass
    return default


def save_json(path, data):
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


# ═══════════════════════════════════════════════════════════════════════
# CORES
# ═══════════════════════════════════════════════════════════════════════

C = {
    "bg":            "#0b0e1a",
    "bg_panel":      "#101425",
    "bg_card":       "#161a30",
    "bg_elevated":   "#1c2040",
    "bg_input":      "#1c2045",
    "bg_tab":        "#0e1220",
    "tab_active":    "#1a1f3a",

    "red":           "#ff4d6a",
    "red_soft":      "#ff6b85",
    "blue":          "#4fc3f7",
    "green":         "#69f0ae",
    "green_dim":     "#1b5e20",
    "amber":         "#ffd740",
    "amber_dim":     "#5c4a00",
    "purple":        "#b388ff",
    "orange":        "#ff9100",

    "text":          "#e8eaf6",
    "text_dim":      "#8890b5",
    "text_faint":    "#4a5280",

    "arc_bg":        "#1a1d35",
    "arc_work":      "#ff4d6a",
    "arc_break":     "#69f0ae",
    "arc_long":      "#ffd740",
    "arc_timer":     "#4fc3f7",
    "arc_stopwatch": "#b388ff",

    "btn_start":     "#ff4d6a",
    "btn_pause":     "#5c4a00",
    "btn_resume":    "#1b5e20",
    "btn_neutral":   "#1e2245",
    "btn_hover":     "#2d3360",
    "btn_save":      "#2e7d32",
    "btn_save_h":    "#43a047",
    "btn_back":      "#37474f",
    "btn_back_h":    "#546e7a",
    "btn_danger":    "#b71c1c",
    "btn_danger_h":  "#e53935",
}

# ═══════════════════════════════════════════════════════════════════════
# DIMENSÕES
# ═══════════════════════════════════════════════════════════════════════

WIN_W, WIN_H = 960, 720
CANVAS_W, CANVAS_H = 900, 310
ARC_CX, ARC_CY, ARC_R = CANVAS_W // 2, 160, 125
TIMER_FONT_SIZE = 26


# ═══════════════════════════════════════════════════════════════════════
# BOTÃO PADRONIZADO
# ═══════════════════════════════════════════════════════════════════════

class StyledButton(tk.Frame):
    """Botao padronizado com hover, tamanho fixo e cantos visiveis."""

    def __init__(self, parent, text, bg, fg="#ffffff", hover_bg=None,
                 command=None, width=18, font_size=10, **kw):
        super().__init__(parent, bg=C["bg"])
        self.cmd = command
        self.bg = bg
        self.hover_bg = hover_bg or C["btn_hover"]

        self.label = tk.Label(
            self, text=text, bg=bg, fg=fg,
            font=("Helvetica", font_size, "bold"),
            width=width, pady=8, cursor="hand2",
        )
        self.label.pack(padx=1, pady=1)
        self.label.bind("<Button-1>", lambda e: self._click())
        self.label.bind("<Enter>", lambda e: self.label.config(bg=self.hover_bg))
        self.label.bind("<Leave>", lambda e: self.label.config(bg=self.bg))

    def _click(self):
        if self.cmd:
            self.cmd()


# ═══════════════════════════════════════════════════════════════════════
# APP
# ═══════════════════════════════════════════════════════════════════════

class PomodoroTimer:

    MODE_POMODORO = "pomodoro"
    MODE_TIMER = "timer"
    MODE_STOPWATCH = "stopwatch"

    PHASE_WORK = "work"
    PHASE_SHORT_BREAK = "short_break"
    PHASE_LONG_BREAK = "long_break"

    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"

    PAGE_TIMER = "timer"
    PAGE_SETTINGS = "settings"
    PAGE_HISTORY = "history"

    def __init__(self):
        self.cfg = {**DEFAULT_CONFIG, **load_json(CONFIG_PATH, {})}
        self.history = load_json(HISTORY_PATH, [])

        self.mode = self.cfg.get("last_mode", self.MODE_POMODORO)
        self.state = self.IDLE
        self.phase = self.PHASE_WORK
        self.cycle_count = 0
        self.current_page = self.PAGE_TIMER

        self.time_left = self.cfg["work_minutes"] * 60
        self.time_total = self.time_left
        self.stopwatch_elapsed = 0
        self.session_start = None
        self.after_id = None

        self._build_ui()
        self._switch_mode(self.mode)
        self._show_page(self.PAGE_TIMER)

    # ═══════════════════════════════════════════════════════════════════
    # UI
    # ═══════════════════════════════════════════════════════════════════

    def _build_ui(self):
        self.root = tk.Tk(className='pomodoro-timer')
        self.root.title("Pomodoro Timer — rorampy")
        self.root.configure(bg=C["bg"])
        self.root.resizable(False, False)
        self.root.geometry(f"{WIN_W}x{WIN_H}")
        self.root.attributes("-topmost", self.cfg["always_on_top"])
        try:
            self.root.attributes("-alpha", self.cfg["opacity"])
        except Exception:
            pass

        # Define icone da janela (aparece na taskbar)
        self._set_icon()

        # Barra de navegacao
        self._build_navbar()

        # Container de paginas
        self.page_container = tk.Frame(self.root, bg=C["bg"])
        self.page_container.pack(fill=tk.BOTH, expand=True)

        self.pages = {}
        self._build_page_timer()
        self._build_page_settings()
        self._build_page_history()

        self._build_footer()

    # ─── Navbar ──────────────────────────────────────────────────────

    def _build_navbar(self):
        nav = tk.Frame(self.root, bg=C["bg_panel"], height=42)
        nav.pack(fill=tk.X)
        nav.pack_propagate(False)

        self.nav_btns = {}
        for page_key, label in [
            (self.PAGE_TIMER, "  TIMER  "),
            (self.PAGE_SETTINGS, "  CONFIGURACOES  "),
            (self.PAGE_HISTORY, "  HISTORICO  "),
        ]:
            btn = tk.Label(nav, text=label, bg=C["bg_panel"], fg=C["text_dim"],
                           font=("Helvetica", 10, "bold"), padx=16, pady=10, cursor="hand2")
            btn.pack(side=tk.LEFT)
            btn.bind("<Button-1>", lambda e, p=page_key: self._show_page(p))
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=C["bg_elevated"]))
            btn.bind("<Leave>", lambda e, b=btn, p=page_key: self._nav_style(b, p))
            self.nav_btns[page_key] = btn

        # PIN toggle (direita)
        self.btn_pin = tk.Label(nav, text="  FIXAR  ", bg=C["bg_panel"],
                                fg=C["amber"] if self.cfg["always_on_top"] else C["text_faint"],
                                font=("Helvetica", 9, "bold"), padx=10, pady=10, cursor="hand2")
        self.btn_pin.pack(side=tk.RIGHT, padx=8)
        self.btn_pin.bind("<Button-1>", self._toggle_pin)

    def _nav_style(self, btn, page_key):
        if self.current_page == page_key:
            btn.config(bg=C["tab_active"])
        else:
            btn.config(bg=C["bg_panel"])

    # ─── Rodapé ──────────────────────────────────────────────────────

    def _build_footer(self):
        tk.Frame(self.root, bg=C["bg_elevated"], height=1).pack(side=tk.BOTTOM, fill=tk.X)
        footer = tk.Frame(self.root, bg=C["bg"], height=28)
        footer.pack(side=tk.BOTTOM, fill=tk.X)
        footer.pack_propagate(False)
        tk.Label(footer, text=f"  {APP_AUTHOR}", bg=C["bg"], fg=C["text_faint"],
                 font=("Courier New", 9, "bold")).pack(side=tk.LEFT, padx=16)
        tk.Label(footer, text=f"v{APP_VERSION}", bg=C["bg"], fg=C["text_faint"],
                 font=("Courier New", 9)).pack(side=tk.RIGHT, padx=16)

    # ═══════════════════════════════════════════════════════════════════
    # PAGINA: TIMER
    # ═══════════════════════════════════════════════════════════════════

    def _build_page_timer(self):
        page = tk.Frame(self.page_container, bg=C["bg"])
        self.pages[self.PAGE_TIMER] = page

        # Sub-tabs de modo
        tab_frame = tk.Frame(page, bg=C["bg"])
        tab_frame.pack(fill=tk.X, padx=30, pady=(10, 0))
        self.mode_tabs = {}
        for mk, label in [
            (self.MODE_POMODORO, "  POMODORO  "),
            (self.MODE_TIMER, "  TIMER  "),
            (self.MODE_STOPWATCH, "  CRONOMETRO  "),
        ]:
            tab = tk.Label(tab_frame, text=label, bg=C["bg_tab"], fg=C["text_dim"],
                           font=("Helvetica", 10, "bold"), padx=14, pady=7, cursor="hand2")
            tab.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
            tab.bind("<Button-1>", lambda e, m=mk: self._switch_mode(m))
            self.mode_tabs[mk] = tab

        # Canvas
        self.canvas = tk.Canvas(page, width=CANVAS_W, height=CANVAS_H,
                                bg=C["bg"], highlightthickness=0)
        self.canvas.pack(pady=(6, 0))
        cx, cy, r = ARC_CX, ARC_CY, ARC_R

        for i in range(3):
            off = 22 + i * 7
            self.canvas.create_oval(cx-r-off, cy-r-off, cx+r+off, cy+r+off,
                                     fill="", outline=C["bg_card"] if i < 2 else C["bg"], width=1)
        self.canvas.create_oval(cx-r-16, cy-r-16, cx+r+16, cy+r+16,
                                 fill=C["bg_card"], outline="")
        for i in range(60):
            a = math.radians(90 - i * 6)
            if i % 15 == 0:     r1, r2, co, w = r+5, r+14, C["text_dim"], 2
            elif i % 5 == 0:    r1, r2, co, w = r+5, r+12, C["text_faint"], 2
            else:               r1, r2, co, w = r+6, r+10, C["bg_elevated"], 1
            self.canvas.create_line(cx+r1*math.cos(a), cy-r1*math.sin(a),
                                     cx+r2*math.cos(a), cy-r2*math.sin(a), fill=co, width=w)

        self.arc_bg = self.canvas.create_arc(cx-r, cy-r, cx+r, cy+r,
            start=90, extent=-360, style=tk.ARC, outline=C["arc_bg"], width=11)
        self.arc_progress = self.canvas.create_arc(cx-r, cy-r, cx+r, cy+r,
            start=90, extent=0, style=tk.ARC, outline=C["arc_work"], width=11)
        self.arc_dot = self.canvas.create_oval(cx-7, cy-r-7, cx+7, cy-r+7,
            fill=C["arc_work"], outline=C["bg"], width=2)
        self.timer_text = self.canvas.create_text(cx, cy-6, text="25:00",
            fill=C["text"], font=("Courier New", TIMER_FONT_SIZE, "bold"))
        self.phase_text = self.canvas.create_text(cx, cy+34, text="FOCO",
            fill=C["red"], font=("Helvetica", 11, "bold"))

        self.cycle_dots = []
        self._create_cycle_dots()

        # Ajuste timer
        self.timer_adjust = tk.Frame(page, bg=C["bg"])
        for txt, d in [(" -5 ", -5), (" -1 ", -1)]:
            StyledButton(self.timer_adjust, txt, C["btn_neutral"], hover_bg=C["btn_hover"],
                         command=lambda d=d: self._adjust_timer(d), width=4, font_size=9
                         ).pack(side=tk.LEFT, padx=2)
        self.lbl_timer_mins = tk.Label(self.timer_adjust,
            text=f"{self.cfg['timer_default_minutes']} min",
            bg=C["bg"], fg=C["blue"], font=("Courier New", 12, "bold"), width=8)
        self.lbl_timer_mins.pack(side=tk.LEFT, padx=6)
        for txt, d in [(" +1 ", 1), (" +5 ", 5)]:
            StyledButton(self.timer_adjust, txt, C["btn_neutral"], hover_bg=C["btn_hover"],
                         command=lambda d=d: self._adjust_timer(d), width=4, font_size=9
                         ).pack(side=tk.LEFT, padx=2)

        # Botoes principais
        self.btn_frame = tk.Frame(page, bg=C["bg"])
        self.btn_frame.pack(pady=(8, 0))
        self.btn_start = StyledButton(self.btn_frame, "Iniciar", C["btn_start"],
                                       hover_bg=C["red_soft"], command=self._toggle_start,
                                       width=14, font_size=11)
        self.btn_start.pack(side=tk.LEFT, padx=5)
        self.btn_reset = StyledButton(self.btn_frame, "Reset", C["btn_neutral"],
                                       hover_bg=C["btn_hover"], command=self._reset,
                                       width=14, font_size=11)
        self.btn_reset.pack(side=tk.LEFT, padx=5)
        self.btn_skip = StyledButton(self.btn_frame, "Pular", C["btn_neutral"],
                                      hover_bg=C["btn_hover"], command=self._skip,
                                      width=14, font_size=11)
        self.btn_skip.pack(side=tk.LEFT, padx=5)

        # Status
        info = tk.Frame(page, bg=C["bg"])
        info.pack(fill=tk.X, padx=30, pady=(10, 0))
        self.lbl_status = tk.Label(info, text="", bg=C["bg"],
                                    fg=C["text_dim"], font=("Helvetica", 10))
        self.lbl_status.pack()
        self.lbl_session = tk.Label(info, text="", bg=C["bg"],
                                     fg=C["text_faint"], font=("Courier New", 9))
        self.lbl_session.pack(pady=(2, 0))

    def _create_cycle_dots(self):
        cx, cy, r = ARC_CX, ARC_CY, ARC_R
        dy = cy + 62
        total = self.cfg["cycles_before_long_break"]
        sp, sx = 24, cx - (total - 1) * 12
        for i in range(total):
            dx = sx + i * sp
            self.cycle_dots.append(self.canvas.create_oval(
                dx-6, dy-6, dx+6, dy+6, fill=C["bg_elevated"], outline=C["text_faint"], width=1))

    # ═══════════════════════════════════════════════════════════════════
    # PAGINA: CONFIGURAÇÕES
    # ═══════════════════════════════════════════════════════════════════

    def _build_page_settings(self):
        page = tk.Frame(self.page_container, bg=C["bg"])
        self.pages[self.PAGE_SETTINGS] = page

        tk.Label(page, text="CONFIGURACOES", bg=C["bg"], fg=C["text"],
                 font=("Helvetica", 14, "bold")).pack(pady=(24, 2))
        tk.Label(page, text="Salvo em: ~/.config/pomodoro-timer/config.json",
                 bg=C["bg"], fg=C["text_faint"], font=("Courier New", 8)).pack(pady=(0, 16))

        self.cfg_entries = {}
        for label_text, key in [
            ("Foco (minutos):", "work_minutes"),
            ("Pausa curta (minutos):", "short_break_minutes"),
            ("Pausa longa (minutos):", "long_break_minutes"),
            ("Ciclos para pausa longa:", "cycles_before_long_break"),
            ("Timer padrao (minutos):", "timer_default_minutes"),
            ("Opacidade (0.5 a 1.0):", "opacity"),
        ]:
            row = tk.Frame(page, bg=C["bg"])
            row.pack(fill=tk.X, padx=230, pady=4)
            tk.Label(row, text=label_text, bg=C["bg"], fg=C["text_dim"],
                     font=("Helvetica", 10), anchor="w").pack(side=tk.LEFT)
            e = tk.Entry(row, width=8, bg=C["bg_input"], fg="#ffffff",
                         font=("Courier New", 12), insertbackground="#ffffff",
                         relief=tk.SUNKEN, justify=tk.CENTER, bd=2,
                         highlightthickness=1, highlightbackground=C["text_faint"],
                         highlightcolor=C["blue"])
            e.pack(side=tk.RIGHT, ipady=3)
            self.cfg_entries[key] = e

        self.snd_var = tk.BooleanVar(value=self.cfg["sound_enabled"])
        tk.Checkbutton(page, text="  Som de notificacao ativado", variable=self.snd_var,
                       bg=C["bg"], fg=C["text_dim"], font=("Helvetica", 10),
                       selectcolor=C["bg_input"], activebackground=C["bg"],
                       activeforeground=C["text"]).pack(pady=(16, 6))

        self.lbl_cfg_msg = tk.Label(page, text="", bg=C["bg"],
                                     font=("Helvetica", 10, "bold"))
        self.lbl_cfg_msg.pack(pady=(4, 0))

        btn_row = tk.Frame(page, bg=C["bg"])
        btn_row.pack(pady=(14, 0))
        StyledButton(btn_row, "SALVAR", C["btn_save"], hover_bg=C["btn_save_h"],
                     command=self._save_settings, width=18, font_size=11).pack(side=tk.LEFT, padx=6)
        StyledButton(btn_row, "VOLTAR", C["btn_back"], hover_bg=C["btn_back_h"],
                     command=lambda: self._show_page(self.PAGE_TIMER),
                     width=18, font_size=11).pack(side=tk.LEFT, padx=6)

    def _populate_settings(self):
        for key, entry in self.cfg_entries.items():
            entry.delete(0, tk.END)
            entry.insert(0, str(self.cfg[key]))
        self.snd_var.set(self.cfg["sound_enabled"])
        self.lbl_cfg_msg.config(text="")

    def _save_settings(self):
        try:
            for k in ["work_minutes", "short_break_minutes", "long_break_minutes",
                       "cycles_before_long_break", "timer_default_minutes"]:
                v = self.cfg_entries[k].get().strip()
                if not v:
                    self.lbl_cfg_msg.config(text="Preencha todos os campos!", fg=C["red"]); return
                p = int(v)
                if p < 1:
                    self.lbl_cfg_msg.config(text="Valor minimo eh 1!", fg=C["red"]); return
                self.cfg[k] = p

            ov = self.cfg_entries["opacity"].get().strip()
            if not ov:
                self.lbl_cfg_msg.config(text="Preencha a opacidade!", fg=C["red"]); return
            op = float(ov)
            if not (0.5 <= op <= 1.0):
                self.lbl_cfg_msg.config(text="Opacidade: 0.5 a 1.0!", fg=C["red"]); return
            self.cfg["opacity"] = op
            self.cfg["sound_enabled"] = self.snd_var.get()

            save_json(CONFIG_PATH, self.cfg)
            try: self.root.attributes("-alpha", self.cfg["opacity"])
            except: pass
            self._rebuild_cycle_dots()
            if self.state == self.IDLE:
                self._apply_mode_time()
            self.lbl_cfg_msg.config(text="Salvo com sucesso!", fg=C["green"])
            self.root.after(800, lambda: self._show_page(self.PAGE_TIMER))
        except ValueError:
            self.lbl_cfg_msg.config(text="Valores invalidos!", fg=C["red"])

    # ═══════════════════════════════════════════════════════════════════
    # PAGINA: HISTÓRICO
    # ═══════════════════════════════════════════════════════════════════

    def _build_page_history(self):
        page = tk.Frame(self.page_container, bg=C["bg"])
        self.pages[self.PAGE_HISTORY] = page

        tk.Label(page, text="HISTORICO DE SESSOES", bg=C["bg"], fg=C["text"],
                 font=("Helvetica", 14, "bold")).pack(pady=(20, 10))

        self.hist_summary = tk.Frame(page, bg=C["bg_card"], padx=20, pady=12)
        self.hist_summary.pack(fill=tk.X, padx=100, pady=(0, 8))

        list_frame = tk.Frame(page, bg=C["bg"])
        list_frame.pack(fill=tk.BOTH, expand=True, padx=100, pady=(4, 0))
        self.hist_canvas = tk.Canvas(list_frame, bg=C["bg"], highlightthickness=0)
        sb = tk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.hist_canvas.yview)
        self.hist_inner = tk.Frame(self.hist_canvas, bg=C["bg"])
        self.hist_inner.bind("<Configure>",
            lambda e: self.hist_canvas.configure(scrollregion=self.hist_canvas.bbox("all")))
        self.hist_canvas.create_window((0, 0), window=self.hist_inner, anchor="nw", width=740)
        self.hist_canvas.configure(yscrollcommand=sb.set)
        self.hist_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.hist_canvas.bind("<Button-4>", lambda e: self.hist_canvas.yview_scroll(-3, "units"))
        self.hist_canvas.bind("<Button-5>", lambda e: self.hist_canvas.yview_scroll(3, "units"))

        btn_row = tk.Frame(page, bg=C["bg"])
        btn_row.pack(pady=(10, 10))
        StyledButton(btn_row, "VOLTAR", C["btn_back"], hover_bg=C["btn_back_h"],
                     command=lambda: self._show_page(self.PAGE_TIMER),
                     width=18, font_size=11).pack(side=tk.LEFT, padx=6)
        StyledButton(btn_row, "LIMPAR TUDO", C["btn_danger"], fg="#ffcdd2",
                     hover_bg=C["btn_danger_h"], command=self._clear_history,
                     width=18, font_size=11).pack(side=tk.LEFT, padx=6)

    def _populate_history(self):
        for w in self.hist_summary.winfo_children(): w.destroy()
        today = datetime.now().date()
        td = sum(s["duration_seconds"] for s in self.history
                 if datetime.fromisoformat(s["date"]).date() == today)
        ws = today - timedelta(days=today.weekday())
        wk = sum(s["duration_seconds"] for s in self.history
                 if datetime.fromisoformat(s["date"]).date() >= ws)
        tt = sum(s["duration_seconds"] for s in self.history)
        pc = sum(s.get("cycles", 0) for s in self.history)
        for lbl, val, col in [
            ("Hoje", self._fmt(td), C["red"]), ("Esta semana", self._fmt(wk), C["blue"]),
            ("Total geral", self._fmt(tt), C["amber"]), ("Sessoes", str(len(self.history)), C["green"]),
            ("Ciclos Pomodoro", str(pc), C["red"]),
        ]:
            r = tk.Frame(self.hist_summary, bg=C["bg_card"])
            r.pack(fill=tk.X, pady=2)
            tk.Label(r, text=lbl, bg=C["bg_card"], fg=C["text_dim"],
                     font=("Helvetica", 10), anchor="w").pack(side=tk.LEFT)
            tk.Label(r, text=val, bg=C["bg_card"], fg=col,
                     font=("Courier New", 10, "bold"), anchor="e").pack(side=tk.RIGHT)

        for w in self.hist_inner.winfo_children(): w.destroy()
        icons = {self.MODE_POMODORO: "[P]", self.MODE_TIMER: "[T]", self.MODE_STOPWATCH: "[C]"}
        colors = {self.MODE_POMODORO: C["red"], self.MODE_TIMER: C["blue"],
                  self.MODE_STOPWATCH: C["purple"]}
        if not self.history:
            tk.Label(self.hist_inner, text="Nenhuma sessao registrada.",
                     bg=C["bg"], fg=C["text_faint"], font=("Helvetica", 10)).pack(pady=20)
        else:
            for entry in reversed(self.history[-80:]):
                row = tk.Frame(self.hist_inner, bg=C["bg_card"], padx=12, pady=4)
                row.pack(fill=tk.X, pady=1)
                ic = icons.get(entry["mode"], "?")
                dt = datetime.fromisoformat(entry["date"]).strftime("%d/%m/%Y  %H:%M")
                dr = self._fmt(entry["duration_seconds"])
                cl = colors.get(entry["mode"], C["text"])
                tk.Label(row, text=f"{ic}  {dt}", bg=C["bg_card"], fg=C["text_dim"],
                         font=("Courier New", 10), anchor="w").pack(side=tk.LEFT)
                tk.Label(row, text=dr, bg=C["bg_card"], fg=cl,
                         font=("Courier New", 10, "bold"), anchor="e").pack(side=tk.RIGHT)

    def _clear_history(self):
        self.history = []
        save_json(HISTORY_PATH, self.history)
        self._populate_history()

    # ═══════════════════════════════════════════════════════════════════
    # NAVEGAÇÃO
    # ═══════════════════════════════════════════════════════════════════

    def _show_page(self, page_key):
        self.current_page = page_key
        for p in self.pages.values(): p.pack_forget()
        self.pages[page_key].pack(fill=tk.BOTH, expand=True)
        for k, btn in self.nav_btns.items():
            btn.config(fg=C["amber"] if k == page_key else C["text_dim"],
                       bg=C["tab_active"] if k == page_key else C["bg_panel"])
        if page_key == self.PAGE_SETTINGS:
            self._populate_settings()
        elif page_key == self.PAGE_HISTORY:
            self._populate_history()

    # ═══════════════════════════════════════════════════════════════════
    # MODOS
    # ═══════════════════════════════════════════════════════════════════

    def _switch_mode(self, mode):
        if self.state != self.IDLE: self._save_session()
        if self.after_id:
            self.root.after_cancel(self.after_id); self.after_id = None
        self.mode = mode; self.state = self.IDLE
        self.cfg["last_mode"] = mode; save_json(CONFIG_PATH, self.cfg)

        accent = {self.MODE_POMODORO: C["red"], self.MODE_TIMER: C["blue"],
                  self.MODE_STOPWATCH: C["purple"]}
        for k, tab in self.mode_tabs.items():
            tab.config(bg=C["tab_active"] if k == mode else C["bg_tab"],
                       fg=accent[k] if k == mode else C["text_dim"])

        self.timer_adjust.pack_forget(); self.btn_skip.pack_forget()
        if mode == self.MODE_POMODORO:
            self.phase = self.PHASE_WORK; self.cycle_count = 0
            self.time_left = self.cfg["work_minutes"] * 60
            self.time_total = self.time_left
            self.btn_skip.pack(side=tk.LEFT, padx=5); self._show_dots(True)
        elif mode == self.MODE_TIMER:
            self.time_left = self.cfg["timer_default_minutes"] * 60
            self.time_total = self.time_left
            self.timer_adjust.pack(pady=(6, 0), before=self.btn_frame); self._show_dots(False)
        else:
            self.stopwatch_elapsed = 0; self.time_left = 0; self.time_total = 0
            self._show_dots(False)

        self.session_start = None
        self._set_start_btn("Iniciar", C["btn_start"])
        self.lbl_session.config(text=""); self._update_display()
        if self.current_page != self.PAGE_TIMER: self._show_page(self.PAGE_TIMER)

    def _apply_mode_time(self):
        if self.mode == self.MODE_POMODORO:
            self.time_left = self.cfg["work_minutes"] * 60; self.time_total = self.time_left
        elif self.mode == self.MODE_TIMER:
            self.time_left = self.cfg["timer_default_minutes"] * 60
            self.time_total = self.time_left
            self.lbl_timer_mins.config(text=f"{self.cfg['timer_default_minutes']} min")
        self._update_display()

    def _show_dots(self, show):
        st = tk.NORMAL if show else tk.HIDDEN
        for d in self.cycle_dots: self.canvas.itemconfigure(d, state=st)

    # ═══════════════════════════════════════════════════════════════════
    # CONTROLES
    # ═══════════════════════════════════════════════════════════════════

    def _set_start_btn(self, text, bg):
        self.btn_start.label.config(text=text, bg=bg)
        self.btn_start.bg = bg

    def _toggle_start(self):
        if self.state == self.RUNNING: self._pause()
        else: self._start()

    def _start(self):
        self.state = self.RUNNING
        self._set_start_btn("Pausar", C["btn_pause"])
        if not self.session_start: self.session_start = datetime.now()
        self._update_status(); self._tick()

    def _pause(self):
        self.state = self.PAUSED
        self._set_start_btn("Continuar", C["btn_resume"])
        self.lbl_status.config(text="Pausado", fg=C["amber"])
        if self.after_id: self.root.after_cancel(self.after_id); self.after_id = None

    def _reset(self):
        if self.state != self.IDLE: self._save_session()
        if self.after_id: self.root.after_cancel(self.after_id); self.after_id = None
        self.state = self.IDLE; self.session_start = None
        if self.mode == self.MODE_POMODORO:
            self.phase = self.PHASE_WORK; self.cycle_count = 0
            self.time_left = self.cfg["work_minutes"] * 60; self.time_total = self.time_left
        elif self.mode == self.MODE_TIMER:
            self.time_left = self.cfg["timer_default_minutes"] * 60; self.time_total = self.time_left
        else: self.stopwatch_elapsed = 0
        self._set_start_btn("Iniciar", C["btn_start"])
        self.lbl_status.config(text="Pronto", fg=C["text_dim"])
        self.lbl_session.config(text=""); self._update_display()

    def _skip(self):
        if self.mode != self.MODE_POMODORO: return
        if self.phase == self.PHASE_WORK: self.cycle_count += 1
        self._next_phase()

    def _adjust_timer(self, d):
        if self.state != self.IDLE: return
        v = max(1, self.cfg["timer_default_minutes"] + d)
        self.cfg["timer_default_minutes"] = v; save_json(CONFIG_PATH, self.cfg)
        self.time_left = v * 60; self.time_total = self.time_left
        self.lbl_timer_mins.config(text=f"{v} min"); self._update_display()

    # ═══════════════════════════════════════════════════════════════════
    # LOOP
    # ═══════════════════════════════════════════════════════════════════

    def _tick(self):
        if self.state != self.RUNNING: return
        if self.mode == self.MODE_STOPWATCH:
            self.stopwatch_elapsed += 1; self._update_display()
            self._update_session(); self.after_id = self.root.after(1000, self._tick); return
        if self.time_left <= 0: self._on_done(); return
        self.time_left -= 1; self._update_display()
        self._update_session(); self.after_id = self.root.after(1000, self._tick)

    def _on_done(self):
        self._notify()
        if self.mode == self.MODE_POMODORO:
            if self.phase == self.PHASE_WORK: self.cycle_count += 1
            self._next_phase()
        elif self.mode == self.MODE_TIMER:
            self._save_session(); self.state = self.IDLE
            self._set_start_btn("Iniciar", C["btn_start"])
            self.lbl_status.config(text="Timer finalizado!", fg=C["green"])
            self.time_left = self.cfg["timer_default_minutes"] * 60
            self.time_total = self.time_left; self.session_start = None; self._update_display()

    def _next_phase(self):
        was = self.state == self.RUNNING
        if self.after_id: self.root.after_cancel(self.after_id); self.after_id = None
        if self.phase == self.PHASE_WORK:
            t = self.cfg["cycles_before_long_break"]
            if self.cycle_count > 0 and self.cycle_count % t == 0:
                self.phase = self.PHASE_LONG_BREAK
                self.time_left = self.cfg["long_break_minutes"] * 60
            else:
                self.phase = self.PHASE_SHORT_BREAK
                self.time_left = self.cfg["short_break_minutes"] * 60
        else:
            self.phase = self.PHASE_WORK
            self.time_left = self.cfg["work_minutes"] * 60
        self.time_total = self.time_left; self._update_display()
        if was: self.state = self.RUNNING; self._tick()

    # ═══════════════════════════════════════════════════════════════════
    # DISPLAY
    # ═══════════════════════════════════════════════════════════════════

    def _update_display(self):
        cx, cy, r = ARC_CX, ARC_CY, ARC_R
        if self.mode == self.MODE_STOPWATCH:
            t = self.stopwatch_elapsed; h, m, s = t//3600, (t%3600)//60, t%60
            ts = f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"
        else:
            m, s = self.time_left//60, self.time_left%60; ts = f"{m:02d}:{s:02d}"
        self.canvas.itemconfigure(self.timer_text, text=ts)

        if self.mode == self.MODE_POMODORO:
            if self.phase == self.PHASE_WORK: ac, lb, lc = C["arc_work"], "FOCO", C["red"]
            elif self.phase == self.PHASE_SHORT_BREAK: ac, lb, lc = C["arc_break"], "PAUSA CURTA", C["green"]
            else: ac, lb, lc = C["arc_long"], "PAUSA LONGA", C["amber"]
        elif self.mode == self.MODE_TIMER: ac, lb, lc = C["arc_timer"], "TIMER", C["blue"]
        else: ac, lb, lc = C["arc_stopwatch"], "CRONOMETRO", C["purple"]

        self.canvas.itemconfigure(self.phase_text, text=lb, fill=lc)
        self.canvas.itemconfigure(self.arc_progress, outline=ac)
        self.canvas.itemconfigure(self.arc_dot, fill=ac)

        prog = ((self.stopwatch_elapsed % 60) / 60.0 if self.mode == self.MODE_STOPWATCH
                else (1.0 - self.time_left / self.time_total) if self.time_total > 0 else 0)
        ext = -360 * prog
        self.canvas.itemconfigure(self.arc_progress, start=90, extent=ext)
        a = math.radians(90 + ext)
        self.canvas.coords(self.arc_dot, cx+r*math.cos(a)-7, cy-r*math.sin(a)-7,
                           cx+r*math.cos(a)+7, cy-r*math.sin(a)+7)

        if self.mode == self.MODE_POMODORO:
            t = self.cfg["cycles_before_long_break"]; cur = self.cycle_count % t
            for i, dot in enumerate(self.cycle_dots):
                if i < cur: self.canvas.itemconfigure(dot, fill=C["red"], outline=C["red"])
                elif i == cur and self.phase == self.PHASE_WORK:
                    self.canvas.itemconfigure(dot,
                        fill=C["orange"] if self.state == self.RUNNING else C["bg_elevated"],
                        outline=C["red"])
                else: self.canvas.itemconfigure(dot, fill=C["bg_elevated"], outline=C["text_faint"])
        self._update_status()

    def _update_status(self):
        if self.state == self.IDLE:
            self.lbl_status.config(text={self.MODE_POMODORO: "Pronto para focar",
                self.MODE_TIMER: "Configure e inicie",
                self.MODE_STOPWATCH: "Pronto para cronometrar"}.get(self.mode, ""), fg=C["text_dim"])
            return
        if self.state == self.PAUSED: return
        if self.mode == self.MODE_POMODORO:
            t = self.cfg["cycles_before_long_break"]; cur = self.cycle_count % t
            n = cur + (1 if self.phase == self.PHASE_WORK else 0)
            if self.phase == self.PHASE_WORK:
                self.lbl_status.config(text=f"Foque!  —  Ciclo {n}/{t}", fg=C["red"])
            elif self.phase == self.PHASE_SHORT_BREAK:
                self.lbl_status.config(text=f"Descanse  —  Ciclo {n}/{t}", fg=C["green"])
            else: self.lbl_status.config(text="Pausa longa merecida!", fg=C["amber"])
        elif self.mode == self.MODE_TIMER:
            self.lbl_status.config(text="Contagem regressiva...", fg=C["blue"])
        else: self.lbl_status.config(text="Cronometro rodando...", fg=C["purple"])

    def _update_session(self):
        if not self.session_start: return
        s = self.stopwatch_elapsed if self.mode == self.MODE_STOPWATCH else self.time_total - self.time_left
        self.lbl_session.config(text=f"Sessao: {self._fmt(s)}")

    # ═══════════════════════════════════════════════════════════════════
    # NOTIFICAÇÕES
    # ═══════════════════════════════════════════════════════════════════

    def _notify(self):
        if self.mode == self.MODE_POMODORO:
            if self.phase == self.PHASE_WORK:
                ti, bd = "Pomodoro Completo!", f"Ciclo {self.cycle_count+1} finalizado."
            else: ti, bd = "Pausa Acabou!", "Hora de voltar ao foco!"
        else: ti, bd = "Timer Finalizado!", "Seu timer chegou a zero."
        try:
            subprocess.Popen(["notify-send", "-u", "critical", "-i", "alarm-clock", ti, bd],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except FileNotFoundError: pass
        if self.cfg["sound_enabled"]:
            for cmd in [["canberra-gtk-play", "-i", "complete", "-d", "Pomodoro"],
                        ["paplay", "/usr/share/sounds/freedesktop/stereo/alarm-clock-elapsed.oga"],
                        ["paplay", "/usr/share/sounds/freedesktop/stereo/complete.oga"]]:
                try: subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); break
                except FileNotFoundError: continue
        self._flash(8)

    def _flash(self, n):
        if n <= 0: return
        self.root.configure(bg=C["amber"] if n % 2 == 0 else C["bg"])
        self.root.after(200, lambda: self._flash(n - 1))

    # ═══════════════════════════════════════════════════════════════════
    # SESSÕES
    # ═══════════════════════════════════════════════════════════════════

    def _save_session(self):
        if not self.session_start: return
        dur = self.stopwatch_elapsed if self.mode == self.MODE_STOPWATCH else self.time_total - self.time_left
        if dur < 5: return
        self.history.append({
            "date": self.session_start.isoformat(), "mode": self.mode,
            "mode_label": {self.MODE_POMODORO: "Pomodoro", self.MODE_TIMER: "Timer",
                           self.MODE_STOPWATCH: "Cronometro"}.get(self.mode, self.mode),
            "duration_seconds": dur,
            "cycles": self.cycle_count if self.mode == self.MODE_POMODORO else 0,
        })
        if len(self.history) > 500: self.history = self.history[-500:]
        save_json(HISTORY_PATH, self.history)

    # ═══════════════════════════════════════════════════════════════════
    # UTILITÁRIOS
    # ═══════════════════════════════════════════════════════════════════

    def _set_icon(self):
        """Cria icone de tomate 32x32 programaticamente e aplica na janela."""
        try:
            img = tk.PhotoImage(width=32, height=32)
            # Tomate (circulo vermelho)
            for x in range(32):
                for y in range(32):
                    dx, dy = x - 16, y - 18
                    dist = (dx*dx)/(14*14) + (dy*dy)/(12*12)
                    if dist <= 1.0:
                        # Gradiente simples: mais claro no canto superior esquerdo
                        bright = max(0, min(255, int(255 - dist * 60 - dy * 2)))
                        r = min(255, bright + 20)
                        g = max(0, int(bright * 0.25))
                        b = max(0, int(bright * 0.3))
                        img.put(f"#{r:02x}{g:02x}{b:02x}", to=(x, y))
            # Folha/talo (retangulo verde no topo)
            for x in range(14, 19):
                for y in range(2, 9):
                    img.put("#4a9e4a", to=(x, y))
            self.root.iconphoto(True, img)
        except Exception:
            pass

    def _toggle_pin(self, event=None):
        v = not self.root.attributes("-topmost")
        self.root.attributes("-topmost", v); self.cfg["always_on_top"] = v
        self.btn_pin.config(fg=C["amber"] if v else C["text_faint"])
        save_json(CONFIG_PATH, self.cfg)

    def _on_close(self):
        if self.state != self.IDLE: self._save_session()
        self.root.destroy()

    def _rebuild_cycle_dots(self):
        for d in self.cycle_dots: self.canvas.delete(d)
        self.cycle_dots.clear(); self._create_cycle_dots()
        self._show_dots(self.mode == self.MODE_POMODORO)

    @staticmethod
    def _fmt(s):
        s = int(s)
        if s < 60: return f"{s}s"
        m, s = divmod(s, 60); h, m = divmod(m, 60)
        return f"{h}h {m}min" if h else f"{m}min {s}s"

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    PomodoroTimer().run()
