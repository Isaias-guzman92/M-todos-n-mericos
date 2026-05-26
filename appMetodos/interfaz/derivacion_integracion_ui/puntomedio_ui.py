from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QFrame, QMessageBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QSizePolicy,
    QGridLayout, QTabWidget, QSpacerItem
)
from PyQt5.QtGui import QFont, QPainter, QPixmap, QIcon
from PyQt5.QtCore import Qt

import numpy as np
import matplotlib
matplotlib.use("Qt5Agg")

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure

from metodos.derivacion_integracion.puntomedio import punto_medio, f

PANEL_STYLE = """
QFrame {
    background-color: rgba(10, 20, 60, 210);
    border-radius: 8px;
    border: 1px solid rgba(41, 121, 255, 120);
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
TAB_STYLE = """
QTabWidget::pane { background: transparent; border: none; }
QTabBar::tab {
    background: rgba(20, 45, 110, 180);
    color: #ccd6f6;
    padding: 4px 12px;
    border-radius: 4px;
    font-size: 11px;
    font-weight: bold;
    margin-right: 2px;
}
QTabBar::tab:selected { background: rgba(41, 121, 255, 200); color: white; }
QTabBar::tab:hover    { background: rgba(41, 121, 255, 130); }
"""


class PuntoMedioUI(QWidget):

    def __init__(self, volver_callback=None):
        super().__init__()
        self._volver = volver_callback
        self.setWindowTitle("Regla del Punto Medio")
        self.resize(1300, 800)
        self._bg = QPixmap("assets/fondo_2.png")

        main = QVBoxLayout(self)
        main.setContentsMargins(10, 10, 10, 10)
        main.setSpacing(6)

        # ── Barra superior ────────────────────────────────────────────────────
        barra = QHBoxLayout()
        btn_volver = QPushButton("←")
        btn_volver.setFixedSize(34, 34)
        btn_volver.setStyleSheet(BTN_STYLE)
        btn_volver.clicked.connect(self._on_volver)
        titulo = QLabel("Regla del Punto Medio")
        titulo.setFont(QFont("Arial", 22, QFont.Bold))
        titulo.setStyleSheet("color:white; background: transparent;")
        titulo.setAlignment(Qt.AlignCenter)
        barra.addWidget(btn_volver)
        barra.addWidget(titulo, stretch=1)
        main.addLayout(barra)

        # ── Filas ─────────────────────────────────────────────────────────────
        fila_top = QHBoxLayout()
        fila_top.setSpacing(8)
        fila_top.addWidget(self._panel_datos(),   1)
        fila_top.addWidget(self._panel_grafica(), 2)
        main.addLayout(fila_top, stretch=5)

        fila_bot = QHBoxLayout()
        fila_bot.setSpacing(8)
        fila_bot.addWidget(self._panel_resultado(),   1)
        fila_bot.addWidget(self._panel_iteraciones(), 2)
        main.addLayout(fila_bot, stretch=3)

    # ═════════ PANEL DATOS ═════════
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
        self.input_func.setPlaceholderText("Ej: x^2, sin(x)")
        self.input_func.setStyleSheet(INPUT_STYLE)
        lay.addWidget(self.input_func)

        lay.addWidget(self._teclado_matematico())

        lay.addWidget(QLabel("Límite a:", styleSheet=LABEL_STYLE))
        self.input_a = QLineEdit()
        self.input_a.setPlaceholderText("Ej: 0")
        self.input_a.setStyleSheet(INPUT_STYLE)
        lay.addWidget(self.input_a)

        lay.addWidget(QLabel("Límite b:", styleSheet=LABEL_STYLE))
        self.input_b = QLineEdit()
        self.input_b.setPlaceholderText("Ej: 1")
        self.input_b.setStyleSheet(INPUT_STYLE)
        lay.addWidget(self.input_b)

        lay.addWidget(QLabel("Subintervalos n:", styleSheet=LABEL_STYLE))
        self.input_n = QLineEdit()
        self.input_n.setPlaceholderText("Ej: 4")
        self.input_n.setStyleSheet(INPUT_STYLE)
        lay.addWidget(self.input_n)

        lay.addSpacerItem(QSpacerItem(0, 4))
        btn = QPushButton("  Calcular")
        btn.setStyleSheet(BTN_STYLE)
        btn.clicked.connect(self.calcular)
        lay.addWidget(btn)
        lay.addStretch()
        return frame

    # ═════════ TECLADO ═════════
    def _teclado_matematico(self):
        cont = QFrame()
        cont.setStyleSheet("""
            QFrame {
                background-color: rgba(15,30,80,150);
                border-radius: 6px;
                border: 1px solid rgba(41,121,255,60);
            }
        """)
        vlay = QVBoxLayout(cont)
        vlay.setContentsMargins(3, 3, 3, 3)
        vlay.setSpacing(0)

        tabs = QTabWidget()
        tabs.setStyleSheet(TAB_STYLE)

        tab1 = QWidget()
        tab1.setStyleSheet("background: transparent;")
        g1 = QGridLayout(tab1)
        g1.setContentsMargins(3, 3, 3, 3)
        g1.setSpacing(3)
        teclas_123 = [
            ("x",  "x",    True),  ("y",  "y",    True),  ("π",  "pi",   True),
            ("e",  "e",    True),  ("(",  "(",    False), (")",  ")",    False),
            ("x²", "x^2", False), ("√x", "sqrt(",False), ("+",  "+",   False),
            ("-",  "-",   False), ("×",  "*",    False), ("÷",  "/",   False),
            ("^",  "^",   False), ("⌫",  None,   True),
        ]
        for idx, (label, ins, accent) in enumerate(teclas_123):
            btn = QPushButton(label)
            btn.setStyleSheet(BTN_KEY_ACCENT if accent else BTN_KEY_STYLE)
            if ins is None:
                btn.clicked.connect(self._borrar)
            else:
                btn.clicked.connect(lambda _, t=ins: self._insertar(t))
            g1.addWidget(btn, idx // 3, idx % 3)

        tab2 = QWidget()
        tab2.setStyleSheet("background: transparent;")
        g2 = QGridLayout(tab2)
        g2.setContentsMargins(3, 3, 3, 3)
        g2.setSpacing(3)
        teclas_fx = [
            ("sin",   "sin(",  False), ("cos",   "cos(",  False), ("tan",   "tan(",  False),
            ("sin⁻¹","asin(", False), ("cos⁻¹","acos(", False), ("tan⁻¹","atan(", False),
            ("ln",    "log(",  False), ("log₁₀","log10(",False), ("eⁿ",   "exp(",  False),
            (")",     ")",     False), ("⌫",     None,    True),
        ]
        for idx, (label, ins, accent) in enumerate(teclas_fx):
            btn = QPushButton(label)
            btn.setStyleSheet(BTN_KEY_ACCENT if accent else BTN_KEY_STYLE)
            if ins is None:
                btn.clicked.connect(self._borrar)
            else:
                btn.clicked.connect(lambda _, t=ins: self._insertar(t))
            g2.addWidget(btn, idx // 3, idx % 3)

        tabs.addTab(tab1, "123")
        tabs.addTab(tab2, "f(x)")
        vlay.addWidget(tabs)
        return cont

    def _insertar(self, txt):
        pos = self.input_func.cursorPosition()
        text = self.input_func.text()
        self.input_func.setText(text[:pos] + txt + text[pos:])
        self.input_func.setCursorPosition(pos + len(txt))

    def _borrar(self):
        pos = self.input_func.cursorPosition()
        if pos > 0:
            text = self.input_func.text()
            self.input_func.setText(text[:pos-1] + text[pos:])
            self.input_func.setCursorPosition(pos - 1)

    # ═════════ PANEL GRÁFICA ═════════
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

        self.toolbar = NavigationToolbar(self.canvas, frame)
        self.toolbar.hide()

        barra_graf = QHBoxLayout()
        barra_graf.setSpacing(4)
        barra_graf.setContentsMargins(0, 0, 0, 0)
        for ruta, tooltip, accion in [
            ("assets/icono_inicio.png",   "Inicio",   self.toolbar.home),
            ("assets/icono_atras.png",    "Atrás",    self.toolbar.back),
            ("assets/icono_adelante.png", "Adelante", self.toolbar.forward),
            ("assets/icono_zoom.png",     "Zoom",     self.toolbar.zoom),
            ("assets/icono_guardar.png",  "Guardar",  self.toolbar.save_figure),
        ]:
            btn = QPushButton()
            btn.setToolTip(tooltip)
            btn.setFixedSize(30, 30)
            px = QPixmap(ruta)
            if not px.isNull():
                btn.setIcon(QIcon(px))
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

    # ═════════ PANEL RESULTADO ═════════
    def _panel_resultado(self):
        frame = QFrame()
        frame.setStyleSheet(PANEL_STYLE)
        frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(10, 8, 10, 8)
        lay.setSpacing(6)

        lay.addWidget(self._header("Resultados", "assets/icono_resultado.png"))

        self.lbl_area = QLabel("Área: —")
        self.lbl_area.setStyleSheet("color: #7ec8e3; font-size: 14px; font-weight: bold; background: transparent; border: none;")
        self.lbl_area.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lay.addWidget(self.lbl_area)

        self.lbl_h = QLabel("h: —")
        self.lbl_h.setStyleSheet("color: #ccd6f6; font-size: 12px; background: transparent; border: none;")
        lay.addWidget(self.lbl_h)

        self.lbl_n = QLabel("n: —")
        self.lbl_n.setStyleSheet("color: #ccd6f6; font-size: 12px; background: transparent; border: none;")
        lay.addWidget(self.lbl_n)

        self.lbl_formula = QLabel("Fórmula: h · Σ f(xₘ)")
        self.lbl_formula.setStyleSheet("color: #ffd580; font-size: 11px; background: transparent; border: none;")
        lay.addWidget(self.lbl_formula)

        lay.addStretch()
        return frame

    # ═════════ PANEL TABLA ═════════
    def _panel_iteraciones(self):
        frame = QFrame()
        frame.setStyleSheet(PANEL_STYLE)
        frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(10, 8, 10, 8)
        lay.setSpacing(4)

        lay.addWidget(self._header("Tabla de Puntos Medios", "assets/icono_tabla.png"))

        self.tabla = QTableWidget(0, 3)
        self.tabla.setHorizontalHeaderLabels(["i", "xₘ (punto medio)", "f(xₘ)"])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabla.setStyleSheet(TABLE_STYLE)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabla.setAlternatingRowColors(True)
        lay.addWidget(self.tabla)
        return frame

    # ═════════ CALCULAR ═════════
    def calcular(self):
        try:
            func = self.input_func.text().strip()
            if not func:
                QMessageBox.warning(self, "Error", "Ingresa una función"); return
            a = float(self.input_a.text().replace(",", "."))
            b = float(self.input_b.text().replace(",", "."))
            n = int(self.input_n.text())
        except:
            QMessageBox.warning(self, "Error", "Datos inválidos"); return

        try:
            integral, tabla = punto_medio(func, a, b, n)
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e)); return

        h = (b - a) / n
        self.lbl_area.setText(f"Área ≈ {integral:.15f}")
        self.lbl_h.setText(f"h = {h:.8f}")
        self.lbl_n.setText(f"n = {n} subintervalos")

        self.tabla.setRowCount(len(tabla))
        for i, (xm, fxm) in enumerate(tabla):
            for col, val in [(0, str(i)), (1, f"{xm:.8f}"), (2, f"{fxm:.8f}")]:
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignCenter)
                if col == 1:
                    item.setForeground(Qt.yellow)
                self.tabla.setItem(i, col, item)

        self.graficar(func, a, b, tabla, integral)

    # ═════════ GRAFICAR ═════════
    def graficar(self, func, a, b, tabla, area):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.set_facecolor("#0d1b4b")
        self.fig.patch.set_facecolor("#0a1440")

        x_plot = np.linspace(a - (b-a)*0.1, b + (b-a)*0.1, 500)
        try:
            y_plot = f(func, x_plot)
            mask = np.isfinite(y_plot)
            x_plot, y_plot = x_plot[mask], y_plot[mask]
        except:
            return

        # Curva
        ax.plot(x_plot, y_plot, color="#4fc3f7", linewidth=2, label="f(x)", zorder=3)

        # Rectángulos del punto medio
        h = (b - a) / len(tabla)
        for i, (xm, fxm) in enumerate(tabla):
            xi = a + i * h
            rect = __import__('matplotlib.patches', fromlist=['Rectangle']).Rectangle(
                (xi, 0), h, fxm,
                linewidth=1,
                edgecolor="#ffd580",
                facecolor=(255/255, 213/255, 128/255, 0.15)
            )
            ax.add_patch(rect)
            ax.scatter([xm], [fxm], color="#ffd580", s=40, zorder=5)

        # Área sombreada debajo de la curva
        x_fill = np.linspace(a, b, 500)
        try:
            y_fill = f(func, x_fill)
            ax.fill_between(x_fill, y_fill, 0, alpha=0.15, color="#2979ff", label="Área real")
        except:
            pass

        # Límites a y b
        ax.axvline(a, color="#ffd580", linestyle="--", linewidth=1, label=f"a={a}")
        ax.axvline(b, color="#80d8ff", linestyle="--", linewidth=1, label=f"b={b}")

        # Ejes
        ax.axhline(0, color="#aabbcc", linewidth=1.2, zorder=2)
        ax.axvline(0, color="#aabbcc", linewidth=1.2, zorder=2)

        # Texto del área
        ax.text(0.98, 0.95, f"Área ≈ {area:.6f}",
                transform=ax.transAxes,
                color="white", fontsize=9,
                ha="right", va="top",
                bbox=dict(facecolor=(25/255, 60/255, 120/255, 0.7),
                          edgecolor="#2979ff", linewidth=1))

        y_min, y_max = y_plot.min(), y_plot.max()
        y_range = y_max - y_min if y_max != y_min else 1
        ax.set_ylim(min(y_min - y_range*0.15, -y_range*0.05),
                    max(y_max + y_range*0.15,  y_range*0.05))
        ax.set_xlim(x_plot.min(), x_plot.max())

        ax.tick_params(colors="white", labelsize=9)
        for spine in ax.spines.values():
            spine.set_edgecolor("#445566")
        ax.set_xlabel("X", color="white", fontsize=10)
        ax.set_ylabel("Y", color="white", fontsize=10)
        ax.legend(facecolor="#0d1b4b", labelcolor="white", fontsize=9)
        ax.grid(True, linestyle="--", color="#1a2a5a", linewidth=0.5)
        ax.set_title("Regla del Punto Medio", color="white", fontsize=11, pad=8)

        self.fig.tight_layout()
        self.canvas.draw()

    # ═════════ HELPERS ═════════
    def _header(self, texto, icono=None):
        widget = QWidget()
        widget.setStyleSheet("QWidget { background-color: rgba(25,60,120,180); border-radius: 4px; }")
        lay = QHBoxLayout(widget)
        lay.setContentsMargins(8, 4, 8, 4)
        lay.setSpacing(6)
        if icono:
            lbl_ico = QLabel()
            px = QPixmap(icono).scaled(18, 18, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            if not px.isNull():
                lbl_ico.setPixmap(px)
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