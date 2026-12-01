from PySide6.QtCore import Qt, QPoint, QSize
from PySide6.QtGui import QFont, QColor
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHeaderView,
    QTableWidget,
    QTableWidgetItem,
    QPushButton,
    QWidget,
    QHBoxLayout,
)

from views.gui.components.icons import icon_eye, icon_edit, icon_trash


class TablaContactos(QTableWidget):

    def __init__(self, on_editar_callback=None, on_eliminar_callback=None, on_ver_callback=None):
        super().__init__()

        self.on_editar_callback = on_editar_callback
        self.on_eliminar_callback = on_eliminar_callback
        self.on_ver_callback = on_ver_callback

        self.setObjectName("tablaContactos")
        self.setColumnCount(7)
        self.setHorizontalHeaderLabels(
            ["ID", "Nombre", "Apellidos", "Teléfono", "Email", "Dirección", "Acciones"]
        )

        # Comportamiento y apariencia moderna
        self.setAlternatingRowColors(True)
        self.setShowGrid(False)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.verticalHeader().setVisible(False)
        self.verticalHeader().setDefaultSectionSize(48)

        header = self.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        header.setHighlightSections(False)
        header.setStretchLastSection(False)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)
        self.setColumnWidth(1, 160)
        self.setColumnWidth(6, 124)

        self.setSortingEnabled(True)
        self.setColumnHidden(0, True)

        self.cellDoubleClicked.connect(self._on_doble_clic)

    def _on_doble_clic(self, row, col):
        if col == 6 or not self.on_ver_callback:
            return
        id_item = self.item(row, 0)
        if id_item and id_item.text():
            self.on_ver_callback(id_item.text())

    def _id_desde_boton(self, boton):
        pos = boton.parent().mapTo(self.viewport(), QPoint(0, 0))
        row = self.indexAt(pos).row()
        if row < 0:
            return None
        id_item = self.item(row, 0)
        if id_item:
            return id_item.text()
        return None

    def _formatear_direccion(self, direccion):
        """Formatea dirección de forma limpia, omitiendo campos vacíos."""
        if not direccion or not isinstance(direccion, dict):
            return ""

        partes = []

        if direccion.get("calle"):
            calle_num = f"{direccion['calle']} {direccion.get('numero') or ''}".strip()
            partes.append(calle_num)

        if direccion.get("piso"):
            partes.append(f"{direccion['piso']}")

        if direccion.get("puerta"):
            partes.append(f"Pta. {direccion['puerta']}")

        if direccion.get("escalera"):
            partes.append(f"Esc. {direccion['escalera']}")

        if direccion.get("cp"):
            partes.append(f"{direccion['cp']}")

        if direccion.get("provincia"):
            partes.append(f"{direccion['provincia']}")

        return ", ".join(partes)

    def _crear_item(self, texto, bold=False, muted_if_empty=True):
        valor = (texto or "").strip()
        es_vacio = not valor
        item = QTableWidgetItem("—" if (es_vacio and muted_if_empty) else valor)
        if bold and not es_vacio:
            font = QFont()
            font.setWeight(QFont.Weight.DemiBold)
            item.setFont(font)
            item.setForeground(QColor("#0F172A"))
        elif es_vacio and muted_if_empty:
            item.setForeground(QColor("#94A3B8"))
        return item

    def cargar_datos(self, contactos):
        sorting_activo = self.isSortingEnabled()
        if sorting_activo:
            self.setSortingEnabled(False)

        self.setRowCount(len(contactos))

        for fila, (id_contacto, datos) in enumerate(contactos.items()):
            datos = datos or {}
            direccion = datos.get("direccion") or {}
            direccion_formato = self._formatear_direccion(direccion)

            apellidos = " ".join(
                p for p in (datos.get("apellido_1"), datos.get("apellido_2")) if p
            ).strip()

            info_contactos = datos.get("info_contactos") or {}

            self.setItem(fila, 0, QTableWidgetItem(str(id_contacto)))
            self.setItem(fila, 1, self._crear_item(datos.get("nombre"), bold=True))
            self.setItem(fila, 2, self._crear_item(apellidos))
            self.setItem(fila, 3, self._crear_item(info_contactos.get("telefono_1")))
            self.setItem(fila, 4, self._crear_item(info_contactos.get("email")))
            self.setItem(fila, 5, self._crear_item(direccion_formato))

            widget_acciones = QWidget()
            widget_acciones.setStyleSheet("background-color: transparent;")
            layout_acciones = QHBoxLayout(widget_acciones)
            layout_acciones.setContentsMargins(6, 0, 6, 0)
            layout_acciones.setSpacing(6)
            layout_acciones.setAlignment(Qt.AlignmentFlag.AlignCenter)

            btn_ver = QPushButton()
            btn_ver.setObjectName("actionViewBtn")
            btn_ver.setIcon(icon_eye("#2563EB", 15))
            btn_ver.setIconSize(QSize(15, 15))
            btn_ver.setToolTip("Ver detalles")
            btn_ver.setCursor(Qt.CursorShape.PointingHandCursor)

            btn_editar = QPushButton()
            btn_editar.setObjectName("actionEditBtn")
            btn_editar.setIcon(icon_edit("#475569", 15))
            btn_editar.setIconSize(QSize(15, 15))
            btn_editar.setToolTip("Editar contacto")
            btn_editar.setCursor(Qt.CursorShape.PointingHandCursor)

            btn_eliminar = QPushButton()
            btn_eliminar.setObjectName("actionDeleteBtn")
            btn_eliminar.setIcon(icon_trash("#DC2626", 15))
            btn_eliminar.setIconSize(QSize(15, 15))
            btn_eliminar.setToolTip("Eliminar contacto")
            btn_eliminar.setCursor(Qt.CursorShape.PointingHandCursor)

            btn_ver.clicked.connect(
                lambda checked, b=btn_ver: self.on_ver_callback(self._id_desde_boton(b))
                if self.on_ver_callback else None
            )
            btn_editar.clicked.connect(
                lambda checked, b=btn_editar: self.on_editar_callback(self._id_desde_boton(b))
                if self.on_editar_callback else None
            )
            btn_eliminar.clicked.connect(
                lambda checked, b=btn_eliminar: self.on_eliminar_callback(self._id_desde_boton(b))
                if self.on_eliminar_callback else None
            )

            layout_acciones.addWidget(btn_ver)
            layout_acciones.addWidget(btn_editar)
            layout_acciones.addWidget(btn_eliminar)

            self.setCellWidget(fila, 6, widget_acciones)

        if sorting_activo:
            self.setSortingEnabled(True)
