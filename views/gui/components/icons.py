from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import QIcon, QPixmap, QPainter, QPen, QColor, QPainterPath


def _make_canvas(size=20):
    scale = 2  # Renderizado 2x para pantallas HiDPI
    pm = QPixmap(size * scale, size * scale)
    pm.setDevicePixelRatio(scale)
    pm.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pm)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    return pm, painter


def _pen(color, width=1.8):
    pen = QPen(QColor(color), width)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    return pen


def icon_plus(color="#FFFFFF", size=16):
    pm, p = _make_canvas(size)
    p.setPen(_pen(color, 2.0))
    m = size / 2
    pad = size * 0.22
    p.drawLine(QPointF(m, pad), QPointF(m, size - pad))
    p.drawLine(QPointF(pad, m), QPointF(size - pad, m))
    p.end()
    return QIcon(pm)


def icon_upload(color="#047857", size=16):
    pm, p = _make_canvas(size)
    p.setPen(_pen(color, 1.8))
    m = size / 2
    # Flecha hacia arriba
    p.drawLine(QPointF(m, size * 0.2), QPointF(m, size * 0.68))
    p.drawLine(QPointF(m, size * 0.2), QPointF(size * 0.3, size * 0.4))
    p.drawLine(QPointF(m, size * 0.2), QPointF(size * 0.7, size * 0.4))
    # Bandeja inferior
    path = QPainterPath()
    path.moveTo(size * 0.18, size * 0.66)
    path.lineTo(size * 0.18, size * 0.82)
    path.lineTo(size * 0.82, size * 0.82)
    path.lineTo(size * 0.82, size * 0.66)
    p.drawPath(path)
    p.end()
    return QIcon(pm)


def icon_download(color="#334155", size=16):
    pm, p = _make_canvas(size)
    p.setPen(_pen(color, 1.8))
    m = size / 2
    # Flecha hacia abajo
    p.drawLine(QPointF(m, size * 0.18), QPointF(m, size * 0.64))
    p.drawLine(QPointF(m, size * 0.64), QPointF(size * 0.3, size * 0.44))
    p.drawLine(QPointF(m, size * 0.64), QPointF(size * 0.7, size * 0.44))
    # Bandeja inferior
    path = QPainterPath()
    path.moveTo(size * 0.18, size * 0.66)
    path.lineTo(size * 0.18, size * 0.82)
    path.lineTo(size * 0.82, size * 0.82)
    path.lineTo(size * 0.82, size * 0.66)
    p.drawPath(path)
    p.end()
    return QIcon(pm)


def icon_refresh(color="#334155", size=16):
    pm, p = _make_canvas(size)
    p.setPen(_pen(color, 1.8))
    rect = QRectF(size * 0.2, size * 0.2, size * 0.6, size * 0.6)
    p.drawArc(rect, 35 * 16, 290 * 16)
    # Punta de flecha superior derecha
    p.drawLine(QPointF(size * 0.76, size * 0.22), QPointF(size * 0.78, size * 0.42))
    p.drawLine(QPointF(size * 0.78, size * 0.42), QPointF(size * 0.58, size * 0.40))
    p.end()
    return QIcon(pm)


def icon_search(color="#64748B", size=16):
    pm, p = _make_canvas(size)
    p.setPen(_pen(color, 1.8))
    p.drawEllipse(QRectF(size * 0.16, size * 0.16, size * 0.48, size * 0.48))
    p.drawLine(QPointF(size * 0.58, size * 0.58), QPointF(size * 0.84, size * 0.84))
    p.end()
    return QIcon(pm)


def icon_eye(color="#2563EB", size=16):
    pm, p = _make_canvas(size)
    p.setPen(_pen(color, 1.7))
    path = QPainterPath()
    path.moveTo(size * 0.12, size * 0.5)
    path.quadTo(size * 0.5, size * 0.14, size * 0.88, size * 0.5)
    path.quadTo(size * 0.5, size * 0.86, size * 0.12, size * 0.5)
    p.drawPath(path)
    p.drawEllipse(QRectF(size * 0.38, size * 0.38, size * 0.24, size * 0.24))
    p.end()
    return QIcon(pm)


def icon_edit(color="#475569", size=16):
    pm, p = _make_canvas(size)
    p.setPen(_pen(color, 1.7))
    path = QPainterPath()
    path.moveTo(size * 0.2, size * 0.8)
    path.lineTo(size * 0.28, size * 0.56)
    path.lineTo(size * 0.68, size * 0.16)
    path.lineTo(size * 0.84, size * 0.32)
    path.lineTo(size * 0.44, size * 0.72)
    path.closeSubpath()
    p.drawPath(path)
    p.drawLine(QPointF(size * 0.60, size * 0.24), QPointF(size * 0.76, size * 0.40))
    p.end()
    return QIcon(pm)


def icon_trash(color="#DC2626", size=16):
    pm, p = _make_canvas(size)
    p.setPen(_pen(color, 1.7))
    # Tapa
    p.drawLine(QPointF(size * 0.18, size * 0.28), QPointF(size * 0.82, size * 0.28))
    p.drawLine(QPointF(size * 0.38, size * 0.16), QPointF(size * 0.62, size * 0.16))
    p.drawLine(QPointF(size * 0.38, size * 0.16), QPointF(size * 0.38, size * 0.28))
    p.drawLine(QPointF(size * 0.62, size * 0.16), QPointF(size * 0.62, size * 0.28))
    # Cuerpo
    path = QPainterPath()
    path.moveTo(size * 0.26, size * 0.28)
    path.lineTo(size * 0.30, size * 0.84)
    path.lineTo(size * 0.70, size * 0.84)
    path.lineTo(size * 0.74, size * 0.28)
    p.drawPath(path)
    # Líneas internas
    p.drawLine(QPointF(size * 0.43, size * 0.44), QPointF(size * 0.43, size * 0.70))
    p.drawLine(QPointF(size * 0.57, size * 0.44), QPointF(size * 0.57, size * 0.70))
    p.end()
    return QIcon(pm)


def icon_menu(color="#334155", size=16):
    pm, p = _make_canvas(size)
    p.setPen(_pen(color, 1.8))
    for y in (0.28, 0.50, 0.72):
        p.drawLine(QPointF(size * 0.18, size * y), QPointF(size * 0.82, size * y))
    p.end()
    return QIcon(pm)


def icon_contacts_book(color="#2563EB", size=36):
    pm, p = _make_canvas(size)
    p.setPen(_pen(color, 2.2))
    # Libro redondeado
    p.drawRoundedRect(QRectF(size * 0.20, size * 0.12, size * 0.64, size * 0.76), 5, 5)
    # Anillas izquierdas
    for y in (0.30, 0.50, 0.70):
        p.drawLine(QPointF(size * 0.12, size * y), QPointF(size * 0.26, size * y))
    # Silueta persona
    p.drawEllipse(QRectF(size * 0.42, size * 0.28, size * 0.20, size * 0.20))
    arc_path = QPainterPath()
    arc_path.moveTo(size * 0.34, size * 0.70)
    arc_path.quadTo(size * 0.52, size * 0.52, size * 0.70, size * 0.70)
    p.drawPath(arc_path)
    p.end()
    return pm
