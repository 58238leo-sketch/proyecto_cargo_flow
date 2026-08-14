import sys
from PyQt5.QtWidgets import QApplication
from load.load_interfaz import LoadInterfaz



if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LoadInterfaz()
    window.show()
    sys.exit(app.exec_())

