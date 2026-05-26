from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QMessageBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QSizePolicy
)
from PyQt5.QtGui import QFont, QPainter, QPixmap, QIcon
from PyQt5.QtCore import Qt
from PyQt5 import QtGui

import numpy as np
import matplotlib
matplotlib.use("Qt5Agg")

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure

from metodos.interpolacion.lagrange import interpolacion_lagrange, formula_polinomio


PANEL_STYLE = """
QFrame {
    background-color: rgba(10, 20, 60, 210);
    border-radius: 8px;
    border: 1px solid rgba(41, 121, 255, 120);
}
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
BTN_SM_STYLE = """
QPushButton {
    background-color: rgba(25, 60, 140, 220);
    color: white;
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 11px;
    border: 1px solid rgba(41,121,255,150);
}
QPushButton:hover   { background-color: rgba(41,121,255,220); }
QPushButton:pressed { background-color: rgba(20,80,200,255);  }
"""


def _formula_a_latex(formula_str):
    """Convierte la fórmula string a LaTeX para matplotlib."""
    import re
    s = formula_str
    # Quitar "P(x) = " si viene incluido
    s = re.sub(r"^P\(x\)\s*=\s*", "", s.strip())
    # x^n -> x^{n}
    s = re.sub(r"x\^(\d+)", r"x^{\1}", s)
    # fracciones: a/b -> \frac{a}{b}
    s = re.sub(r"(\d+)/(\d+)", r"\\frac{\1}{\2}", s)
    # limpiar espacios dobles
    s = re.sub(r"  +", " ", s)
    return r"$f(x) = " + s + r"$"


class LagrangeUI(QWidget):

    def __init__(self, volver_callback=None):
        super().__init__()
        self._volver = volver_callback
        self.setWindowTitle("Interpolación de Lagrange")
        self.resize(1300, 820)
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
        titulo = QLabel("Interpolación de Lagrange")
        titulo.setFont(QFont("Arial", 22, QFont.Bold))
        titulo.setStyleSheet("color:white; background: transparent;")
        titulo.setAlignment(Qt.AlignCenter)
        barra.addWidget(btn_volver)
        barra.addWidget(titulo, stretch=1)
        main.addLayout(barra)

        # ── Fila superior: datos | gráfica ────────────────────────────────────
        fila_top = QHBoxLayout()
        fila_top.setSpacing(8)
        fila_top.addWidget(self._panel_datos(),   1)
        fila_top.addWidget(self._panel_grafica(), 2)
        main.addLayout(fila_top, stretch=5)

        # ── Fila inferior: fórmula LaTeX ──────────────────────────────────────
        fila_bot = QHBoxLayout()
        fila_bot.setSpacing(8)
        fila_bot.addWidget(self._panel_resultado(), 1)
        fila_bot.addWidget(self._panel_formula_latex(), 2)
        main.addLayout(fila_bot, stretch=2)

    # ═════════ PANEL DATOS ═════════
    def _panel_datos(self):
        frame = QFrame()
        frame.setStyleSheet(PANEL_STYLE)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(10, 8, 10, 8)
        lay.setSpacing(5)

        lay.addWidget(self._header("Tabla de Datos", "assets/icono_datos.png"))

        self.tabla_pts = QTableWidget(4, 2)
        self.tabla_pts.setHorizontalHeaderLabels(["X", "Y"])
        self.tabla_pts.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabla_pts.setStyleSheet(TABLE_STYLE)
        self.tabla_pts.verticalHeader().setVisible(False)
        self.tabla_pts.setAlternatingRowColors(True)
        lay.addWidget(self.tabla_pts)

        for col in range(2):
            item = QTableWidgetItem("")
            item.setBackground(QtGui.QColor(30, 80, 160, 120))
            self.tabla_pts.setItem(0, col, item)

        fila_btn = QHBoxLayout()
        btn_add = QPushButton("＋ Fila")
        btn_add.setStyleSheet(BTN_SM_STYLE)
        btn_add.clicked.connect(lambda: self.tabla_pts.insertRow(self.tabla_pts.rowCount()))
        btn_del = QPushButton("－ Fila")
        btn_del.setStyleSheet(BTN_SM_STYLE)
        btn_del.clicked.connect(self._eliminar_fila)
        fila_btn.addWidget(btn_add)
        fila_btn.addWidget(btn_del)
        lay.addLayout(fila_btn)

        btn_calc = QPushButton("  Calcular")
        btn_calc.setStyleSheet(BTN_STYLE)
        btn_calc.clicked.connect(self.calcular)
        lay.addWidget(btn_calc)
        lay.addStretch()
        return frame

    # ═════════ PANEL GRÁFICA ═════════
    def _panel_grafica(self):
        frame = QFrame()
        frame.setStyleSheet(PANEL_STYLE)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(10, 8, 10, 4)
        lay.setSpacing(4)

        lay.addWidget(self._header("Gráfica del Polinomio", "assets/icono_grafica.png"))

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
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(10, 8, 10, 8)
        lay.setSpacing(6)

        lay.addWidget(self._header("Resultados", "assets/icono_resultado.png"))

        self.lbl_eval = QLabel("Grado: —")
        self.lbl_eval.setStyleSheet("color: #7ec8e3; font-size: 13px; font-weight: bold; background: transparent; border: none;")
        self.lbl_eval.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lay.addWidget(self.lbl_eval)

        self.lbl_puntos = QLabel("Puntos: —")
        self.lbl_puntos.setStyleSheet("color: #ccd6f6; font-size: 12px; background: transparent; border: none;")
        lay.addWidget(self.lbl_puntos)

        lay.addStretch()
        return frame

    # ═════════ PANEL FÓRMULA LATEX ═════════
    def _panel_formula_latex(self):
        frame = QFrame()
        frame.setStyleSheet(PANEL_STYLE)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(10, 8, 10, 4)
        lay.setSpacing(4)

        lay.addWidget(self._header("Polinomio de Lagrange", "assets/icono_resultado.png"))

        self.fig_formula = Figure(facecolor="#0a1440")
        self.fig_formula.patch.set_facecolor("#0a1440")
        self.canvas_formula = FigureCanvas(self.fig_formula)
        self.canvas_formula.setStyleSheet("background: transparent;")
        self.canvas_formula.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        lay.addWidget(self.canvas_formula)
        return frame

    # ═════════ CALCULAR ═════════
    def calcular(self):
        x_pts, y_pts = [], []
        for i in range(self.tabla_pts.rowCount()):
            xi = self.tabla_pts.item(i, 0)
            yi = self.tabla_pts.item(i, 1)
            if xi and yi and xi.text().strip() and yi.text().strip():
                try:
                    x_pts.append(float(xi.text()))
                    y_pts.append(float(yi.text()))
                except:
                    pass

        if len(x_pts) < 2:
            QMessageBox.warning(self, "Error", "Ingresa mínimo 2 puntos")
            return

        try:
            formula = formula_polinomio(x_pts, y_pts)
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))
            return

        self.lbl_eval.setText(f"Grado del polinomio: {len(x_pts)-1}")
        self.lbl_puntos.setText(f"Puntos ingresados: {len(x_pts)}")

        self._mostrar_formula_latex(formula)
        self.graficar(x_pts, y_pts)

    # ═════════ FÓRMULA LATEX ═════════
    def _mostrar_formula_latex(self, formula):
        self.fig_formula.clear()
        ax = self.fig_formula.add_subplot(111)
        ax.set_facecolor("#0a1440")
        self.fig_formula.patch.set_facecolor("#0a1440")
        ax.axis("off")

        latex = _formula_a_latex(formula)
        ax.text(0.5, 0.5, latex,
                fontsize=16,
                color="white",
                ha="center", va="center",
                transform=ax.transAxes,
                bbox=dict(boxstyle="round,pad=0.4",
                          facecolor=(25/255, 60/255, 120/255, 0.6),
                          edgecolor="#2979ff",
                          linewidth=1.2))

        self.fig_formula.tight_layout()
        self.canvas_formula.draw()

    # ═════════ GRAFICAR ═════════
    def graficar(self, x_pts, y_pts):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.set_facecolor("#0d1b4b")
        self.fig.patch.set_facecolor("#0a1440")

        x = np.linspace(min(x_pts) - 1, max(x_pts) + 1, 500)
        try:
            y, _ = interpolacion_lagrange(x_pts, y_pts, x)
            mask = np.isfinite(y)
            x, y = x[mask], y[mask]
        except Exception as e:
            print("Error en gráfica:", e)
            return

        ax.plot(x, y, color="#4fc3f7", linewidth=2, label="P(x)")
        ax.scatter(x_pts, y_pts, color="#ffd580", s=70, zorder=5, label="Puntos")

        # ── Coordenadas en cada punto ─────────────────────────────────────────
        for xi, yi in zip(x_pts, y_pts):
            ax.annotate(
                f"({xi:.2g}, {yi:.2g})",
                xy=(xi, yi),
                xytext=(6, 8),
                textcoords="offset points",
                color="#ffd580",
                fontsize=8,
                bbox=dict(boxstyle="round,pad=0.2",
                          facecolor="#0d1b4b",
                          edgecolor="#ffd580",
                          alpha=0.7,
                          linewidth=0.8)
            )

        # ── Ejes en 0 ─────────────────────────────────────────────────────────
        ax.axhline(0, color="#aabbcc", linewidth=1.5, zorder=2)
        ax.axvline(0, color="#aabbcc", linewidth=1.5, zorder=2)

        # ── Límites con los 4 cuadrantes visibles ─────────────────────────────
        x_min, x_max = x.min(), x.max()
        y_min, y_max = y.min(), y.max()
        y_range = y_max - y_min if y_max != y_min else 1
        x_range = x_max - x_min if x_max != x_min else 1

        ax.set_xlim(min(x_min, -x_range * 0.1), max(x_max, x_range * 0.1))
        ax.set_ylim(min(y_min - y_range * 0.15, -y_range * 0.1),
                    max(y_max + y_range * 0.15,  y_range * 0.1))

        # ── Etiquetas de cuadrantes ───────────────────────────────────────────
        xlim = ax.get_xlim()
        ylim = ax.get_ylim()
        ox = (xlim[1] - xlim[0]) * 0.03
        oy = (ylim[1] - ylim[0]) * 0.03
        kw = dict(fontsize=9, alpha=0.35, color="white")
        ax.text(xlim[1]-ox, ylim[1]-oy, "I",   ha="right", va="top",    **kw)
        ax.text(xlim[0]+ox, ylim[1]-oy, "II",  ha="left",  va="top",    **kw)
        ax.text(xlim[0]+ox, ylim[0]+oy, "III", ha="left",  va="bottom", **kw)
        ax.text(xlim[1]-ox, ylim[0]+oy, "IV",  ha="right", va="bottom", **kw)

        ax.tick_params(colors="white", labelsize=9)
        for spine in ax.spines.values():
            spine.set_edgecolor("#445566")
        ax.set_xlabel("X", color="white", fontsize=10)
        ax.set_ylabel("Y", color="white", fontsize=10)
        ax.legend(facecolor="#0d1b4b", labelcolor="white", fontsize=9)
        ax.grid(True, linestyle="--", color="#1a2a5a", linewidth=0.5)
        ax.set_title("Interpolación de Lagrange", color="white", fontsize=11, pad=8)

        self.fig.tight_layout()
        self.canvas.draw()

    # ═════════ HELPERS ═════════
    def _eliminar_fila(self):
        row = self.tabla_pts.currentRow()
        if row >= 0:
            self.tabla_pts.removeRow(row)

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