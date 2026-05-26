from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QFrame, QMessageBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QSizePolicy, QSpacerItem, QGridLayout, QTabWidget
)
from PyQt5.QtGui import QFont, QPainter, QPixmap, QIcon
from PyQt5.QtCore import Qt
import numpy as np
import matplotlib
matplotlib.use("Qt5Agg")
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure

from metodos.raices.biseccion import biseccion, f

PANEL_STYLE = """
    QFrame {
        background-color: rgba(10, 20, 60, 210);
        border-radius: 8px;
        border: 1px solid rgba(41, 121, 255, 120);
    }
"""
HEADER_STYLE = """
    QLabel {
        color: white;
        font-size: 12px;
        font-weight: bold;
        background-color: rgba(25, 60, 120, 180);
        border-radius: 4px;
        padding: 5px 8px;
        border: none;
    }
"""
LABEL_STYLE = "color: #ccd6f6; background: transparent; border: none; font-size: 12px;"
INPUT_STYLE = """
    QLineEdit {
        background-color: rgba(255,255,255,15);
        color: white;
        border: 1px solid rgba(41,121,255,150);
        border-radius: 4px;
        padding: 4px 8px;
        font-size: 12px;
    }
    QLineEdit:focus { border: 1px solid #2979ff; }
"""
BTN_STYLE = """
    QPushButton {
        background-color: rgba(25, 60, 140, 220);
        color: white;
        border-radius: 5px;
        padding: 7px;
        font-size: 12px;
        font-weight: bold;
        border: 1px solid rgba(41,121,255,150);
    }
    QPushButton:hover   { background-color: rgba(41,121,255,220); }
    QPushButton:pressed { background-color: rgba(20,80,200,255);  }
"""
BTN_KEY_STYLE = """
    QPushButton {
        background-color: rgba(20, 45, 110, 200);
        color: #ccd6f6;
        border-radius: 4px;
        padding: 4px 2px;
        font-size: 11px;
        border: 1px solid rgba(41,121,255,80);
        min-height: 24px;
    }
    QPushButton:hover   { background-color: rgba(41,121,255,180); color: white; }
    QPushButton:pressed { background-color: rgba(20,80,200,255); }
"""
BTN_KEY_ACCENT = """
    QPushButton {
        background-color: rgba(41, 100, 200, 180);
        color: white;
        border-radius: 4px;
        padding: 4px 2px;
        font-size: 11px;
        font-weight: bold;
        border: 1px solid rgba(41,121,255,150);
        min-height: 24px;
    }
    QPushButton:hover   { background-color: rgba(41,121,255,220); }
    QPushButton:pressed { background-color: rgba(20,80,200,255);  }
"""
TABLE_STYLE = """
    QTableWidget {
        background-color: rgba(8, 16, 50, 200);
        color: white;
        gridline-color: rgba(41,121,255,60);
        border: none;
        font-size: 11px;
    }
    QHeaderView::section {
        background-color: rgba(25,60,120,220);
        color: white;
        font-weight: bold;
        border: none;
        padding: 4px;
        font-size: 11px;
    }
    QTableWidget::item { padding: 2px; }
    QTableWidget::item:selected { background-color: rgba(41,121,255,120); }
    QTableWidget { alternate-background-color: rgba(20,40,90,120); }
"""


class BiseccionUI(QWidget):
    def __init__(self, volver_callback=None):
        super().__init__()
        self._volver = volver_callback
        self.setWindowTitle("Bisección")
        self.resize(1300, 800)
        self._bg = QPixmap("assets/fondo_2.png")

        main = QVBoxLayout(self)
        main.setContentsMargins(10, 10, 10, 10)
        main.setSpacing(6)

        barra = QHBoxLayout()
        btn_volver = QPushButton("←")
        btn_volver.setFixedSize(34, 34)
        btn_volver.setStyleSheet(BTN_STYLE)
        btn_volver.clicked.connect(self._on_volver)
        barra.addWidget(btn_volver)

        titulo = QLabel("Método de Bisección")
        titulo.setFont(QFont("Arial", 22, QFont.Bold))
        titulo.setStyleSheet("color: white; background: transparent;")
        titulo.setAlignment(Qt.AlignCenter)
        barra.addWidget(titulo, stretch=1)
        main.addLayout(barra)

        fila_top = QHBoxLayout()
        fila_top.setSpacing(8)
        fila_top.addWidget(self._panel_datos(),   stretch=1)
        fila_top.addWidget(self._panel_grafica(), stretch=2)
        main.addLayout(fila_top, stretch=5)

        fila_bot = QHBoxLayout()
        fila_bot.setSpacing(8)
        fila_bot.addWidget(self._panel_resultado(),   stretch=1)
        fila_bot.addWidget(self._panel_iteraciones(), stretch=2)
        main.addLayout(fila_bot, stretch=3)

    def _panel_datos(self):
        frame = QFrame()
        frame.setStyleSheet(PANEL_STYLE)
        frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(10, 8, 10, 8)
        lay.setSpacing(5)

        lay.addWidget(self._header("Tabla de Datos", "assets/icono_datos.png"))
        lay.addWidget(QLabel("f(x):", styleSheet=LABEL_STYLE))
        self.input_func = QLineEdit()
        self.input_func.setPlaceholderText("Ej: x^3 - x - 2")
        self.input_func.setStyleSheet(INPUT_STYLE)
        lay.addWidget(self.input_func)
        lay.addWidget(self._teclado_matematico())

        lay.addWidget(QLabel("Extremo a:", styleSheet=LABEL_STYLE))
        self.input_a = QLineEdit()
        self.input_a.setPlaceholderText("Ej: 1")
        self.input_a.setStyleSheet(INPUT_STYLE)
        lay.addWidget(self.input_a)

        lay.addWidget(QLabel("Extremo b:", styleSheet=LABEL_STYLE))
        self.input_b = QLineEdit()
        self.input_b.setPlaceholderText("Ej: 2")
        self.input_b.setStyleSheet(INPUT_STYLE)
        lay.addWidget(self.input_b)

        lay.addWidget(QLabel("Tolerancia:", styleSheet=LABEL_STYLE))
        self.input_tol = QLineEdit()
        self.input_tol.setPlaceholderText("1e-6")
        self.input_tol.setStyleSheet(INPUT_STYLE)
        lay.addWidget(self.input_tol)

        lay.addSpacerItem(QSpacerItem(0, 4))
        btn = QPushButton("  Calcular")
        btn.setStyleSheet(BTN_STYLE)
        btn.clicked.connect(self.calcular)
        lay.addWidget(btn)
        lay.addStretch()
        return frame

    def _teclado_matematico(self):
        from PyQt5.QtWidgets import QWidget as QW
        contenedor = QFrame()
        contenedor.setStyleSheet("""
            QFrame {
                background-color: rgba(15, 30, 80, 150);
                border-radius: 6px;
                border: 1px solid rgba(41,121,255,60);
            }
        """)
        vlay = QVBoxLayout(contenedor)
        vlay.setContentsMargins(3, 3, 3, 3)
        vlay.setSpacing(0)

        TAB_STYLE = """
            QTabWidget::pane {
                background: transparent;
                border: none;
            }
            QTabBar::tab {
                background: rgba(20, 45, 110, 180);
                color: #ccd6f6;
                padding: 4px 12px;
                border-radius: 4px;
                font-size: 11px;
                font-weight: bold;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background: rgba(41, 121, 255, 200);
                color: white;
            }
            QTabBar::tab:hover {
                background: rgba(41, 121, 255, 130);
            }
        """

        tabs = QTabWidget()
        tabs.setStyleSheet(TAB_STYLE)

        # ── Pestaña 123 ───────────────────────────────────────────────────────
        tab1 = QW()
        tab1.setStyleSheet("background: transparent;")
        g1 = QGridLayout(tab1)
        g1.setContentsMargins(3, 3, 3, 3)
        g1.setSpacing(3)

        teclas_123 = [
            ("x",   "x",      True),  ("y",   "y",      True),  ("π",   "pi",    True),
            ("e",   "e",      True),  ("(",   "(",      False), (")",   ")",     False),
            ("x²",  "x^2",   False), ("√x",  "sqrt(", False), ("+",   "+",     False),
            ("-",   "-",     False), ("×",   "*",      False), ("÷",   "/",     False),
            ("^",   "^",     False), ("⌫",   None,     True),
        ]
        for idx, (label, insertar, acento) in enumerate(teclas_123):
            btn = QPushButton(label)
            btn.setStyleSheet(BTN_KEY_ACCENT if acento else BTN_KEY_STYLE)
            if insertar is None:
                btn.clicked.connect(self._borrar_ultimo)
            else:
                btn.clicked.connect(lambda _, t=insertar: self._insertar(t))
            g1.addWidget(btn, idx // 3, idx % 3)

        # ── Pestaña f(x) ──────────────────────────────────────────────────────
        tab2 = QW()
        tab2.setStyleSheet("background: transparent;")
        g2 = QGridLayout(tab2)
        g2.setContentsMargins(3, 3, 3, 3)
        g2.setSpacing(3)

        teclas_fx = [
            ("sin",    "sin(",       False), ("cos",    "cos(",       False), ("tg",     "tan(",       False),
            ("sin⁻¹", "asin(",      False), ("cos⁻¹", "acos(",      False), ("tg⁻¹",  "atan(",      False),
            ("ln",     "log(",       False), ("log₁₀", "log10(",     False), ("logₙ",  "log(",       False),
            ("eⁿ",    "exp(",       False), ("10ⁿ",   "10^",        False), ("ⁿ√x",   "x^(1/",     False),
            (")",      ")",          False), ("⌫",     None,         True),
        ]
        for idx, (label, insertar, acento) in enumerate(teclas_fx):
            btn = QPushButton(label)
            btn.setStyleSheet(BTN_KEY_ACCENT if acento else BTN_KEY_STYLE)
            if insertar is None:
                btn.clicked.connect(self._borrar_ultimo)
            else:
                btn.clicked.connect(lambda _, t=insertar: self._insertar(t))
            g2.addWidget(btn, idx // 3, idx % 3)

        tabs.addTab(tab1, "123")
        tabs.addTab(tab2, "f(x)")
        vlay.addWidget(tabs)
        return contenedor

    def _insertar(self, texto):
        self.input_func.setFocus()
        pos = self.input_func.cursorPosition()
        actual = self.input_func.text()
        self.input_func.setText(actual[:pos] + texto + actual[pos:])
        self.input_func.setCursorPosition(pos + len(texto))

    def _borrar_ultimo(self):
        self.input_func.setFocus()
        pos = self.input_func.cursorPosition()
        if pos > 0:
            actual = self.input_func.text()
            self.input_func.setText(actual[:pos-1] + actual[pos:])
            self.input_func.setCursorPosition(pos - 1)

    def _panel_grafica(self):
        frame = QFrame()
        frame.setStyleSheet(PANEL_STYLE)
        frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(10, 8, 10, 4)
        lay.setSpacing(4)

        lay.addWidget(self._header("Gráfica de la Función", "assets/icono_grafica.png"))

        self.fig = Figure(facecolor="#0a1440")
        self.canvas = FigureCanvas(self.fig)
        self.canvas.setStyleSheet("background: transparent;")
        self.canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        # Toolbar oculta (necesaria internamente por matplotlib)
        self.toolbar = NavigationToolbar(self.canvas, frame)
        self.toolbar.hide()

        # Barra de botones personalizada con iconos
        barra_graf = QHBoxLayout()
        barra_graf.setSpacing(4)
        barra_graf.setContentsMargins(0, 0, 0, 0)

        botones_graf = [
            ("assets/icono_inicio.png",    "Inicio",    self.toolbar.home),
            ("assets/icono_atras.png",     "Atrás",     self.toolbar.back),
            ("assets/icono_adelante.png",  "Adelante",  self.toolbar.forward),
            ("assets/icono_zoom.png",      "Zoom",      self.toolbar.zoom),
            ("assets/icono_guardar.png",   "Guardar",   self.toolbar.save_figure),
        ]

        for ruta, tooltip, accion in botones_graf:
            btn = QPushButton()
            btn.setToolTip(tooltip)
            btn.setFixedSize(30, 30)
            pixmap = QPixmap(ruta)
            if not pixmap.isNull():
                btn.setIcon(QIcon(pixmap))
                btn.setIconSize(btn.size())
            else:
                btn.setText(tooltip[0])
            btn.setStyleSheet(BTN_STYLE)
            btn.clicked.connect(accion)
            barra_graf.addWidget(btn)

        barra_graf.addStretch()
        lay.addLayout(barra_graf)
        lay.addWidget(self.canvas)
        return frame

    def _panel_resultado(self):
        frame = QFrame()
        frame.setStyleSheet(PANEL_STYLE)
        frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(10, 8, 10, 8)
        lay.setSpacing(6)

        lay.addWidget(self._header("Resultados", "assets/icono_resultado.png"))

        self.lbl_raiz = QLabel("Raíz: —")
        self.lbl_raiz.setStyleSheet("color: #7ec8e3; font-size: 13px; font-weight: bold; background: transparent; border: none;")
        self.lbl_raiz.setWordWrap(True)
        self.lbl_raiz.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lay.addWidget(self.lbl_raiz)

        self.lbl_fx = QLabel("f(raíz): —")
        self.lbl_fx.setStyleSheet("color: #ccd6f6; font-size: 12px; background: transparent; border: none;")
        self.lbl_fx.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lay.addWidget(self.lbl_fx)

        self.lbl_fa = QLabel("f(a): —")
        self.lbl_fa.setStyleSheet("color: #ffd580; font-size: 12px; background: transparent; border: none;")
        self.lbl_fa.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lay.addWidget(self.lbl_fa)

        self.lbl_fb = QLabel("f(b): —")
        self.lbl_fb.setStyleSheet("color: #80d8ff; font-size: 12px; background: transparent; border: none;")
        self.lbl_fb.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lay.addWidget(self.lbl_fb)

        self.lbl_iter = QLabel("Iteraciones: —")
        self.lbl_iter.setStyleSheet("color: #ccd6f6; font-size: 12px; background: transparent; border: none;")
        lay.addWidget(self.lbl_iter)

        self.lbl_error = QLabel("Error final: —")
        self.lbl_error.setStyleSheet("color: #ccd6f6; font-size: 12px; background: transparent; border: none;")
        lay.addWidget(self.lbl_error)

        lay.addStretch()
        return frame

    def _panel_iteraciones(self):
        frame = QFrame()
        frame.setStyleSheet(PANEL_STYLE)
        frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(10, 8, 10, 8)
        lay.setSpacing(4)

        lay.addWidget(self._header("Iteraciones de Bisección", "assets/icono_tabla.png"))

        self.tabla = QTableWidget(0, 8)
        self.tabla.setHorizontalHeaderLabels(["i", "a", "f(a)", "b", "f(b)", "c", "f(c)", "error"])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabla.setStyleSheet(TABLE_STYLE)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabla.setAlternatingRowColors(True)
        lay.addWidget(self.tabla)
        return frame

    def calcular(self):
        func = self.input_func.text().strip()
        if not func:
            QMessageBox.warning(self, "Error", "Debes ingresar una función"); return
        try:
            a = float(self.input_a.text().replace(",", "."))
        except:
            QMessageBox.warning(self, "Error", "Extremo a inválido"); return
        try:
            b = float(self.input_b.text().replace(",", "."))
        except:
            QMessageBox.warning(self, "Error", "Extremo b inválido"); return
        try:
            tol = float(self.input_tol.text().replace(",", ".") or 1e-6)
        except:
            tol = 1e-6

        try:
            raiz, iters = biseccion(func, a, b, tol)
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e)); return

        fa_val  = f(func, a)
        fb_val  = f(func, b)
        fx_raiz = f(func, raiz)

        self.lbl_raiz.setText(f"Raíz ≈ {raiz:.15f}")
        self.lbl_fx.setText(f"f(raíz) = {fx_raiz:.15e}")
        self.lbl_fa.setText(f"f(a) = {fa_val:.15f}")
        self.lbl_fb.setText(f"f(b) = {fb_val:.15f}")
        self.lbl_iter.setText(f"Iteraciones: {len(iters)}")
        self.lbl_error.setText(f"Error final: {iters[-1]['error']:.15e}")

        self.tabla.setRowCount(len(iters))
        for t in iters:
            i    = t["i"]
            fa_i = f(func, t["a"])
            fb_i = f(func, t["b"])
            datos = [
                (0, str(i)),
                (1, f"{t['a']:.10f}"),
                (2, f"{fa_i:.6e}"),
                (3, f"{t['b']:.10f}"),
                (4, f"{fb_i:.6e}"),
                (5, f"{t['c']:.10f}"),
                (6, f"{t['fc']:.6e}"),
                (7, f"{t['error']:.6e}"),
            ]
            for col, val in datos:
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignCenter)
                if col == 2:
                    item.setForeground(Qt.yellow)
                elif col == 4:
                    item.setForeground(Qt.cyan)
                self.tabla.setItem(i, col, item)

        self.graficar(func, a, b, raiz)

    def graficar(self, func, a, b, raiz):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.set_facecolor("#0d1b4b")
        self.fig.patch.set_facecolor("#0a1440")

        margen = max(abs(b - a), 1)
        x_min_plot = max(a - margen * 0.5, 1e-10) if "log" in func else a - margen * 0.5
        x = np.linspace(x_min_plot, b + margen * 0.5, 800)
        try:
            y = f(func, x)
            mask = np.isfinite(y)
            x, y = x[mask], y[mask]
        except:
            return

        if len(x) == 0:
            return

        # Curva
        ax.plot(x, y, color="#4fc3f7", linewidth=2, label="f(x)", zorder=3)

        # Sombreado intervalo
        x_int = x[(x >= a) & (x <= b)]
        try:
            y_int = f(func, x_int)
            ax.fill_between(x_int, y_int, 0, alpha=0.15, color="#2979ff")
        except:
            pass

        # ── Ejes X=0 y Y=0 visibles ──────────────────────────────────────────
        ax.axhline(0, color="#aabbcc", linewidth=1.2, zorder=2)   # eje X
        ax.axvline(0, color="#aabbcc", linewidth=1.2, zorder=2)   # eje Y

        # Líneas de a, b y raíz
        ax.axvline(a,    color="#ffd580", linestyle="--", linewidth=1.2, label=f"a = {a}")
        ax.axvline(b,    color="#80d8ff", linestyle="--", linewidth=1.2, label=f"b = {b}")
        ax.axvline(raiz, color="#ff4444", linestyle=":",  linewidth=1.5, label=f"raíz ≈ {raiz:.8f}")

        try:
            ax.scatter([a],    [f(func, a)], color="#ffd580", s=60, zorder=5)
            ax.scatter([b],    [f(func, b)], color="#80d8ff", s=60, zorder=5)
            ax.scatter([raiz], [0],          color="#ff4444", s=90, zorder=6)
        except:
            pass

        # Límites con margen
        y_min, y_max = y.min(), y.max()
        y_range = y_max - y_min if y_max != y_min else 1
        ax.set_ylim(y_min - y_range * 0.15, y_max + y_range * 0.15)
        ax.set_xlim(x.min(), x.max())

        ax.tick_params(colors="white", labelsize=9)
        for spine in ax.spines.values():
            spine.set_edgecolor("#445566")
        ax.set_xlabel("X", color="white", fontsize=10)
        ax.set_ylabel("Y", color="white", fontsize=10)
        ax.legend(facecolor="#0d1b4b", labelcolor="white", fontsize=9)
        ax.grid(True, color="#1a2a5a", linewidth=0.5, linestyle="--")
        ax.set_title("Método de Bisección", color="white", fontsize=11, pad=8)

        self.fig.tight_layout()
        self.canvas.draw()

    def _header(self, texto, icono=None):
        widget = QWidget()
        widget.setStyleSheet("""
            QWidget {
                background-color: rgba(25, 60, 120, 180);
                border-radius: 4px;
            }
        """)
        lay = QHBoxLayout(widget)
        lay.setContentsMargins(8, 4, 8, 4)
        lay.setSpacing(6)

        if icono:
            lbl_ico = QLabel()
            pixmap = QPixmap(icono).scaled(18, 18, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            if not pixmap.isNull():
                lbl_ico.setPixmap(pixmap)
            lbl_ico.setStyleSheet("background: transparent; border: none;")
            lay.addWidget(lbl_ico)

        lbl_txt = QLabel(texto)
        lbl_txt.setStyleSheet("color: white; font-size: 12px; font-weight: bold; background: transparent; border: none;")
        lay.addWidget(lbl_txt)
        lay.addStretch()
        return widget

    def _on_volver(self):
        if self._volver:
            self._volver()
        self.close()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawPixmap(self.rect(), self._bg)
        super().paintEvent(event)