from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QWidget,
)

from views.gui.components.icons import icon_edit


class ContactoVerDialog(QDialog):

    def __init__(self, contacto, parent=None, on_editar_callback=None):
        super().__init__(parent)

        self.contacto = contacto or {}
        self._on_editar_callback = on_editar_callback

        self.setWindowTitle("Detalle del contacto")
        self.resize(580, 620)
        self.setMinimumSize(460, 460)

        self._crear_interfaz()

    def _iniciales(self):
        partes = [
            (self.contacto.get("nombre") or "").strip(),
            (self.contacto.get("apellido_1") or "").strip(),
        ]
        letras = "".join(p[0].upper() for p in partes if p)
        return letras[:2] or "?"

    def _nombre_completo(self):
        partes = [
            (self.contacto.get("nombre") or "").strip(),
            (self.contacto.get("apellido_1") or "").strip(),
            (self.contacto.get("apellido_2") or "").strip(),
        ]
        return " ".join(p for p in partes if p) or "Contacto sin nombre"

    def _crear_tarjeta(self, titulo):
        card = QFrame()
        card.setObjectName("sectionCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(10)

        lbl = QLabel(titulo)
        lbl.setObjectName("sectionTitle")
        layout.addWidget(lbl)
        return card, layout

    def _crear_interfaz(self):
        layout_raiz = QVBoxLayout(self)
        layout_raiz.setContentsMargins(0, 0, 0, 0)
        layout_raiz.setSpacing(0)

        info = self.contacto.get("info_contactos") or {}
        direccion = self.contacto.get("direccion") or {}

        # HEADER DE PERFIL
        header = QFrame()
        header.setObjectName("dialogHeader")
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(22, 18, 22, 18)
        h_layout.setSpacing(16)

        avatar = QLabel(self._iniciales())
        avatar.setObjectName("avatarCircle")
        avatar.setFixedSize(56, 56)
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)

        info_header = QVBoxLayout()
        info_header.setSpacing(6)

        lbl_nombre = QLabel(self._nombre_completo())
        lbl_nombre.setObjectName("dialogTitle")
        lbl_nombre.setWordWrap(True)
        info_header.addWidget(lbl_nombre)

        chips = QHBoxLayout()
        chips.setSpacing(8)
        tel_principal = (info.get("telefono_1") or "").strip()
        email_principal = (info.get("email") or "").strip()

        if tel_principal:
            chip_tel = QLabel(f"Tel: {tel_principal}")
            chip_tel.setObjectName("contactChip")
            chip_tel.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            chips.addWidget(chip_tel)

        if email_principal:
            chip_email = QLabel(email_principal)
            chip_email.setObjectName("contactChip")
            chip_email.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            chips.addWidget(chip_email)

        if not tel_principal and not email_principal:
            lbl_sin = QLabel("Sin teléfono ni email principal")
            lbl_sin.setObjectName("mutedText")
            chips.addWidget(lbl_sin)

        chips.addStretch(1)
        info_header.addLayout(chips)

        h_layout.addWidget(avatar)
        h_layout.addLayout(info_header, 1)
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

        # TARJETA 1: Teléfonos y correo
        card_tel, tel_layout = self._crear_tarjeta("TELÉFONOS Y CONTACTO")
        hay_tel = False

        if email_principal:
            tel_layout.addLayout(self._fila_dato("Correo electrónico", email_principal))
            hay_tel = True

        for i in range(1, 5):
            tel = (info.get(f"telefono_{i}") or "").strip()
            nota = (info.get(f"nota_{i}") or "").strip()
            if tel or nota:
                hay_tel = True
                tel_layout.addLayout(self._fila_telefono(f"Teléfono {i}", tel, nota))

        if not hay_tel:
            vacio = QLabel("No hay teléfonos ni correo registrados.")
            vacio.setObjectName("mutedText")
            tel_layout.addWidget(vacio)

        c_layout.addWidget(card_tel)

        # TARJETA 2: Dirección
        card_dir, dir_layout = self._crear_tarjeta("DIRECCIÓN")
        campos_dir = [
            ("Calle", direccion.get("calle")),
            ("Número", direccion.get("numero")),
            ("Piso", direccion.get("piso")),
            ("Puerta", direccion.get("puerta")),
            ("Escalera", direccion.get("escalera")),
            ("Código Postal", direccion.get("cp")),
            ("Provincia", direccion.get("provincia")),
        ]
        campos_dir_llenos = [(k, str(v).strip()) for k, v in campos_dir if v and str(v).strip()]

        if campos_dir_llenos:
            grid = QGridLayout()
            grid.setHorizontalSpacing(18)
            grid.setVerticalSpacing(10)
            for idx, (etiqueta, valor) in enumerate(campos_dir_llenos):
                fila = idx // 2
                col = idx % 2
                box = QVBoxLayout()
                box.setSpacing(2)
                lbl_k = QLabel(etiqueta)
                lbl_k.setObjectName("fieldLabel")
                lbl_v = QLabel(valor)
                lbl_v.setObjectName("fieldValue")
                lbl_v.setWordWrap(True)
                lbl_v.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
                box.addWidget(lbl_k)
                box.addWidget(lbl_v)
                grid.addLayout(box, fila, col)
            dir_layout.addLayout(grid)
        else:
            vacio_dir = QLabel("No hay dirección registrada.")
            vacio_dir.setObjectName("mutedText")
            dir_layout.addWidget(vacio_dir)

        c_layout.addWidget(card_dir)

        # TARJETA 3: Notas adicionales
        auxiliar = (info.get("auxiliar") or "").strip()
        observaciones = (info.get("observaciones") or "").strip()
        if auxiliar or observaciones:
            card_notas, notas_layout = self._crear_tarjeta("NOTAS ADICIONALES")
            if auxiliar:
                notas_layout.addLayout(self._fila_dato("Auxiliar", auxiliar))
            if observaciones:
                notas_layout.addLayout(self._fila_dato("Observaciones", observaciones))
            c_layout.addWidget(card_notas)

        c_layout.addStretch(1)
        scroll.setWidget(contenido)
        layout_raiz.addWidget(scroll, 1)

        # FOOTER
        footer = QFrame()
        footer.setObjectName("dialogFooter")
        f_layout = QHBoxLayout(footer)
        f_layout.setContentsMargins(22, 12, 22, 12)
        f_layout.setSpacing(10)
        f_layout.addStretch(1)

        if self._on_editar_callback:
            btn_editar = QPushButton("Editar contacto")
            btn_editar.setObjectName("secondaryBtn")
            btn_editar.setIcon(icon_edit("#334155", 14))
            btn_editar.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_editar.clicked.connect(self._ir_a_editar)
            f_layout.addWidget(btn_editar)

        btn_cerrar = QPushButton("Cerrar")
        btn_cerrar.setObjectName("primaryBtn")
        btn_cerrar.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_cerrar.clicked.connect(self.accept)
        f_layout.addWidget(btn_cerrar)

        layout_raiz.addWidget(footer)

    def _ir_a_editar(self):
        self.accept()
        if self._on_editar_callback:
            self._on_editar_callback()

    def _fila_dato(self, etiqueta, valor):
        box = QVBoxLayout()
        box.setSpacing(2)
        lbl_k = QLabel(etiqueta)
        lbl_k.setObjectName("fieldLabel")
        lbl_v = QLabel(str(valor))
        lbl_v.setObjectName("fieldValue")
        lbl_v.setWordWrap(True)
        lbl_v.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        box.addWidget(lbl_k)
        box.addWidget(lbl_v)
        return box

    def _fila_telefono(self, etiqueta, telefono, nota):
        row = QHBoxLayout()
        row.setSpacing(10)

        col_izq = QVBoxLayout()
        col_izq.setSpacing(2)
        lbl_k = QLabel(etiqueta)
        lbl_k.setObjectName("fieldLabel")
        lbl_v = QLabel(telefono if telefono else "—")
        lbl_v.setObjectName("fieldValue")
        lbl_v.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        col_izq.addWidget(lbl_k)
        col_izq.addWidget(lbl_v)
        row.addLayout(col_izq, 1)

        if nota:
            pill = QLabel(nota)
            pill.setObjectName("notePill")
            if len(nota) > 32:
                pill.setWordWrap(True)
                pill.setMaximumWidth(260)
            row.addWidget(pill, 0, Qt.AlignmentFlag.AlignVCenter)

        return row

    def _label(self, valor):
        texto = valor if valor else "N/A"
        label = QLabel(str(texto))
        label.setWordWrap(True)
        return label
