from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton,
    QScrollArea, QFrame, QSizePolicy, QHBoxLayout
)
from PyQt5.QtGui import QFont, QPainter, QPixmap
from PyQt5.QtCore import Qt

# ─────────────────────────────────────────────────────────────
# CÁLCULO DE RAÍCES
# ─────────────────────────────────────────────────────────────
from .raices_ui.biseccion_ui       import BiseccionUI
from .raices_ui.newton_raphson_ui  import NewtonRaphsonUI
from .raices_ui.secante_ui         import SecanteUI

# ─────────────────────────────────────────────────────────────
# INTERPOLACIÓN Y AJUSTE
# ─────────────────────────────────────────────────────────────
from .interpolacion_ui.lagrange_ui import LagrangeUI
from .interpolacion_ui.newton_ui   import NewtonUI

# ─────────────────────────────────────────────────────────────
# DERIVACIÓN E INTEGRACIÓN
# ─────────────────────────────────────────────────────────────
from .derivacion_integracion_ui.puntomedio_ui import PuntoMedioUI
from .derivacion_integracion_ui.trapecio_ui   import TrapecioUI
from .derivacion_integracion_ui.simpson_ui    import SimpsonUI

# ─────────────────────────────────────────────────────────────
# SISTEMAS DE ECUACIONES
# ─────────────────────────────────────────────────────────────
from .sistema_ecuasiones_ui.gauss_seidel_ui import GaussSeidelUI

# ─────────────────────────────────────────────────────────────
# ECUACIONES DIFERENCIALES
# ─────────────────────────────────────────────────────────────
from .ecuaciones_diferenciales_ui.Euler_ui import EulerUI


class Menu(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Métodos Numéricos")
        self.resize(500, 750)
        self._bg = QPixmap("assets/fondo_1.png")

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        scroll.viewport().setStyleSheet("background: transparent;")

        contenido = QWidget()
        contenido.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(contenido)
        layout.setSpacing(10)
        layout.setContentsMargins(16, 16, 16, 16)

        titulo = QLabel("Métodos Numéricos")
        titulo.setFont(QFont("Arial", 28, QFont.Bold))
        titulo.setStyleSheet("color: white; background: transparent; margin-bottom: 10px;")
        layout.addWidget(titulo)

        modulos = [
            (
                "assets/icono_raices.png",
                "Cálculo de Raíces",
                ["Bisección", "Newton-Raphson", "Método de la Secante"]
            ),
            (
                "assets/icono_interpolacion.png",
                "Interpolación y Ajuste de Curvas",
                ["Lagrange", "Newton"]
            ),
            (
                "assets/icono_sistemas.png",
                "Sistemas de Ecuaciones",
                ["Gauss-Seidel"]
            ),
            (
                "assets/icono_integracion.png",
                "Derivación e Integración Numérica",
                ["Punto medio", "Trapezoidal", "Simpson"]
            ),
            (
                "assets/icono_diferenciales.png",
                "Ecuaciones diferenciales",
                ["Método de Euler"]  
            ),
        ]

        for ruta_icono, titulo_mod, opciones in modulos:
            layout.addWidget(ModuloWidget(ruta_icono, titulo_mod, opciones, self.accion))

        layout.addStretch()
        scroll.setWidget(contenido)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawPixmap(self.rect(), self._bg)
        super().paintEvent(event)

    def accion(self, nombre):
        ventanas = {
            # RAÍCES
            "Bisección":             lambda: self._abrir(BiseccionUI),
            "Newton-Raphson":        lambda: self._abrir(NewtonRaphsonUI),
            "Método de la Secante":  lambda: self._abrir(SecanteUI),
            # INTERPOLACIÓN
            "Lagrange":              lambda: self._abrir(LagrangeUI),
            "Newton":                lambda: self._abrir(NewtonUI),
            # SISTEMAS
            "Gauss-Seidel":          lambda: self._abrir(GaussSeidelUI),
            # INTEGRACIÓN
            "Punto medio":           lambda: self._abrir(PuntoMedioUI),
            "Trapezoidal":           lambda: self._abrir(TrapecioUI),
            "Simpson":               lambda: self._abrir(SimpsonUI),
            # ECUACIONES DIFERENCIALES
            "Método de Euler":       lambda: self._abrir(EulerUI),
        }

        if nombre in ventanas:
            ventanas[nombre]()
        else:
            print(f"'{nombre}' aún no implementado.")

    def _abrir(self, ClaseUI):
        self.ventana_actual = ClaseUI(volver_callback=self.show)
        self.ventana_actual.show()
        self.hide()


# =============================================================
# WIDGET DEL MÓDULO
# =============================================================
class ModuloWidget(QFrame):

    def __init__(self, ruta_icono, titulo, opciones, callback):
        super().__init__()
        self._expandido = True
        self._callback = callback

        self.setStyleSheet("""
            QFrame {
                background-color: rgba(15, 25, 60, 200);
                border-radius: 10px;
                border: 1px solid rgba(41, 121, 255, 80);
            }
        """)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(0)

        # Cabecera
        cabecera = QWidget()
        cabecera.setStyleSheet("""
            QWidget {
                background-color: rgba(25, 60, 120, 220);
                border-radius: 10px;
            }
        """)
        cabecera.setCursor(Qt.PointingHandCursor)

        cab_layout = QHBoxLayout(cabecera)
        cab_layout.setContentsMargins(12, 10, 12, 10)
        cab_layout.setSpacing(10)

        lbl_icono = QLabel()
        pixmap = QPixmap(ruta_icono)
        if not pixmap.isNull():
            pixmap = pixmap.scaled(24, 24, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            lbl_icono.setPixmap(pixmap)
        else:
            lbl_icono.setText("■")
            lbl_icono.setStyleSheet("color: #2979ff; font-size: 14px;")
        lbl_icono.setFixedSize(28, 28)
        lbl_icono.setAlignment(Qt.AlignCenter)
        lbl_icono.setStyleSheet("background: transparent; border: none;")
        cab_layout.addWidget(lbl_icono)

        lbl_titulo = QLabel(titulo)
        lbl_titulo.setFont(QFont("Arial", 12, QFont.Bold))
        lbl_titulo.setStyleSheet("background: transparent; border: none; color: white;")
        cab_layout.addWidget(lbl_titulo, stretch=1)

        self._flecha = QLabel("∨")
        self._flecha.setFont(QFont("Arial", 13))
        self._flecha.setStyleSheet("background: transparent; border: none; color: white;")
        cab_layout.addWidget(self._flecha)

        cabecera.mousePressEvent = lambda e: self._toggle()
        self._layout.addWidget(cabecera)

        # Items
        self._contenedor_items = QWidget()
        self._contenedor_items.setStyleSheet("background: transparent;")
        items_layout = QVBoxLayout(self._contenedor_items)
        items_layout.setContentsMargins(0, 2, 0, 2)
        items_layout.setSpacing(1)

        implementados = {
            "Bisección", "Newton-Raphson", "Método de la Secante",
            "Lagrange", "Newton",
            "Gauss-Seidel",
            "Punto medio", "Trapezoidal", "Simpson",
            "Método de Euler",
        }

        for opcion in opciones:
            listo = opcion in implementados
            btn = QPushButton("  •  " + opcion + ("" if listo else "  🔒"))
            btn.setFont(QFont("Arial", 9))
            btn.setCursor(Qt.PointingHandCursor if listo else Qt.ForbiddenCursor)
            btn.setEnabled(listo)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(15, 30, 70, 160);
                    color: %s;
                    text-align: left;
                    padding: 3px 10px;
                    border: none;
                    border-radius: 0px;
                }
                QPushButton:hover:enabled {
                    background-color: rgba(41, 121, 255, 200);
                    color: white;
                }
                QPushButton:pressed:enabled {
                    background-color: rgba(41, 121, 255, 255);
                }
                QPushButton:disabled {
                    color: rgba(150, 150, 180, 120);
                }
            """ % ("#ccd6f6" if listo else "rgba(150,150,180,120)"))
            btn.clicked.connect(lambda _, o=opcion: self._callback(o))
            items_layout.addWidget(btn)

        self._layout.addWidget(self._contenedor_items)

    def _toggle(self):
        self._expandido = not self._expandido
        self._contenedor_items.setVisible(self._expandido)
        self._flecha.setText("∨" if self._expandido else "›")