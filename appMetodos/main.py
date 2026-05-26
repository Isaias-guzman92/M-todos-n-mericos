import sys
from PyQt5.QtWidgets import QApplication
from interfaz.menu import Menu

if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = Menu()
    ventana.show()
    sys.exit(app.exec_())