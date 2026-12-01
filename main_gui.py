import sys
from PySide6.QtWidgets import QApplication
from views.gui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Agenda Telefónica")
    app.setStyle("Fusion")

    ventana = MainWindow()
    ventana.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
