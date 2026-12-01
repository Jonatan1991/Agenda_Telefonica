import sys
from pathlib import Path

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QFrame,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QMessageBox,
    QFileDialog,
    QStackedWidget,
)

from controllers.agenda_controller import AgendaController
from views.gui.components.toolbar import crear_menu_archivo
from views.gui.components.icons import (
    icon_plus,
    icon_upload,
    icon_download,
    icon_refresh,
    icon_contacts_book,
)
from views.gui.tabla_contactos import TablaContactos
from views.gui.contacto_dialog import ContactoDialog
from views.gui.contacto_ver_dialog import ContactoVerDialog
from views.gui.components.paginador import Paginador
from views.gui.components.buscador import Buscador


def _ruta_recurso(*partes):
    """Resuelve rutas de recursos tanto en desarrollo como en PyInstaller."""
    if hasattr(sys, "_MEIPASS"):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).resolve().parents[2]
    return base.joinpath(*partes)


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.controller = AgendaController()
        self._contactos = {}
        self._contactos_filtrados = {}

        self.setWindowTitle("Agenda Telefónica")
        self.resize(1240, 780)
        self.setMinimumSize(960, 620)

        # Cargar icono de la aplicación
        ruta_icono = _ruta_recurso("agendaIcon.png")
        if ruta_icono.exists():
            self.setWindowIcon(QIcon(str(ruta_icono)))

        self._cargar_estilos()
        self._crear_interfaz()
        self.cargar_contactos()

    def _crear_interfaz(self):
        contenedor = QWidget()
        layout_raiz = QVBoxLayout(contenedor)
        layout_raiz.setContentsMargins(0, 0, 0, 0)
        layout_raiz.setSpacing(0)

        # 1. HEADER SUPERIOR
        header = self._crear_header()
        layout_raiz.addWidget(header)

        # 2. CONTENIDO PRINCIPAL (con margen sobre fondo slate)
        cuerpo = QWidget()
        layout_cuerpo = QVBoxLayout(cuerpo)
        layout_cuerpo.setContentsMargins(24, 20, 24, 20)
        layout_cuerpo.setSpacing(16)

        # TARJETA PRINCIPAL
        card = QFrame()
        card.setObjectName("mainCard")
        layout_card = QVBoxLayout(card)
        layout_card.setContentsMargins(20, 18, 20, 16)
        layout_card.setSpacing(14)

        # Fila de búsqueda + ayuda rápida
        fila_busqueda = QHBoxLayout()
        fila_busqueda.setSpacing(12)

        self.buscador = Buscador(on_change_callback=self._aplicar_filtro)
        self.lbl_hint = QLabel("Doble clic en una fila para ver el detalle completo")
        self.lbl_hint.setObjectName("mutedText")

        fila_busqueda.addWidget(self.buscador, 1)
        fila_busqueda.addWidget(self.lbl_hint)
        layout_card.addLayout(fila_busqueda)

        # Área central: Tabla vs Estado Vacío
        self.stack_contenido = QStackedWidget()

        self.tabla = TablaContactos(
            on_editar_callback=self.editar_contacto_por_id,
            on_eliminar_callback=self.eliminar_contacto_por_id,
            on_ver_callback=self.ver_contacto_por_id,
        )
        self.empty_state = self._crear_empty_state()

        self.stack_contenido.addWidget(self.tabla)
        self.stack_contenido.addWidget(self.empty_state)
        layout_card.addWidget(self.stack_contenido, 1)

        # Línea separadora + Paginador
        divisor = QFrame()
        divisor.setObjectName("dividerLine")
        layout_card.addWidget(divisor)

        self.paginador = Paginador(on_change_callback=self._refrescar_tabla_paginada)
        layout_card.addWidget(self.paginador)

        layout_cuerpo.addWidget(card, 1)
        layout_raiz.addWidget(cuerpo, 1)

        self.setCentralWidget(contenedor)

    def _crear_header(self):
        header = QFrame()
        header.setObjectName("headerBar")
        layout = QHBoxLayout(header)
        layout.setContentsMargins(24, 14, 24, 14)
        layout.setSpacing(14)

        # Badge de logo
        logo_badge = QFrame()
        logo_badge.setObjectName("appLogoBadge")
        logo_badge.setFixedSize(44, 44)
        logo_layout = QVBoxLayout(logo_badge)
        logo_layout.setContentsMargins(0, 0, 0, 0)
        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_label.setPixmap(icon_contacts_book("#2563EB", 24))
        logo_layout.addWidget(logo_label)

        # Título + Subtítulo + Badge contador
        titulo_box = QVBoxLayout()
        titulo_box.setSpacing(2)

        fila_titulo = QHBoxLayout()
        fila_titulo.setSpacing(10)

        lbl_titulo = QLabel("Agenda Telefónica")
        lbl_titulo.setObjectName("appTitle")

        self.lbl_badge_count = QLabel("0 contactos")
        self.lbl_badge_count.setObjectName("badgeCount")

        fila_titulo.addWidget(lbl_titulo)
        fila_titulo.addWidget(self.lbl_badge_count)
        fila_titulo.addStretch(1)

        lbl_subtitulo = QLabel("Directorio centralizado de contactos, teléfonos y direcciones")
        lbl_subtitulo.setObjectName("appSubtitle")

        titulo_box.addLayout(fila_titulo)
        titulo_box.addWidget(lbl_subtitulo)

        # Botones de acción en header
        self.btn_refrescar = QPushButton("Actualizar")
        self.btn_refrescar.setObjectName("secondaryBtn")
        self.btn_refrescar.setIcon(icon_refresh("#334155", 15))
        self.btn_refrescar.setIconSize(QSize(15, 15))
        self.btn_refrescar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_refrescar.clicked.connect(self.cargar_contactos)

        self.btn_importar = QPushButton("Importar")
        self.btn_importar.setObjectName("excelBtn")
        self.btn_importar.setToolTip("Importar contactos desde Excel (.xlsx) o CSV (.csv)")
        self.btn_importar.setIcon(icon_upload("#047857", 15))
        self.btn_importar.setIconSize(QSize(15, 15))
        self.btn_importar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_importar.clicked.connect(self.importar_excel)

        self.btn_exportar = QPushButton("Exportar")
        self.btn_exportar.setObjectName("secondaryBtn")
        self.btn_exportar.setToolTip("Exportar contactos a Excel (.xlsx) o CSV (.csv)")
        self.btn_exportar.setIcon(icon_download("#334155", 15))
        self.btn_exportar.setIconSize(QSize(15, 15))
        self.btn_exportar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_exportar.clicked.connect(self.exportar_contactos)

        self.btn_agregar = QPushButton("Nuevo contacto")
        self.btn_agregar.setObjectName("primaryBtn")
        self.btn_agregar.setIcon(icon_plus("#FFFFFF", 15))
        self.btn_agregar.setIconSize(QSize(15, 15))
        self.btn_agregar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_agregar.clicked.connect(self.abrir_formulario)

        self.btn_menu = crear_menu_archivo(self)

        layout.addWidget(logo_badge)
        layout.addLayout(titulo_box)
        layout.addStretch(1)
        layout.addWidget(self.btn_refrescar)
        layout.addWidget(self.btn_importar)
        layout.addWidget(self.btn_exportar)
        layout.addWidget(self.btn_agregar)
        layout.addWidget(self.btn_menu)

        return header

    def _crear_empty_state(self):
        frame = QFrame()
        frame.setObjectName("emptyState")
        layout = QVBoxLayout(frame)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(10)
        layout.setContentsMargins(32, 48, 32, 48)

        icono = QLabel()
        icono.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icono.setPixmap(icon_contacts_book("#94A3B8", 48))

        self.lbl_empty_title = QLabel("Tu agenda está vacía")
        self.lbl_empty_title.setObjectName("emptyTitle")
        self.lbl_empty_title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.lbl_empty_subtitle = QLabel(
            "Añade tu primer contacto manualmente o importa un listado desde Excel o CSV."
        )
        self.lbl_empty_subtitle.setObjectName("emptySubtitle")
        self.lbl_empty_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_empty_subtitle.setWordWrap(True)

        botones = QHBoxLayout()
        botones.setAlignment(Qt.AlignmentFlag.AlignCenter)
        botones.setSpacing(10)

        self.btn_empty_action = QPushButton("Añadir primer contacto")
        self.btn_empty_action.setObjectName("primaryBtn")
        self.btn_empty_action.setIcon(icon_plus("#FFFFFF", 15))
        self.btn_empty_action.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_empty_action.clicked.connect(self._accion_empty_state)

        self.btn_empty_import = QPushButton("Importar Excel / CSV")
        self.btn_empty_import.setObjectName("excelBtn")
        self.btn_empty_import.setIcon(icon_upload("#047857", 15))
        self.btn_empty_import.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_empty_import.clicked.connect(self.importar_excel)

        botones.addWidget(self.btn_empty_action)
        botones.addWidget(self.btn_empty_import)

        layout.addWidget(icono)
        layout.addWidget(self.lbl_empty_title)
        layout.addWidget(self.lbl_empty_subtitle)
        layout.addSpacing(8)
        layout.addLayout(botones)

        return frame

    def _accion_empty_state(self):
        if self.buscador.get_text().strip():
            self.buscador.limpiar()
        else:
            self.abrir_formulario()

    def _cargar_estilos(self):
        ruta = _ruta_recurso("style", "app.qss")
        try:
            css = ruta.read_text(encoding="utf-8")
            app = QApplication.instance()
            if app is not None:
                app.setStyleSheet(css)
            else:
                self.setStyleSheet(css)
        except FileNotFoundError:
            pass

    def cargar_contactos(self):
        contactos = self.controller.obtener_contactos()
        self._contactos = contactos or {}
        total = len(self._contactos)
        etiqueta = "1 contacto" if total == 1 else f"{total} contactos"
        self.lbl_badge_count.setText(etiqueta)
        if hasattr(self, "btn_exportar"):
            self.btn_exportar.setEnabled(total > 0)
        self._aplicar_filtro(self.buscador.get_text() if hasattr(self, "buscador") else "")

    def abrir_formulario(self):
        dialogo = ContactoDialog(self.controller, parent=self)
        if dialogo.exec():
            self.cargar_contactos()

    def _refrescar_tabla_paginada(self, *_):
        contactos = getattr(self, "_contactos_filtrados", {})
        if not contactos:
            self.tabla.cargar_datos({})
            if self._contactos and self.buscador.get_text().strip():
                self.lbl_empty_title.setText("No se encontraron coincidencias")
                self.lbl_empty_subtitle.setText(
                    f'No hay contactos que coincidan con "{self.buscador.get_text().strip()}".'
                )
                self.btn_empty_action.setText("Limpiar búsqueda")
                self.btn_empty_action.setIcon(QIcon())
                self.btn_empty_import.setVisible(False)
            else:
                self.lbl_empty_title.setText("Tu agenda está vacía")
                self.lbl_empty_subtitle.setText(
                    "Añade tu primer contacto manualmente o importa un listado desde Excel."
                )
                self.btn_empty_action.setText("Añadir primer contacto")
                self.btn_empty_action.setIcon(icon_plus("#FFFFFF", 15))
                self.btn_empty_import.setVisible(True)
            self.stack_contenido.setCurrentWidget(self.empty_state)
        else:
            self.tabla.cargar_datos(self._paginar_contactos(contactos))
            self.stack_contenido.setCurrentWidget(self.tabla)

    def _paginar_contactos(self, contactos):
        pagina = self.paginador.get_current_page()
        tamano = self.paginador.get_page_size()
        items = list(contactos.items())
        inicio = (pagina - 1) * tamano
        fin = inicio + tamano
        return dict(items[inicio:fin])

    def _aplicar_filtro(self, texto):
        contactos = getattr(self, "_contactos", {})
        texto = (texto or "").strip().lower()
        if not texto:
            self._contactos_filtrados = contactos
        else:
            filtrados = {}
            for id_contacto, datos in contactos.items():
                if self._contacto_contiene_texto(datos, texto):
                    filtrados[id_contacto] = datos
            self._contactos_filtrados = filtrados

        self.paginador.set_total_items(len(self._contactos_filtrados))
        self.paginador.set_current_page(1)
        self._refrescar_tabla_paginada()

    def _contacto_contiene_texto(self, contacto, texto):
        if not contacto:
            return False

        def _flatten(valor):
            if valor is None:
                return ""
            if isinstance(valor, dict):
                return " ".join(_flatten(v) for v in valor.values())
            if isinstance(valor, (list, tuple, set)):
                return " ".join(_flatten(v) for v in valor)
            return str(valor)

        contenido = _flatten(contacto).lower()
        return texto in contenido

    def editar_contacto_por_id(self, id_contacto):
        if not id_contacto:
            return
        contactos = self.controller.obtener_contactos()
        contacto = contactos.get(id_contacto)
        if not contacto:
            return
        contacto = contacto.copy()
        contacto["id"] = id_contacto
        dialogo = ContactoDialog(self.controller, contacto, parent=self)
        if dialogo.exec():
            self.cargar_contactos()

    def eliminar_contacto_por_id(self, id_contacto):
        if not id_contacto:
            return
        contactos = self.controller.obtener_contactos()
        contacto = contactos.get(id_contacto) or {}
        nombre_completo = " ".join(
            p for p in (
                contacto.get("nombre"),
                contacto.get("apellido_1"),
                contacto.get("apellido_2"),
            ) if p
        ).strip() or "este contacto"

        confirmacion = QMessageBox.question(
            self,
            "Eliminar contacto",
            f"¿Seguro que quieres eliminar a {nombre_completo}?\nEsta acción no se puede deshacer.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if confirmacion == QMessageBox.StandardButton.Yes:
            self.controller.eliminar_contacto(id_contacto)
            self.cargar_contactos()

    def ver_contacto_por_id(self, id_contacto):
        if not id_contacto:
            return
        contactos = self.controller.obtener_contactos()
        contacto = contactos.get(id_contacto)
        if not contacto:
            return
        contacto = contacto.copy()
        contacto["id"] = id_contacto
        dialogo = ContactoVerDialog(
            contacto,
            parent=self,
            on_editar_callback=lambda: self.editar_contacto_por_id(id_contacto),
        )
        dialogo.exec()

    def importar_excel(self):
        """Importa contactos desde un archivo Excel (.xlsx) o CSV (.csv) con limpieza automática."""
        ruta_archivo, _ = QFileDialog.getOpenFileName(
            self,
            "Seleccionar archivo Excel o CSV",
            "",
            "Excel y CSV (*.xlsx *.csv);;Archivos Excel (*.xlsx);;Archivos CSV (*.csv);;Todos los archivos (*.*)",
        )

        if not ruta_archivo:
            return

        try:
            resultado = self.controller.importar_contactos_excel(ruta_archivo)
            stats = resultado.get("estadisticas") or {}
            duplicados = stats.get("duplicados") or []
            omitidas = stats.get("omitidas", 0)

            mensaje = "Importación completada:\n\n"
            mensaje += f"Contactos importados: {resultado['contactos_importados']}\n"
            if omitidas:
                mensaje += f"Filas omitidas (cabeceras/vacías): {omitidas}\n"
            if duplicados:
                mensaje += f"Posibles duplicados detectados: {len(duplicados)}\n"
            mensaje += f"Errores de importación: {len(resultado['errores_importacion'])}\n"
            mensaje += f"Errores de agregado: {len(resultado['errores_agregado'])}\n"

            if duplicados:
                mensaje += "\nAlgunos duplicados detectados:\n" + "\n".join(duplicados[:5])
                if len(duplicados) > 5:
                    mensaje += f"\n... y {len(duplicados) - 5} más"

            if resultado["errores_importacion"]:
                mensaje += "\nErrores de importación:\n" + "\n".join(resultado["errores_importacion"][:5])
                if len(resultado["errores_importacion"]) > 5:
                    mensaje += "\n..."

            if resultado["errores_agregado"]:
                mensaje += "\nErrores de agregado:\n" + "\n".join(resultado["errores_agregado"][:5])
                if len(resultado["errores_agregado"]) > 5:
                    mensaje += "\n..."

            QMessageBox.information(self, "Resultado de Importación", mensaje)
            self.cargar_contactos()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error durante la importación: {str(e)}")

    def exportar_contactos(self):
        """Exporta los contactos de la agenda (todos o los filtrados) a Excel (.xlsx) o CSV (.csv)."""
        if not self._contactos:
            QMessageBox.information(
                self,
                "Sin contactos",
                "No hay contactos en la agenda para exportar.",
            )
            return

        contactos_a_exportar = self._contactos
        texto_filtro = self.buscador.get_text().strip() if hasattr(self, "buscador") else ""
        if texto_filtro and len(self._contactos_filtrados) < len(self._contactos):
            box = QMessageBox(self)
            box.setWindowTitle("Exportar contactos")
            box.setText(
                f"Tienes una búsqueda activa con {len(self._contactos_filtrados)} de {len(self._contactos)} contactos.\n"
                "¿Qué contactos quieres exportar?"
            )
            btn_filtrados = box.addButton(
                f"Solo filtrados ({len(self._contactos_filtrados)})",
                QMessageBox.ButtonRole.AcceptRole,
            )
            btn_todos = box.addButton(
                f"Todos ({len(self._contactos)})",
                QMessageBox.ButtonRole.ActionRole,
            )
            btn_cancelar = box.addButton("Cancelar", QMessageBox.ButtonRole.RejectRole)
            box.exec()

            clic = box.clickedButton()
            if clic == btn_cancelar:
                return
            if clic == btn_filtrados:
                contactos_a_exportar = self._contactos_filtrados
            elif clic == btn_todos:
                contactos_a_exportar = self._contactos

        ruta_archivo, filtro_sel = QFileDialog.getSaveFileName(
            self,
            "Exportar contactos",
            "agenda_contactos.xlsx",
            "Archivo Excel (*.xlsx);;Archivo CSV (*.csv)",
        )

        if not ruta_archivo:
            return

        # Asegurar extensión acorde al filtro si el usuario no la escribió
        if not ruta_archivo.lower().endswith((".xlsx", ".csv")):
            ruta_archivo += ".csv" if "CSV" in filtro_sel else ".xlsx"

        try:
            total = self.controller.exportar_contactos(ruta_archivo, contactos_a_exportar)
            QMessageBox.information(
                self,
                "Exportación completada",
                f"Se han exportado {total} contactos correctamente en:\n{ruta_archivo}",
            )
        except Exception as e:
            QMessageBox.critical(self, "Error al exportar", f"No se pudo exportar el archivo:\n{str(e)}")
