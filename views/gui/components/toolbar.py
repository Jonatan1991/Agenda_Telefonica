from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QToolBar, QMenu, QToolButton

from views.gui.components.icons import icon_plus, icon_upload, icon_download, icon_refresh, icon_menu


def crear_menu_archivo(parent):
    """Crea un botón de menú moderno para integrarlo en el encabezado."""
    menu_acciones = QMenu("Archivo", parent)

    accion_agregar = QAction(icon_plus("#2563EB", 15), "Nuevo contacto", parent)
    accion_importar = QAction(icon_upload("#047857", 15), "Importar Excel / CSV", parent)
    accion_exportar = QAction(icon_download("#334155", 15), "Exportar Excel / CSV", parent)
    accion_refrescar = QAction(icon_refresh("#334155", 15), "Actualizar lista", parent)
    accion_salir = QAction("Salir", parent)

    accion_agregar.triggered.connect(parent.abrir_formulario)
    accion_importar.triggered.connect(parent.importar_excel)
    accion_exportar.triggered.connect(parent.exportar_contactos)
    accion_refrescar.triggered.connect(parent.cargar_contactos)
    accion_salir.triggered.connect(parent.close)

    menu_acciones.addAction(accion_agregar)
    menu_acciones.addAction(accion_importar)
    menu_acciones.addAction(accion_exportar)
    menu_acciones.addAction(accion_refrescar)
    menu_acciones.addSeparator()
    menu_acciones.addAction(accion_salir)

    boton_menu = QToolButton(parent)
    boton_menu.setObjectName("menuButton")
    boton_menu.setIcon(icon_menu("#334155", 16))
    boton_menu.setToolTip("Opciones de archivo")
    boton_menu.setCursor(Qt.CursorShape.PointingHandCursor)
    boton_menu.setMenu(menu_acciones)
    boton_menu.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)

    return boton_menu


def crear_toolbar(parent):
    """Conservado por compatibilidad si se requiere una barra clásica."""
    toolbar = QToolBar("Acciones", parent)
    toolbar.setMovable(False)
    parent.addToolBar(toolbar)
    toolbar.addWidget(crear_menu_archivo(parent))
    return toolbar
