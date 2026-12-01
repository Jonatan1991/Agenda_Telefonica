import csv
import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment


class ExportController:
    """
    Controlador para exportar contactos a archivos Excel (.xlsx) o CSV (.csv).
    """

    COLUMNAS = [
        "Nombre",
        "Apellido 1",
        "Apellido 2",
        "Teléfono 1",
        "Nota 1",
        "Teléfono 2",
        "Nota 2",
        "Teléfono 3",
        "Nota 3",
        "Teléfono 4",
        "Nota 4",
        "Email",
        "Calle",
        "Número",
        "Piso",
        "Puerta",
        "Escalera",
        "CP",
        "Provincia",
        "Auxiliar",
        "Observaciones",
    ]

    def exportar_archivo(self, contactos, ruta_archivo):
        """
        Exporta un diccionario de contactos a .xlsx o .csv según la extensión de `ruta_archivo`.

        Returns:
            int: Cantidad de contactos exportados.
        """
        directorio = os.path.dirname(ruta_archivo)
        if directorio:
            os.makedirs(directorio, exist_ok=True)

        filas = [self._contacto_a_fila(datos) for datos in (contactos or {}).values()]
        ext = os.path.splitext(ruta_archivo)[1].lower()

        if ext == ".csv":
            self._exportar_csv(filas, ruta_archivo)
        else:
            if ext != ".xlsx":
                ruta_archivo = f"{ruta_archivo}.xlsx"
            self._exportar_xlsx(filas, ruta_archivo)

        return len(filas)

    def _contacto_a_fila(self, datos):
        datos = datos or {}
        info = datos.get("info_contactos") or {}
        direccion = datos.get("direccion") or {}

        return [
            datos.get("nombre") or "",
            datos.get("apellido_1") or "",
            datos.get("apellido_2") or "",
            info.get("telefono_1") or "",
            info.get("nota_1") or "",
            info.get("telefono_2") or "",
            info.get("nota_2") or "",
            info.get("telefono_3") or "",
            info.get("nota_3") or "",
            info.get("telefono_4") or "",
            info.get("nota_4") or "",
            info.get("email") or "",
            direccion.get("calle") or "",
            direccion.get("numero") or "",
            direccion.get("piso") or "",
            direccion.get("puerta") or "",
            direccion.get("escalera") or "",
            direccion.get("cp") or "",
            direccion.get("provincia") or "",
            info.get("auxiliar") or "",
            info.get("observaciones") or "",
        ]

    def _exportar_csv(self, filas, ruta_archivo):
        # utf-8-sig incluye BOM para que Excel en Windows muestre tildes y ñ correctamente
        with open(ruta_archivo, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(self.COLUMNAS)
            writer.writerows(filas)

    def _exportar_xlsx(self, filas, ruta_archivo):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Contactos"

        # Encabezados con estilo moderno
        ws.append(self.COLUMNAS)
        header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        header_align = Alignment(horizontal="left", vertical="center")

        for col_idx in range(1, len(self.COLUMNAS) + 1):
            celda = ws.cell(row=1, column=col_idx)
            celda.fill = header_fill
            celda.font = header_font
            celda.alignment = header_align
        ws.row_dimensions[1].height = 24

        # Datos
        for fila in filas:
            ws.append(fila)

        # Inmovilizar fila de encabezados y activar autofiltro
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions

        # Ajustar anchos de columna automáticamente (con tope razonable)
        for col_cells in ws.columns:
            col_letter = col_cells[0].column_letter
            max_len = max((len(str(c.value or "")) for c in col_cells), default=10)
            ws.column_dimensions[col_letter].width = min(max(max_len + 3, 12), 45)

        wb.save(ruta_archivo)
        wb.close()
