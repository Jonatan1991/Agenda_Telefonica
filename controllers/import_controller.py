import re
import unicodedata
import openpyxl

from models.contacto_models import Contacto
from models.direccion_models import Direccion
from models.contacto_info_models import InfoContactos
from utils.formateadores import capitalizar_texto


def _normalizar_encabezado(texto):
    """Convierte encabezados a minúsculas sin acentos para detectarlos con flexibilidad."""
    if texto is None:
        return ""
    s = unicodedata.normalize("NFD", str(texto).strip().lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", s)


class ImportController:
    """
    Controlador para importar contactos desde archivos Excel (.xlsx).
    Detecta encabezados automáticamente (p. ej. Nombre, Teléfono, Email, Dirección)
    y mantiene compatibilidad con el formato clásico de 14 columnas.
    """

    MAPEO_CLASICO_14_COLS = {
        0: "nombre",
        1: "direccion",
        2: "poblacion",
        3: "telefono",
        4: "nota",
        5: "telefono",
        6: "nota",
        7: "telefono",
        8: "nota",
        9: "telefono",
        10: "nota",
        11: "observaciones",
        12: "auxiliar",
        13: "email",
    }

    def __init__(self):
        self.errores = []
        self.importados = 0

    def importar_excel(self, ruta_archivo):
        """
        Importa contactos desde un archivo Excel.

        Returns:
            tuple: (lista_contactos, errores, estadisticas)
        """
        self.errores = []
        self.importados = 0
        contactos = []
        fila_idx = 0

        try:
            wb = openpyxl.load_workbook(ruta_archivo)
            ws = wb.active

            mapeo_columnas = self.MAPEO_CLASICO_14_COLS
            seen_data = False
            empty_streak = 0

            for fila_idx, fila in enumerate(ws.iter_rows(values_only=True), 1):
                if fila_idx == 1:
                    detectado = self._detectar_mapeo_encabezados(fila)
                    if detectado:
                        mapeo_columnas = detectado
                    continue

                fila_tiene_datos = any(
                    (celda is not None) and str(celda).strip() != ""
                    for celda in fila
                )
                if not fila_tiene_datos:
                    if seen_data:
                        empty_streak += 1
                        if empty_streak >= 5:
                            break
                    continue

                seen_data = True
                empty_streak = 0

                try:
                    contacto = self._procesar_fila(fila, mapeo_columnas)
                    if contacto:
                        contactos.append(contacto)
                        self.importados += 1
                except Exception as e:
                    self.errores.append(f"Fila {fila_idx}: {str(e)}")

        except Exception as e:
            self.errores.append(f"Error al abrir archivo: {str(e)}")
        finally:
            if "wb" in locals():
                wb.close()

        return contactos, self.errores, {
            "total_filas": fila_idx,
            "importados": self.importados,
            "errores": len(self.errores),
        }

    def _detectar_mapeo_encabezados(self, fila_encabezados):
        """
        Detecta el tipo de cada columna a partir de los textos de la primera fila.
        Devuelve un diccionario {indice_col: tipo} si reconoce al menos 2 columnas.
        """
        mapeo = {}
        for idx, celda in enumerate(fila_encabezados):
            h = _normalizar_encabezado(celda)
            if not h:
                continue

            if "email" in h or "e-mail" in h or "correo" in h or "mail" in h:
                mapeo[idx] = "email"
            elif "tel" in h or "movil" in h or "celular" in h or "phone" in h:
                mapeo[idx] = "telefono"
            elif "apellido 1" in h or "apellido_1" in h or "primer apellido" in h:
                mapeo[idx] = "apellido_1"
            elif "apellido 2" in h or "apellido_2" in h or "segundo apellido" in h:
                mapeo[idx] = "apellido_2"
            elif "apellido" in h:
                mapeo[idx] = "apellidos"
            elif "nombre" in h or "contacto" in h or "cliente" in h or "name" in h:
                mapeo[idx] = "nombre"
            elif "direccion" in h or "domicilio" in h or "calle" in h or "address" in h:
                mapeo[idx] = "direccion"
            elif "poblacion" in h or "provincia" in h or "ciudad" in h or "localidad" in h or "municipio" in h:
                mapeo[idx] = "poblacion"
            elif h in ("cp", "c.p.", "c.p") or "codigo postal" in h:
                mapeo[idx] = "cp"
            elif "observacion" in h or "comentario" in h:
                mapeo[idx] = "observaciones"
            elif "auxiliar" in h or "empresa" in h or "referencia" in h:
                mapeo[idx] = "auxiliar"
            elif "nota" in h:
                mapeo[idx] = "nota"

        return mapeo if len(mapeo) >= 2 else None

    def _procesar_fila(self, fila, mapeo_columnas=None):
        """Procesa una fila del Excel y crea un objeto Contacto."""
        fila_tiene_datos = any(
            (celda is not None) and str(celda).strip() != ""
            for celda in fila
        )
        if not fila_tiene_datos:
            return None

        mapeo = mapeo_columnas or self.MAPEO_CLASICO_14_COLS
        datos = self._extraer_datos_completos(fila, mapeo)

        if datos["apellido_1"] or datos["apellido_2"] or datos["apellidos"]:
            nombre = capitalizar_texto(datos["nombre"])
            if datos["apellido_1"] or datos["apellido_2"]:
                apellido_1 = capitalizar_texto(datos["apellido_1"])
                apellido_2 = capitalizar_texto(datos["apellido_2"])
            else:
                partes_ap = datos["apellidos"].split()
                apellido_1 = capitalizar_texto(partes_ap[0]) if partes_ap else ""
                apellido_2 = capitalizar_texto(" ".join(partes_ap[1:])) if len(partes_ap) > 1 else ""
        else:
            nombre, apellido_1, apellido_2 = self._procesar_nombre_completo(datos["nombre"])

        direccion = self._crear_direccion_inteligente(datos)
        info_contactos = self._crear_info_contactos(datos)

        return Contacto(
            nombre=nombre,
            apellido_1=apellido_1,
            apellido_2=apellido_2,
            direccion=direccion,
            info_contactos=info_contactos,
        )

    def _procesar_nombre_completo(self, nombre_completo):
        """
        Divide un nombre completo en (nombre, apellido_1, apellido_2).
        - Con coma ("Apellido1 Apellido2, Nombre"): respeta orden Apellidos, Nombre.
        - Sin coma ("Nombre Apellido1 Apellido2"): orden natural en español.
        """
        if not nombre_completo:
            return "", "", ""

        nombre_limpio = str(nombre_completo).strip()

        # Remover títulos profesionales comunes al principio o sueltos
        titulos = [
            r"\bDR\.?\b", r"\bDRA\.?\b", r"\bABOGADA\b", r"\bABOGADO\b",
            r"\bING\.?\b", r"\bLIC\.?\b", r"\bSR\.?\b", r"\bSRA\.?\b", r"\bPROF\.?\b",
        ]
        for patron in titulos:
            nombre_limpio = re.sub(patron, "", nombre_limpio, flags=re.IGNORECASE)
        nombre_limpio = re.sub(r"\s+", " ", nombre_limpio).strip()

        if not nombre_limpio:
            return "", "", ""

        # Formato "Apellido1 Apellido2, Nombre"
        if "," in nombre_limpio:
            partes = [p.strip() for p in nombre_limpio.split(",", 1)]
            apellido_partes = partes[0].split()
            nombre_texto = partes[1] if len(partes) > 1 else ""

            apellido_1 = apellido_partes[0] if len(apellido_partes) >= 1 else ""
            apellido_2 = " ".join(apellido_partes[1:]) if len(apellido_partes) > 1 else ""
            return (
                capitalizar_texto(nombre_texto),
                capitalizar_texto(apellido_1),
                capitalizar_texto(apellido_2),
            )

        # Formato natural: "Nombre Apellido1 [Apellido2]"
        partes = nombre_limpio.split()
        if len(partes) == 1:
            return capitalizar_texto(partes[0]), "", ""
        if len(partes) == 2:
            return capitalizar_texto(partes[0]), capitalizar_texto(partes[1]), ""
        if len(partes) == 3:
            return capitalizar_texto(partes[0]), capitalizar_texto(partes[1]), capitalizar_texto(partes[2])

        # 4 o más palabras: nombre compuesto + dos últimos apellidos
        nombre = " ".join(partes[:-2])
        return capitalizar_texto(nombre), capitalizar_texto(partes[-2]), capitalizar_texto(partes[-1])

    def _extraer_datos_completos(self, fila, mapeo_columnas=None):
        """Extrae y clasifica toda la información disponible de una fila."""
        mapeo = mapeo_columnas or self.MAPEO_CLASICO_14_COLS
        datos = {
            "nombre": "",
            "apellido_1": "",
            "apellido_2": "",
            "apellidos": "",
            "telefonos": [],
            "emails": [],
            "direcciones": [],
            "poblacion": "",
            "cp": "",
            "notas": [],
            "observaciones": "",
            "auxiliar": "",
        }

        for idx, valor in enumerate(fila):
            if valor is None:
                continue

            valor_str = str(valor).strip()
            if not valor_str:
                continue

            tipo = mapeo.get(idx, "desconocido")

            # Emails pueden venir en su columna o incrustados en texto libre
            for em in self._extraer_emails(valor_str):
                if em not in datos["emails"]:
                    datos["emails"].append(em)

            # Extraer teléfonos de columnas de teléfono, notas o desconocidas (no de dirección/CP)
            if tipo in ("telefono", "nota", "observaciones", "auxiliar", "desconocido"):
                for tel in self._extraer_telefonos(valor_str):
                    if tel not in datos["telefonos"]:
                        datos["telefonos"].append(tel)

            if tipo == "nombre" and not datos["nombre"]:
                datos["nombre"] = valor_str
            elif tipo == "apellido_1":
                datos["apellido_1"] = valor_str
            elif tipo == "apellido_2":
                datos["apellido_2"] = valor_str
            elif tipo == "apellidos":
                datos["apellidos"] = valor_str
            elif tipo == "direccion":
                datos["direcciones"].append(valor_str)
            elif tipo == "poblacion":
                datos["poblacion"] = f"{datos['poblacion']} {valor_str}".strip()
            elif tipo == "cp":
                datos["cp"] = valor_str
            elif tipo == "nota":
                datos["notas"].append(valor_str)
            elif tipo == "observaciones":
                datos["observaciones"] = valor_str
            elif tipo == "auxiliar":
                datos["auxiliar"] = valor_str

        return datos

    def _extraer_telefonos(self, texto):
        """Extrae números de teléfono válidos (9 a 15 dígitos) sin duplicados."""
        telefonos = []

        patrones = [
            r"\+\d{1,3}[\s\-\.]?\d(?:[\s\-\.]?\d){8,12}\b",  # Internacional (+34 ...)
            r"\b\d{3}[\s\-\.]\d{3}[\s\-\.]\d{3}\b",          # XXX XXX XXX
            r"\b\d{3}[\s\-\.]\d{2}[\s\-\.]\d{2}[\s\-\.]\d{2}\b",  # XXX XX XX XX
            r"\b\d{9,15}\b",                                  # 9-15 dígitos seguidos
        ]

        texto_restante = texto
        for patron in patrones:
            for match in re.finditer(patron, texto_restante):
                bruto = match.group()
                tiene_mas = bruto.strip().startswith("+")
                digitos = re.sub(r"[^\d]", "", bruto)
                if 9 <= len(digitos) <= 15:
                    normalizado = f"+{digitos}" if tiene_mas else digitos
                    if normalizado not in telefonos and digitos not in [t.lstrip("+") for t in telefonos]:
                        telefonos.append(normalizado)
            texto_restante = re.sub(patron, " ", texto_restante)

        return telefonos

    def _extraer_emails(self, texto):
        """Extrae direcciones de email de un texto deduplicando sin distinguir mayúsculas."""
        emails = []
        patron_email = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
        matches = re.findall(patron_email, texto, re.IGNORECASE)

        for match in matches:
            email_norm = match.lower()
            if email_norm not in emails:
                emails.append(email_norm)

        return emails

    def _crear_direccion_inteligente(self, datos):
        """Crea un objeto Direccion extrayendo calle, número, piso, puerta, escalera, CP y provincia."""
        texto_direccion = " ".join(datos["direcciones"]).strip()
        poblacion = (datos.get("poblacion") or "").strip()
        cp = (datos.get("cp") or "").strip()
        provincia = ""

        # Extraer CP de población si viene allí (p. ej. "28001 Madrid")
        if poblacion:
            cp_pob = re.search(r"\b\d{5}\b", poblacion)
            if cp_pob and not cp:
                cp = cp_pob.group()
                poblacion = poblacion.replace(cp, "").strip(" ,-")
            provincia = poblacion

        calle = ""
        numero = ""
        piso = ""
        puerta = ""
        escalera = ""

        if texto_direccion:
            # Buscar código postal (5 dígitos)
            cp_match = re.search(r"\b\d{5}\b", texto_direccion)
            if cp_match:
                if not cp:
                    cp = cp_match.group()
                # Si hay texto después del CP (ej: "Calle Luna 8, 28004 Madrid"), extraer provincia
                despues_cp = texto_direccion[cp_match.end():].strip(" ,-")
                if despues_cp and not provincia:
                    provincia = despues_cp
                texto_direccion = texto_direccion[:cp_match.start()].strip(" ,-")

            # Buscar piso, puerta, escalera
            piso_match = re.search(r"(\d{1,2})\s*(?:º|ª|°)\s*(?:piso|p\.?)?", texto_direccion, re.IGNORECASE)
            if piso_match:
                piso = piso_match.group(1)

            puerta_match = re.search(r"(?:puerta|pta\.?)\s*([A-Za-z0-9]+)", texto_direccion, re.IGNORECASE)
            if puerta_match:
                puerta = puerta_match.group(1)

            escalera_match = re.search(r"(?:escalera|esc\.?)\s*([A-Za-z0-9]+)", texto_direccion, re.IGNORECASE)
            if escalera_match:
                escalera = escalera_match.group(1)

            # Buscar número de portal
            numero_match = re.search(
                r"\b(\d{1,4})\b(?!\s*(?:º|ª|°|piso|p\b|pta|puerta|esc|escalera|cp|provincia))",
                texto_direccion,
                re.IGNORECASE,
            )
            if numero_match:
                numero = numero_match.group(1)

            # Limpiar componentes ya extraídos para dejar la calle limpia
            calle = texto_direccion
            calle = re.sub(r"(?:puerta|pta\.?)\s*[A-Za-z0-9]+", "", calle, flags=re.IGNORECASE)
            calle = re.sub(r"(?:escalera|esc\.?)\s*[A-Za-z0-9]+", "", calle, flags=re.IGNORECASE)
            calle = re.sub(r"\b\d{1,2}\s*(?:º|ª|°)\s*(?:piso|p\.?)?", "", calle, flags=re.IGNORECASE)
            if numero:
                calle = re.sub(rf"\b{re.escape(numero)}\b", "", calle, count=1)
            calle = re.sub(r"\s+", " ", calle).strip(" ,-")

        return Direccion(
            calle=calle,
            numero=numero,
            piso=piso,
            puerta=puerta,
            escalera=escalera,
            cp=cp,
            provincia=provincia,
        )

    def _crear_info_contactos(self, datos):
        """Crea un objeto InfoContactos con la información disponible."""
        telefonos = datos["telefonos"][:4]
        telefono_1 = telefonos[0] if len(telefonos) > 0 else None
        telefono_2 = telefonos[1] if len(telefonos) > 1 else None
        telefono_3 = telefonos[2] if len(telefonos) > 2 else None
        telefono_4 = telefonos[3] if len(telefonos) > 3 else None

        notas = datos["notas"][:4]
        nota_1 = notas[0] if len(notas) > 0 else None
        nota_2 = notas[1] if len(notas) > 1 else None
        nota_3 = notas[2] if len(notas) > 2 else None
        nota_4 = notas[3] if len(notas) > 3 else None

        email = datos["emails"][0] if datos["emails"] else None

        return InfoContactos(
            email=email,
            telefono_1=telefono_1,
            telefono_2=telefono_2,
            telefono_3=telefono_3,
            telefono_4=telefono_4,
            nota_1=nota_1,
            nota_2=nota_2,
            nota_3=nota_3,
            nota_4=nota_4,
            observaciones=datos["observaciones"],
            auxiliar=datos["auxiliar"],
        )
