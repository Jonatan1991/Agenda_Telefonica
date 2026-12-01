from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QMessageBox,
    QTextEdit,
    QScrollArea,
    QWidget,
)

from models.contacto_models import Contacto
from models.direccion_models import Direccion
from models.contacto_info_models import InfoContactos


class ContactoDialog(QDialog):

    def __init__(self, controller, contacto=None, parent=None):
        super().__init__(parent)

        self.controller = controller
        self.contacto = contacto

        es_edicion = bool(contacto)
        self.setWindowTitle("Editar contacto" if es_edicion else "Nuevo contacto")
        self.resize(680, 680)
        self.setMinimumSize(540, 500)

        self._crear_interfaz(es_edicion)

        if contacto:
            self._cargar_datos()

    def _crear_seccion(self, titulo):
        card = QFrame()
        card.setObjectName("sectionCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        lbl = QLabel(titulo)
        lbl.setObjectName("sectionTitle")
        layout.addWidget(lbl)

        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(10)
        layout.addLayout(grid)

        return card, grid

    def _campo(self, etiqueta, widget):
        contenedor = QWidget()
        contenedor.setStyleSheet("background-color: transparent;")
        box = QVBoxLayout(contenedor)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(4)

        lbl = QLabel(etiqueta)
        lbl.setObjectName("fieldLabel")
        box.addWidget(lbl)
        box.addWidget(widget)
        return contenedor

    def _crear_interfaz(self, es_edicion):
        layout_raiz = QVBoxLayout(self)
        layout_raiz.setContentsMargins(0, 0, 0, 0)
        layout_raiz.setSpacing(0)

        # HEADER
        header = QFrame()
        header.setObjectName("dialogHeader")
        h_layout = QVBoxLayout(header)
        h_layout.setContentsMargins(22, 16, 22, 14)
        h_layout.setSpacing(2)

        lbl_titulo = QLabel("Editar contacto" if es_edicion else "Nuevo contacto")
        lbl_titulo.setObjectName("dialogTitle")
        lbl_sub = QLabel(
            "Modifica la información del contacto y guarda los cambios."
            if es_edicion
            else "Completa los datos personales, medios de contacto y dirección."
        )
        lbl_sub.setObjectName("dialogSubtitle")
        h_layout.addWidget(lbl_titulo)
        h_layout.addWidget(lbl_sub)
        layout_raiz.addWidget(header)

        # CUERPO CON SCROLL
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        contenido = QWidget()
        contenido.setObjectName("scrollCanvas")
        c_layout = QVBoxLayout(contenido)
        c_layout.setContentsMargins(22, 18, 22, 18)
        c_layout.setSpacing(14)

        # --- Inputs ---
        self.input_nombre = QLineEdit()
        self.input_nombre.setPlaceholderText("Ej: Laura")
        self.input_apellido_1 = QLineEdit()
        self.input_apellido_1.setPlaceholderText("Ej: Gómez")
        self.input_apellido_2 = QLineEdit()
        self.input_apellido_2.setPlaceholderText("Ej: Ruiz")

        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("correo@ejemplo.com")

        self.input_telefono_1 = QLineEdit()
        self.input_telefono_1.setPlaceholderText("Ej: +34 612 345 678")
        self.input_nota_1 = QTextEdit()
        self.input_nota_1.setPlaceholderText("Ej: Móvil personal")
        self.input_nota_1.setFixedHeight(38)
        self.input_nota_1.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.input_nota_1.document().setDocumentMargin(2)

        self.input_telefono_2 = QLineEdit()
        self.input_telefono_2.setPlaceholderText("Opcional")
        self.input_nota_2 = QTextEdit()
        self.input_nota_2.setPlaceholderText("Nota teléfono 2")
        self.input_nota_2.setFixedHeight(38)
        self.input_nota_2.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.input_nota_2.document().setDocumentMargin(2)

        self.input_telefono_3 = QLineEdit()
        self.input_telefono_3.setPlaceholderText("Opcional")
        self.input_nota_3 = QTextEdit()
        self.input_nota_3.setPlaceholderText("Nota teléfono 3")
        self.input_nota_3.setFixedHeight(38)
        self.input_nota_3.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.input_nota_3.document().setDocumentMargin(2)

        self.input_telefono_4 = QLineEdit()
        self.input_telefono_4.setPlaceholderText("Opcional")
        self.input_nota_4 = QTextEdit()
        self.input_nota_4.setPlaceholderText("Nota teléfono 4")
        self.input_nota_4.setFixedHeight(38)
        self.input_nota_4.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.input_nota_4.document().setDocumentMargin(2)

        self.input_auxiliar = QLineEdit()
        self.input_auxiliar.setPlaceholderText("Referencia, empresa o etiqueta")
        self.input_observaciones = QTextEdit()
        self.input_observaciones.setPlaceholderText("Anotaciones adicionales sobre este contacto...")
        self.input_observaciones.setFixedHeight(78)

        self.input_calle = QLineEdit()
        self.input_calle.setPlaceholderText("Ej: Calle Gran Vía")
        self.input_numero = QLineEdit()
        self.input_numero.setPlaceholderText("Ej: 24")
        self.input_piso = QLineEdit()
        self.input_piso.setPlaceholderText("Ej: 3º")
        self.input_puerta = QLineEdit()
        self.input_puerta.setPlaceholderText("Ej: B")
        self.input_escalera = QLineEdit()
        self.input_escalera.setPlaceholderText("Ej: Izq.")
        self.input_cp = QLineEdit()
        self.input_cp.setPlaceholderText("Ej: 28013")
        self.input_provincia = QLineEdit()
        self.input_provincia.setPlaceholderText("Ej: Madrid")

        # SECCIÓN 1: Datos personales
        sec_personal, grid_p = self._crear_seccion("DATOS PERSONALES")
        grid_p.addWidget(self._campo("Nombre *", self.input_nombre), 0, 0)
        grid_p.addWidget(self._campo("Primer apellido *", self.input_apellido_1), 0, 1)
        grid_p.addWidget(self._campo("Segundo apellido *", self.input_apellido_2), 0, 2)
        c_layout.addWidget(sec_personal)

        # SECCIÓN 2: Información de contacto
        sec_contacto, grid_c = self._crear_seccion("TELÉFONOS Y CONTACTO")
        grid_c.addWidget(self._campo("Correo electrónico", self.input_email), 0, 0, 1, 2)
        grid_c.addWidget(self._campo("Teléfono 1", self.input_telefono_1), 1, 0)
        grid_c.addWidget(self._campo("Nota 1", self.input_nota_1), 1, 1)
        grid_c.addWidget(self._campo("Teléfono 2", self.input_telefono_2), 2, 0)
        grid_c.addWidget(self._campo("Nota 2", self.input_nota_2), 2, 1)
        grid_c.addWidget(self._campo("Teléfono 3", self.input_telefono_3), 3, 0)
        grid_c.addWidget(self._campo("Nota 3", self.input_nota_3), 3, 1)
        grid_c.addWidget(self._campo("Teléfono 4", self.input_telefono_4), 4, 0)
        grid_c.addWidget(self._campo("Nota 4", self.input_nota_4), 4, 1)
        grid_c.addWidget(self._campo("Auxiliar", self.input_auxiliar), 5, 0, 1, 2)
        grid_c.addWidget(self._campo("Observaciones", self.input_observaciones), 6, 0, 1, 2)
        c_layout.addWidget(sec_contacto)

        # SECCIÓN 3: Dirección
        sec_dir, grid_d = self._crear_seccion("DIRECCIÓN")
        grid_d.addWidget(self._campo("Calle / Vía", self.input_calle), 0, 0, 1, 2)
        grid_d.addWidget(self._campo("Número", self.input_numero), 0, 2)
        grid_d.addWidget(self._campo("Piso", self.input_piso), 1, 0)
        grid_d.addWidget(self._campo("Puerta", self.input_puerta), 1, 1)
        grid_d.addWidget(self._campo("Escalera", self.input_escalera), 1, 2)
        grid_d.addWidget(self._campo("Código Postal", self.input_cp), 2, 0)
        grid_d.addWidget(self._campo("Provincia / Población", self.input_provincia), 2, 1, 1, 2)
        c_layout.addWidget(sec_dir)

        c_layout.addStretch(1)
        scroll.setWidget(contenido)
        layout_raiz.addWidget(scroll, 1)

        # FOOTER FIJO
        footer = QFrame()
        footer.setObjectName("dialogFooter")
        f_layout = QHBoxLayout(footer)
        f_layout.setContentsMargins(22, 12, 22, 12)
        f_layout.setSpacing(10)

        lbl_req = QLabel("* Campos obligatorios")
        lbl_req.setObjectName("mutedText")

        self.btn_cancelar = QPushButton("Cancelar")
        self.btn_cancelar.setObjectName("secondaryBtn")
        self.btn_cancelar.setCursor(Qt.CursorShape.PointingHandCursor)

        self.btn_guardar = QPushButton("Guardar cambios" if es_edicion else "Guardar contacto")
        self.btn_guardar.setObjectName("primaryBtn")
        self.btn_guardar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_guardar.setDefault(True)

        f_layout.addWidget(lbl_req)
        f_layout.addStretch(1)
        f_layout.addWidget(self.btn_cancelar)
        f_layout.addWidget(self.btn_guardar)

        layout_raiz.addWidget(footer)

        # EVENTOS
        self.btn_guardar.clicked.connect(self.guardar)
        self.btn_cancelar.clicked.connect(self.reject)

    def guardar(self):
        nombre = self.input_nombre.text()
        apellido_1 = self.input_apellido_1.text()
        apellido_2 = self.input_apellido_2.text()

        info_contacto = InfoContactos(
            email=self.input_email.text().strip(),
            telefono_1=self.input_telefono_1.text().strip(),
            nota_1=self.input_nota_1.toPlainText().strip(),
            telefono_2=self.input_telefono_2.text().strip(),
            nota_2=self.input_nota_2.toPlainText().strip(),
            telefono_3=self.input_telefono_3.text().strip(),
            nota_3=self.input_nota_3.toPlainText().strip(),
            telefono_4=self.input_telefono_4.text().strip(),
            nota_4=self.input_nota_4.toPlainText().strip(),
            auxiliar=self.input_auxiliar.text().strip(),
            observaciones=self.input_observaciones.toPlainText().strip(),
        )

        direccion = Direccion(
            calle=self.input_calle.text(),
            numero=self.input_numero.text().strip(),
            piso=self.input_piso.text().strip(),
            puerta=self.input_puerta.text().strip(),
            escalera=self.input_escalera.text().strip(),
            cp=self.input_cp.text().strip(),
            provincia=self.input_provincia.text(),
        )

        try:
            contacto_obj = Contacto(
                nombre=nombre,
                apellido_1=apellido_1,
                apellido_2=apellido_2,
                direccion=direccion,
                info_contactos=info_contacto,
            )

            if self.contacto:
                self.controller.editar_contacto(
                    self.contacto["id"],
                    contacto_obj,
                )
            else:
                self.controller.agregar_contacto(contacto_obj)

            self.accept()

        except ValueError as error:
            QMessageBox.critical(self, "Datos no válidos", str(error))

    def _cargar_datos(self):
        self.input_nombre.setText(self.contacto.get("nombre") or "")
        self.input_apellido_1.setText(self.contacto.get("apellido_1") or "")
        self.input_apellido_2.setText(self.contacto.get("apellido_2") or "")

        info_contactos = self.contacto.get("info_contactos") or {}
        self.input_email.setText(info_contactos.get("email") or "")
        self.input_telefono_1.setText(info_contactos.get("telefono_1") or "")
        self.input_nota_1.setPlainText(info_contactos.get("nota_1") or "")
        self.input_telefono_2.setText(info_contactos.get("telefono_2") or "")
        self.input_nota_2.setPlainText(info_contactos.get("nota_2") or "")
        self.input_telefono_3.setText(info_contactos.get("telefono_3") or "")
        self.input_nota_3.setPlainText(info_contactos.get("nota_3") or "")
        self.input_telefono_4.setText(info_contactos.get("telefono_4") or "")
        self.input_nota_4.setPlainText(info_contactos.get("nota_4") or "")
        self.input_observaciones.setPlainText(info_contactos.get("observaciones") or "")
        self.input_auxiliar.setText(info_contactos.get("auxiliar") or "")

        direccion = self.contacto.get("direccion") or {}
        self.input_calle.setText(direccion.get("calle") or "")
        self.input_numero.setText(direccion.get("numero") or "")
        self.input_piso.setText(direccion.get("piso") or "")
        self.input_puerta.setText(direccion.get("puerta") or "")
        self.input_escalera.setText(direccion.get("escalera") or "")
        self.input_cp.setText(direccion.get("cp") or "")
        self.input_provincia.setText(direccion.get("provincia") or "")
