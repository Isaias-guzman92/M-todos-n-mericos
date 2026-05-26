from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QFrame, QMessageBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QSizePolicy, QSpacerItem,
    QSpinBox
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

from metodos.sistema_ecuasiones.gauss_seidel import gauss_seidel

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
SPINBOX_STYLE = """
QSpinBox {
    background-color: rgba(255,255,255,15);
    color: white;
    border: 1px solid rgba(41,121,255,150);
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 12px;
}
"""


class GaussSeidelUI(QWidget):

    def __init__(self, volver_callback=None):
        super().__init__()
        self._volver = volver_callback
        self.setWindowTitle("Método de Gauss-Seidel")
        self.resize(1300, 800)
        self._bg = QPixmap("assets/fondo_2.png")
        self._n = 3  # tamaño inicial del sistema

        main = QVBoxLayout(self)
        main.setContentsMargins(10, 10, 10, 10)
        main.setSpacing(6)

        # ── Barra superior ────────────────────────────────────────────────────
        barra = QHBoxLayout()
        btn_volver = QPushButton("←")
        btn_volver.setFixedSize(34, 34)
        btn_volver.setStyleSheet(BTN_STYLE)
        btn_volver.clicked.connect(self._on_volver)
        titulo = QLabel("Método de Gauss-Seidel")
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

        # Selector de tamaño
        fila_n = QHBoxLayout()
        lbl_n = QLabel("Tamaño del sistema (n×n):", styleSheet=LABEL_STYLE)
        fila_n.addWidget(lbl_n)
        self.spin_n = QSpinBox()
        self.spin_n.setMinimum(2)
        self.spin_n.setMaximum(8)
        self.spin_n.setValue(3)
        self.spin_n.setStyleSheet(SPINBOX_STYLE)
        self.spin_n.valueChanged.connect(self._actualizar_tablas)
        fila_n.addWidget(self.spin_n)
        lay.addLayout(fila_n)

        # Matriz A
        lay.addWidget(QLabel("Matriz A:", styleSheet=LABEL_STYLE))
        self.tabla_A = QTableWidget(3, 3)
        self.tabla_A.setStyleSheet(TABLE_STYLE)
        self.tabla_A.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabla_A.verticalHeader().setVisible(False)
        self.tabla_A.setFixedHeight(110)
        self._colorear_diagonal()
        lay.addWidget(self.tabla_A)

        # Vector b
        lay.addWidget(QLabel("Vector b:", styleSheet=LABEL_STYLE))
        self.tabla_b = QTableWidget(3, 1)
        self.tabla_b.setHorizontalHeaderLabels(["b"])
        self.tabla_b.setStyleSheet(TABLE_STYLE)
        self.tabla_b.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabla_b.verticalHeader().setVisible(False)
        self.tabla_b.setFixedHeight(110)
        lay.addWidget(self.tabla_b)

        # Tolerancia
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

    def _actualizar_tablas(self, n):
        self._n = n
        self.tabla_A.setRowCount(n)
        self.tabla_A.setColumnCount(n)
        self.tabla_b.setRowCount(n)
        self._colorear_diagonal()

    def _colorear_diagonal(self):
        n = self.tabla_A.rowCount()
        for i in range(n):
            for j in range(n):
                item = self.tabla_A.item(i, j)
                if item is None:
                    item = QTableWidgetItem("")
                    self.tabla_A.setItem(i, j, item)
                if i == j:
                    item.setBackground(QtGui.QColor(30, 80, 160, 120))

    # ═════════ PANEL GRÁFICA ═════════
    def _panel_grafica(self):
        frame = QFrame()
        frame.setStyleSheet(PANEL_STYLE)
        frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(10, 8, 10, 4)
        lay.setSpacing(4)

        lay.addWidget(self._header("Convergencia del Error", "assets/icono_grafica.png"))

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

        self.lbl_solucion = QLabel("Solución: —")
        self.lbl_solucion.setStyleSheet("color: #7ec8e3; font-size: 13px; font-weight: bold; background: transparent; border: none;")
        self.lbl_solucion.setWordWrap(True)
        self.lbl_solucion.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lay.addWidget(self.lbl_solucion)

        self.lbl_iter = QLabel("Iteraciones: —")
        self.lbl_iter.setStyleSheet("color: #ccd6f6; font-size: 12px; background: transparent; border: none;")
        lay.addWidget(self.lbl_iter)

        self.lbl_error = QLabel("Error final: —")
        self.lbl_error.setStyleSheet("color: #ccd6f6; font-size: 12px; background: transparent; border: none;")
        lay.addWidget(self.lbl_error)

        self.lbl_vars = QLabel("")
        self.lbl_vars.setStyleSheet("color: #ffd580; font-size: 12px; background: transparent; border: none;")
        self.lbl_vars.setWordWrap(True)
        self.lbl_vars.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lay.addWidget(self.lbl_vars)

        lay.addStretch()
        return frame

    # ═════════ PANEL ITERACIONES ═════════
    def _panel_iteraciones(self):
        frame = QFrame()
        frame.setStyleSheet(PANEL_STYLE)
        frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(10, 8, 10, 8)
        lay.setSpacing(4)

        lay.addWidget(self._header("Tabla de Iteraciones", "assets/icono_tabla.png"))

        self.tabla_iter = QTableWidget(0, 1)
        self.tabla_iter.setStyleSheet(TABLE_STYLE)
        self.tabla_iter.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabla_iter.verticalHeader().setVisible(False)
        self.tabla_iter.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabla_iter.setAlternatingRowColors(True)
        lay.addWidget(self.tabla_iter)
        return frame

    # ═════════ CALCULAR ═════════
    def calcular(self):
        n = self._n
        A, b = [], []

        # Leer matriz A
        try:
            for i in range(n):
                fila = []
                for j in range(n):
                    item = self.tabla_A.item(i, j)
                    val = float(item.text().replace(",", ".")) if item and item.text().strip() else 0.0
                    fila.append(val)
                A.append(fila)
        except:
            QMessageBox.warning(self, "Error", "Valores inválidos en la matriz A"); return

        # Leer vector b
        try:
            for i in range(n):
                item = self.tabla_b.item(i, 0)
                val = float(item.text().replace(",", ".")) if item and item.text().strip() else 0.0
                b.append(val)
        except:
            QMessageBox.warning(self, "Error", "Valores inválidos en el vector b"); return

        try:
            tol = float(self.input_tol.text().replace(",", ".") or 1e-6)
        except:
            tol = 1e-6

        try:
            x, tabla = gauss_seidel(A, b, tol)
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e)); return

        # Resultados
        vars_txt = "\n".join([f"x{i+1} = {x[i]:.15f}" for i in range(n)])
        self.lbl_solucion.setText("Solución encontrada ✔")
        self.lbl_iter.setText(f"Iteraciones: {len(tabla)}")
        self.lbl_error.setText(f"Error final: {tabla[-1]['error']:.2e}")
        self.lbl_vars.setText(vars_txt)

        # Tabla de iteraciones
        headers = ["i"] + [f"x{i+1}" for i in range(n)] + ["error"]
        self.tabla_iter.setColumnCount(len(headers))
        self.tabla_iter.setHorizontalHeaderLabels(headers)
        self.tabla_iter.setRowCount(len(tabla))

        for t in tabla:
            i = t["i"]
            item0 = QTableWidgetItem(str(i))
            item0.setTextAlignment(Qt.AlignCenter)
            self.tabla_iter.setItem(i, 0, item0)
            for j, xj in enumerate(t["x"]):
                item = QTableWidgetItem(f"{xj:.8f}")
                item.setTextAlignment(Qt.AlignCenter)
                item.setForeground(Qt.cyan)
                self.tabla_iter.setItem(i, j+1, item)
            item_e = QTableWidgetItem(f"{t['error']:.2e}")
            item_e.setTextAlignment(Qt.AlignCenter)
            item_e.setForeground(Qt.yellow)
            self.tabla_iter.setItem(i, n+1, item_e)

        self.graficar(tabla)

    # ═════════ GRAFICAR ═════════
    def graficar(self, tabla):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.set_facecolor("#0d1b4b")
        self.fig.patch.set_facecolor("#0a1440")

        errores = [t["error"] for t in tabla]
        iters   = list(range(len(tabla)))

        ax.semilogy(iters, errores, color="#4fc3f7", linewidth=2,
                    marker="o", markersize=4, label="Error")
        ax.axhline(errores[-1], color="#ffd580", linestyle="--",
                   linewidth=1, label=f"Error final: {errores[-1]:.2e}")

        ax.tick_params(colors="white", labelsize=9)
        for spine in ax.spines.values():
            spine.set_edgecolor("#445566")
        ax.set_xlabel("Iteración", color="white", fontsize=10)
        ax.set_ylabel("Error (escala log)", color="white", fontsize=10)
        ax.legend(facecolor="#0d1b4b", labelcolor="white", fontsize=9)
        ax.grid(True, linestyle="--", color="#1a2a5a", linewidth=0.5)
        ax.set_title("Convergencia de Gauss-Seidel", color="white", fontsize=11, pad=8)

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