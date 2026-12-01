from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
)
from views.gui.components.icons import icon_search


class Buscador(QWidget):

    def __init__(self, on_change_callback=None, placeholder="Buscar por nombre, teléfono, email o dirección..."):
        super().__init__()
        self._on_change_callback = on_change_callback
        self._crear_interfaz(placeholder)

    def _crear_interfaz(self, placeholder):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self.txt_buscar = QLineEdit()
        self.txt_buscar.setObjectName("searchInput")
        self.txt_buscar.setPlaceholderText(placeholder)
        self.txt_buscar.addAction(
            icon_search("#64748B", 16),
            QLineEdit.ActionPosition.LeadingPosition
        )

        self.btn_limpiar = QPushButton("Limpiar")
        self.btn_limpiar.setObjectName("ghostBtn")
        self.btn_limpiar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_limpiar.setVisible(False)
        self.btn_limpiar.clicked.connect(self.limpiar)

        self.txt_buscar.textChanged.connect(self._emitir_cambio)

        layout.addWidget(self.txt_buscar, 1)
        layout.addWidget(self.btn_limpiar)

    def _emitir_cambio(self):
        texto = self.txt_buscar.text()
        self.btn_limpiar.setVisible(bool(texto.strip()))
        if self._on_change_callback:
            self._on_change_callback(texto)

    def set_text(self, text):
        self.txt_buscar.setText(text)

    def get_text(self):
        return self.txt_buscar.text()

    def limpiar(self):
        self.txt_buscar.clear()
