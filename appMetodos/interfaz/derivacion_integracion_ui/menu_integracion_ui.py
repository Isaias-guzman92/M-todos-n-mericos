from PyQt5.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

# IMPORTA TUS UI
from interfaz.derivacion_integracion_ui.puntomedio_ui import PuntoMedioUI
from interfaz.derivacion_integracion_ui.simpson_ui import SimpsonUI
from interfaz.derivacion_integracion_ui.trapecio_ui import TrapecioUI


class IntegralMenuUI(QWidget):

    def __init__(self, volver_callback=None):
        super().__init__()
        self._volver = volver_callback

        self.setWindowTitle("Derivación e Integración")
        self.resize(500, 400)

        layout = QVBoxLayout(self)

        titulo = QLabel("Métodos de Integración")
        titulo.setFont(QFont("Arial", 16, QFont.Bold))
        titulo.setAlignment(Qt.AlignCenter)
        layout.addWidget(titulo)

        # 🔹 BOTONES
        btn_puntomedio = QPushButton("Método de Punto Medio")
        btn_simpson = QPushButton("Método de Simpson")
        btn_trapecio = QPushButton("Método de Trapecio")
        btn_back = QPushButton("← Volver")

        # 🔹 CONEXIONES
        btn_puntomedio.clicked.connect(self.abrir_puntomedio)
        btn_simpson.clicked.connect(self.abrir_simpson)
        btn_trapecio.clicked.connect(self.abrir_trapecio)
        btn_back.clicked.connect(self.volver)

        # 🔹 AGREGAR AL LAYOUT
        layout.addWidget(btn_puntomedio)
        layout.addWidget(btn_simpson)
        layout.addWidget(btn_trapecio)
        layout.addWidget(btn_back)

    #  ABRIR PUNTO MEDIO
    def abrir_puntomedio(self):
        self.ventana = PuntoMedioUI(volver_callback=self.show)
        self.ventana.show()
        self.hide()

    #  ABRIR SIMPSON
    def abrir_simpson(self):
        self.ventana = SimpsonUI(volver_callback=self.show)
        self.ventana.show()
        self.hide()

    #  ABRIR TRAPECIO
    def abrir_trapecio(self):
        self.ventana = TrapecioUI(volver_callback=self.show)
        self.ventana.show()
        self.hide()

    # 🔙 VOLVER
    def volver(self):
        if self._volver:
            self._volver()
        self.close()