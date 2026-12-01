import csv
import os
import re
import unicodedata
from datetime import date, datetime

import openpyxl

from models.contacto_models import Contacto
from models.direccion_models import Direccion
from models.contacto_info_models import InfoContactos
from utils.formateadores import capitalizar_texto


def _sin_acentos(texto):
    if texto is None:
        return ""
    s = unicodedata.normalize("NFD", str(texto))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def _normalizar_encabezado(texto):
    if texto is None:
        return ""
    s = _sin_acentos(str(texto).strip().lower())
    return re.sub(r"\s+", " ", s)


def _limpiar_celda(valor):
    """Convierte cualquier celda de Excel/CSV a texto limpio sin '.0' ni 'NaN'."""
    if valor is None:
        return ""
    if isinstance(valor, bool):
        return str(valor)
    if isinstance(valor, int):
        return str(valor)
    if isinstance(valor, float):
        if valor != valor:  # NaN
            return ""
        if valor.is_integer() and abs(valor) < 1e16:
            return str(int(valor))
        return str(valor)
    if isinstance(valor, (datetime, date)):
        return valor.strftime("%Y-%m-%d")

    s = str(valor).strip()
    if s.lower() in ("nan", "none", "null"):
        return ""
    return s


# Nombres propios frecuentes en español (normalizados sin acentos en mayúsculas)
NOMBRES_ESPANOLES = {
    "ADRIAN", "AGUSTIN", "AITOR", "ALAN", "ALBERTO", "ALEJANDRA", "ALEJANDRO",
    "ALFONSO", "ALFREDO", "ALICIA", "ALINA", "ALVARO", "AMALIA", "AMAYA",
    "AMPARO", "ANA", "ANABEL", "ANDRES", "ANGEL", "ANGELA", "ANGELES",
    "ANGELINES", "ANITA", "ANTON", "ANTONIA", "ANTONIO", "ARACELI", "AROA",
    "ARSENIO", "ARTURO", "ASUNCION", "AURELIO", "AURORA", "AVELINO", "AZUCENA",
    "BAUDILIO", "BEA", "BEATRIZ", "BEGONA", "BELEN", "BENITO", "BERNARDO",
    "BIENVENIDO", "BLANCA", "BLAS", "BORJA", "BRENDA", "BRUNO", "CARLA",
    "CARLOS", "CARMEN", "CAROLINA", "CASTO", "CATALINA", "CATI", "CAYETANA",
    "CELEDONIO", "CELSO", "CESAR", "CHANI", "CHARLI", "CHARO", "CHELO", "CHEMA",
    "CIRI", "CIRO", "CLAUDIA", "CONCHI", "CONCHITA", "COVADONGA", "CRISTIAN",
    "CRISTINA", "CRISTOBAL", "DANIEL", "DAVID", "DIANA", "DIEGO", "DOLORES",
    "DOMINGO", "DORALIS", "DORI", "EDUARDO", "EDURNE", "ELBA", "ELENA", "ELIA",
    "ELIO", "ELISA", "ELSA", "EMILIO", "ENCARNA", "ENCARNACION", "ENRIQUE",
    "EPIFANIO", "ERNESTO", "ESPERANZA", "ESTEFANIA", "ESTHER", "EUGENIA", "EVA",
    "FABIOLA", "FEDERICO", "FELIX", "FERNANDA", "FERNANDO", "FLORENCIO",
    "FLORENTA", "FLORENTINO", "FLORITA", "FRAN", "FRANCISCO", "GABRIEL",
    "GEMA", "GEMMA", "GEORGINA", "GERALDINE", "GERARDO", "GERMAN", "GISELA",
    "GLORIA", "GONZALO", "GUILLERMO", "GUSTAVO", "HECTOR", "HENNADIY",
    "HERMINIO", "HUGO", "IGNACIO", "INMA", "INMACULADA", "INES", "INIGO",
    "IRENE", "ISAAC", "ISABEL", "IVAN", "JACINTO", "JAIZA", "JANETT", "JAVI",
    "JAVIER", "JERONIMO", "JESSICA", "JESUS", "JHONATAN", "JOAN", "JONATAN",
    "JORGE", "JOSE", "JUAN", "JUANA", "JUANI", "JUANJO", "JULIA", "JULIAN",
    "JULIO", "KAREN", "KARIN", "KESLY", "KIRA", "KIQUE", "LAURA", "LAURI",
    "LEANDRO", "LEONARDO", "LETICIA", "LEVI", "LIDIA", "LOLA", "LOLI", "LORENA",
    "LOURDES", "LUCIA", "LUCRECIA", "LUIS", "LUISA", "LUISMI", "MAITE",
    "MAGDALENA", "MAMEN", "MANOLI", "MANOLO", "MANUEL", "MAR", "MARCELINO",
    "MARCOS", "MARIA", "MARIANA", "MARIANO", "MARIBEL", "MARIETA", "MARINA",
    "MARINO", "MARIO", "MARISA", "MARISOL", "MARTA", "MARTINA", "MARUSA",
    "MATIAS", "MAURI", "MAYTE", "MERCEDES", "MERCHE", "MICAELA", "MIGUEL",
    "MILA", "MIRIAM", "MOISES", "MONICA", "MONTSERRAT", "MUNA", "NACHO",
    "NATALIA", "NATI", "NAZARET", "NEREA", "NICOLAS", "NIEVES", "NOELIA",
    "NURIA", "OFELIA", "OLGA", "ORIOL", "OSCAR", "OSMAN", "PABLO", "PACO",
    "PALOMA", "PAQUI", "PATRICIA", "PATRICIO", "PAULA", "PAZ", "PEDRO", "PEPA",
    "PEPE", "PEPIN", "PILAR", "QUIQUE", "RAFAEL", "RAMIRO", "RAMON", "RAQUEL",
    "RAUL", "REBECA", "RENATA", "RICARDO", "ROBERTO", "ROCIO", "RODRIGO",
    "ROMAN", "ROSA", "ROSALIA", "ROSANA", "ROSARIO", "RUBEN", "RUFINO",
    "SALVADOR", "SANDRA", "SANTIAGO", "SARA", "SARVELIO", "SECUNDINO", "SERGIO",
    "SERVELIO", "SILVIA", "SIXTO", "SOFIA", "SOLEDAD", "SONIA", "SORAYA",
    "SUSANA", "SYLVIA", "TAMARA", "TANIA", "TARQUINO", "TATIANA", "TERESA",
    "TOMAS", "TONI", "TOTE", "TXOMI", "VANESA", "VERO", "VERONICA", "VICENTE",
    "VICTOR", "VICTORIA", "VIKY", "VIRGINIA", "WALTER", "YOLANDA", "YOLI",
}

PARTICULAS_APELLIDO = {"DE", "DEL", "LA", "LAS", "LOS", "SAN", "SANTA", "Y", "MC"}

# Palabras clave que indican que el registro es una empresa, clínica, departamento o nota
PALABRAS_ENTIDAD = {
    "ABOGADOS", "ADESLAS", "ADIF", "ADMISION", "ADSL", "ADUANA", "ADUANAS",
    "AEGON", "AESCULAP", "AGENDA", "AIR", "AIRE", "ALARMA", "ALLIANZ",
    "ALMACEN", "ALPHATRAUMA", "ALQUILER", "AMA", "AMBULANCIAS", "AMBULANTES",
    "AMERICAN", "ANATOMIA", "ANDERSON", "ANESTESISTAS", "ANGULAS", "ANISOL",
    "ANS", "ANTARES", "ANTIVIRUS", "ARCHI-OFI", "ARESA", "ARGANON", "ARMERIA",
    "ARQUITECTOS", "ASEFA", "ASESORALIA", "ASISA", "ASPIRADOR", "ASSSA",
    "ASTEX", "ATENCION", "AVE", "AVENTIS", "AWP", "AXA", "AYUNTAMIENTO",
    "BANCAJA", "BANCO", "BANKIA", "BARCLAYS", "BARRAKUDA", "BBRAUN",
    "BIO-IMPLANTS", "BIOMED", "BIOPSIA", "BIOSPINE", "BOCADILLOS", "BOSCH",
    "BOSTON", "BOWLAND", "BRAUN", "BROTHER", "CAAM", "CAFETERIA", "CAJA",
    "CAJASALUD", "CALIDAD", "CAMAS", "CARDIOLOGIA", "CARDIVA", "CARNET",
    "CARPINTERO", "CARTA", "CASER", "CASINO", "CAU", "CAZA", "CELADOR",
    "CELULAS", "CEMTRO", "CENTRALITA", "CENTRO", "CENTURION", "CERTIFICADOS",
    "CHINITO", "CHIP", "CHULAPUESTA", "CIE", "CIENCIAS", "CIGNA",
    "CISTERNOGRAFIA", "CLAVE", "CLINICA", "COLEGIO", "COMISARIA", "COMPRAS",
    "COMUNIDAD", "CONPAY", "CONSULTORES", "CONTABILIDAD", "CONTRASENA",
    "CONTROLES", "COORDINADORA", "CORREOS", "CORSE", "CRANEOPLASTIC",
    "CYBERKNIFE", "DCMEDICA", "DELL", "DELTA", "DENSITOMETRIAS", "DEPUY",
    "DETECTOR", "DEYRE", "DGT", "DIAPOSITIVAS", "DIRECCION", "DIRECTORA",
    "DIVINA", "DKV", "DMID", "DOCENCIA", "DOCTORALIA", "DURASAEL",
    "ELECTROMIOGRAMA", "ELSEVIER", "EMBAJADA", "EMERGENCIAS", "EMG", "EMPHASIS",
    "EMT", "ENANTYUM", "ENDESA", "ENFERMEDAD", "ENFERMERO", "EQUALMED",
    "ESELVIER", "ESTANCO", "ESTERILIZACION", "ESTEVE", "ESTIMULADOR", "ESTUDIO",
    "EXCELSA", "EXMINISTRO", "FACTURACION", "FAJAS", "FARMACIA", "FAX",
    "FERRETERIA", "FILANTROPICA", "FIMAC", "FISIO", "FISIOMEDICAL",
    "FISIOTERAPIA", "FLORISTERIA", "FNMT", "FONTANERO", "FOTOCOPIADORA",
    "FOTOS", "FREMAP", "FUNCIONARIOS", "GAMMAKNIFE", "GARAJE", "GECOSALUD",
    "GENERALI", "GENERALITAT", "GERENTE", "GESTORIA", "GLAXO", "GPS", "GRUAS",
    "GUARDIA", "GUIPU", "GUIVICEN", "HEMOBANCO", "HIDROXIAPATITA", "HISTORIAS",
    "HNA", "HONORARIOS", "HORMONAL", "HORREO", "HOSPITAL", "HOSPITALIZACION",
    "HOTEL", "HOWDEN", "IBERDROLA", "IBERIA", "IBERQUISA", "IBESVICO", "IMAGEN",
    "IMAXPC", "IMPRESORA", "IMPRESORAS", "INFORMATICA", "INGRESOS", "INISAS",
    "INSTRUMENTISTAS", "IQL", "ITALMAR", "ITARSA", "ITRA", "IUS", "IVA",
    "JANETA", "JOHNSON", "KASPERSKY", "KESTNER", "KIOSCO", "KIT", "LABORATORIO",
    "LEGALITAS", "LENCERIA", "LIBROS", "LICITACIONES", "LIMPIEZA", "LINEA",
    "LITOTRICIA", "LOPD", "LOTERIA", "LUFTHANSA", "MAGNETOENCEFALOGRAFIA",
    "MANOLITOS", "MANTENIMIENTO", "MATALPINO", "MATERIAL", "MAXIMO", "MBA",
    "MCS", "MEDICA", "MEDICINA", "MEDICTYON", "MEDIFIATC", "MEDI-SANA",
    "MEDISET", "MEDTRONIC", "MEDYTEC", "MENSAJERIA", "MENSAJEROS", "MERCEDES",
    "METRO", "MICROSCOPIO", "MINIPLACAS", "MONITOR", "MONITORIZACION", "MOVIL",
    "MOVISTAR", "MRW", "MULTAS", "MULTIMAGEN", "MUPRESPA", "MUSA", "MUSEBA",
    "MUTIBERUS", "MUTUA", "MUTUACTIVOS", "MUTUAL", "NAVEGADOR", "NEUMOLOGO",
    "NEURINOMA", "NEUROCIRUJANO", "NEUROLOGIA", "NEUROLOGO", "NEUROMA",
    "NEUROMEDICA", "NEUROTRAUMA", "NUCLEOPLASTIA", "NUTRICIONISTA", "OARM",
    "OBJETOS", "OFISAD", "OFTALMOLOGA", "OKS", "ONCE", "ONCOLOGIA", "ORANGE",
    "ORGACONSULTING", "ORTEPEDIA", "ORTO-MEDIMATEC", "ORTOPEDIA", "OSTEOPATA",
    "OYASAMA", "PACIENTES", "PADRON", "PALEX", "PANEL", "PAPELERIA", "PARADA",
    "PARADING", "PARAPLEGICOS", "PC", "PEDIDOS", "PEJUCA", "PEMAGON", "PET",
    "PHARMA", "PICON", "PIN", "POLICLINICO", "POP", "PORTAL", "PRENSA",
    "PREVENC", "PREVIASA", "PREVISION", "PRIM", "PRIMITIVA", "PRIVADOS", "PRL",
    "PRODISC", "PROHOSA", "PROMO-SHOP", "PROTESIS", "PRUEBAS", "PSIQUIATRA",
    "PSIQUIATRAS", "PUNCION", "QUIROFANO", "QUIROFANOS", "QUIRON",
    "RADIOTERAPIA", "RAMPA", "RASTREO", "RAYOS", "RECA", "RECALL", "REDSA",
    "REGENERA", "REHABILITACION", "REHABILITACIN", "REMPE", "RENFE",
    "REPARACION", "RESONA", "RESTAURANTE", "RIESGO", "RM", "RODILLA", "RUBER",
    "SABANAS", "SAKUSKIYA", "SALES", "SALUS", "SANITAS", "SCADA", "SECRETARIA",
    "SEGURIDAD", "SEGUROS", "SELLOS", "SERHOSA", "SERSANET", "SERVICIO",
    "SERVIDESK", "SEUR", "SILVERSTEIN", "SINTRON", "SOC", "SOFAMOR", "SONCAM",
    "SOS", "SPANAIR", "SPINALCARE", "SPINEART", "STREAKER", "STRYKER",
    "STUGERON", "SUGESA", "SULZERMEDICA", "SUMINISTROS", "SUPERMERCADO",
    "SUPERVISORA", "SURGICAL", "SYNTHES", "TARJETAS", "TAXI", "TAXIDERMIA",
    "TELEFONICA", "TELEFONO", "TELEPIZZA", "TIENDA", "TIERRA", "TIR", "TOP",
    "TRADUCTOR", "TRAFICO", "TRAMEDIC", "TRAUMATOLOGO", "TREPANO", "TRIGEMINO",
    "UECA", "ULRICH", "UMI", "UMIVALE", "UNESPA", "UNIDAD", "UNION",
    "UNIRRAQUIS", "UNITECO", "UPAM", "URGENCIAS", "UROLOGIA", "UVI", "VALVULA",
    "VALVULAS", "VIVAZ", "VON", "WACREES", "WEB", "WINTERTHUR", "ZIMMER",
    "ZIMVIE", "ZSCALER", "ZURICH", "SL", "SA", "CAIXA", "DOCTORS", "FLECHA",
    "RAZON", "IGLESIA", "INSPECTOR", "INSPECTORA", "AUTORIZACIONES", "CLAVE",
    "EMPRESAS", "CONCERTADO", "DIRECTOR", "FICHEROS", "CONDUCCION", "CONDUCIR",
    "DECESOS", "HOGAR", "SALUD", "ACCIDENTES", "PROFESIONALES", "FACTURACION",
}

PALABRAS_DIRECCION = (
    "c/", "calle ", "avda", "av.", "avenida", "pso", "paseo", "plaza", "pza",
    "pl/", "ctra", "carretera", "urb.", "camino", "ronda", "castellana",
    "velazquez", "juan bravo", "vergara", "diego de leon", "penalver",
    "nunez", "balboa", "claudio coello", "orense", "ferraz", "maldonado",
    "hermosilla", "fortuny", "padilla", "ibiza", "hortaleza", "alcala",
    "arturo soria", "gran via", "serrano", "goya", "lopez de hoyos",
    "ponzano", "modesto lafuente", "cea bermudez", "alfonso xii",
    "ramon de la cruz", "diaz porlier", "alcantara", "bustamante", "barquillo",
    "vallehermoso", "hilarion eslava", "isaac peral", "castello", "madrazo",
    "miguel angel", "martinez campos", "pradillo", "montalban", "ulises",
    "maudes", "aravaca", "pozuelo", "majadahonda", "alcobendas", "coslada",
    "madrid", "barcelona", "sevilla", "oviedo", "aviles", "asturias",
    "burgos", "leon", "toledo", "valencia", "ciudad real", "alcazar",
    "valladolid", "guadalajara", "aranjuez", "boadilla", "las matas",
    "plta", "planta", "izda", "dcha", "bajo", "nave", "edif", "local",
    "esquina", "portal", "port.", "piso", "esc.", "pta",
)


class ImportController:
    """
    Controlador unificado para importar contactos desde archivos Excel (.xlsx) o CSV (.csv).
    Incluye limpieza inteligente para la migración desde la agenda antigua (14 columnas),
    sin pérdida de información, y compatibilidad con formatos simples de 4 columnas.
    """

    MAPEO_CLASICO_14_COLS = {
        0: "nombre",
        1: "direccion",
        2: "poblacion",
        3: "telefono_1",
        4: "nota_1",
        5: "telefono_2",
        6: "nota_2",
        7: "telefono_3",
        8: "nota_3",
        9: "telefono_4",
        10: "nota_4",
        11: "observaciones",
        12: "auxiliar",
        13: "email",
    }

    def __init__(self):
        self.errores = []
        self.importados = 0

    def importar_excel(self, ruta_archivo):
        """Alias mantenido por compatibilidad: soporta tanto .xlsx como .csv."""
        return self.importar_archivo(ruta_archivo)

    def importar_archivo(self, ruta_archivo):
        """
        Importa contactos desde un archivo .xlsx o .csv aplicando limpieza y migración automática.

        Returns:
            tuple: (lista_contactos, errores, estadisticas)
        """
        self.errores = []
        self.importados = 0
        contactos = []
        omitidas = 0
        duplicados = []
        nombres_vistos = set()
        fila_idx = 0

        try:
            filas = self._leer_filas(ruta_archivo)
            mapeo_columnas = self.MAPEO_CLASICO_14_COLS
            seen_data = False
            empty_streak = 0

            for fila_idx, fila_cruda in enumerate(filas, 1):
                fila = [_limpiar_celda(c) for c in fila_cruda]

                if not any(fila):
                    if seen_data:
                        empty_streak += 1
                        if empty_streak >= 10:
                            break
                    continue

                if fila_idx == 1:
                    detectado = self._detectar_mapeo_encabezados(fila)
                    if detectado:
                        mapeo_columnas = detectado
                        continue
                    # Si la fila 1 es una cabecera legacy literal
                    if self._es_fila_cabecera(fila):
                        continue

                # Omitir cabeceras repetidas en mitad del archivo (ej. TLF_NOM, TLF_DIR...)
                if self._es_fila_cabecera(fila):
                    omitidas += 1
                    continue

                seen_data = True
                empty_streak = 0

                try:
                    contacto = self._procesar_fila(fila, mapeo_columnas)
                    if contacto:
                        clave_dup = _sin_acentos(
                            f"{contacto.nombre} {contacto.apellido_1} {contacto.apellido_2}"
                        ).lower()
                        clave_dup = re.sub(r"[^a-z0-9]+", " ", clave_dup).strip()
                        if clave_dup and clave_dup in nombres_vistos:
                            duplicados.append(
                                f"Fila {fila_idx}: {contacto.nombre} {contacto.apellido_1} {contacto.apellido_2}".strip()
                            )
                        elif clave_dup:
                            nombres_vistos.add(clave_dup)

                        contactos.append(contacto)
                        self.importados += 1
                    else:
                        omitidas += 1
                except Exception as e:
                    self.errores.append(f"Fila {fila_idx}: {str(e)}")

        except Exception as e:
            self.errores.append(f"Error al abrir archivo: {str(e)}")

        return contactos, self.errores, {
            "total_filas": fila_idx,
            "importados": self.importados,
            "omitidas": omitidas,
            "duplicados": duplicados,
            "errores": len(self.errores),
        }

    def _leer_filas(self, ruta_archivo):
        """Lee filas desde .xlsx o .csv detectando codificación y delimitador."""
        ext = os.path.splitext(ruta_archivo)[1].lower()
        if ext in (".csv", ".txt"):
            return self._leer_csv(ruta_archivo)
        return self._leer_xlsx(ruta_archivo)

    def _leer_xlsx(self, ruta_archivo):
        wb = openpyxl.load_workbook(ruta_archivo, data_only=True)
        try:
            ws = wb.active
            return list(ws.iter_rows(values_only=True))
        finally:
            wb.close()

    def _leer_csv(self, ruta_archivo):
        contenido = None
        for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
            try:
                with open(ruta_archivo, "r", encoding=enc, newline="") as f:
                    contenido = f.read()
                break
            except UnicodeDecodeError:
                continue

        if contenido is None:
            raise ValueError("No se pudo decodificar el archivo CSV.")

        primera_linea = contenido.splitlines()[0] if contenido.splitlines() else ""
        delimitador = ";" if primera_linea.count(";") > primera_linea.count(",") else ","
        lector = csv.reader(contenido.splitlines(), delimiter=delimitador)
        return list(lector)

    def _es_fila_cabecera(self, fila):
        """Detecta encabezados estándar o cabeceras legacy repetidas (TLF_NOM, TLF_DIR...)."""
        primera = _normalizar_encabezado(fila[0]) if fila else ""
        segunda = _normalizar_encabezado(fila[1]) if len(fila) > 1 else ""
        if primera in ("tlf_nom", "nombre", "name") and segunda in (
            "tlf_dir", "direccion", "telefono", "apellido", "apellido 1", "apellidos", "address"
        ):
            return True
        return False

    def _detectar_mapeo_encabezados(self, fila_encabezados):
        """Detecta dinámicamente las columnas desde los encabezados de la fila 1."""
        mapeo = {}
        tel_idx = 0
        nota_idx = 0

        for idx, celda in enumerate(fila_encabezados):
            h = _normalizar_encabezado(celda)
            if not h:
                continue

            if h in ("tlf_email",) or "email" in h or "e-mail" in h or "correo" in h or "mail" in h:
                mapeo[idx] = "email"
            elif h.startswith("tlf_tf") or "tel" in h or "movil" in h or "celular" in h or "phone" in h:
                m_num = re.search(r"([1-4])", h)
                if m_num:
                    mapeo[idx] = f"telefono_{m_num.group(1)}"
                else:
                    tel_idx += 1
                    mapeo[idx] = f"telefono_{min(tel_idx, 4)}"
            elif h.startswith("tlf_nt") or (h.startswith("nota") and "observ" not in h):
                m_num = re.search(r"([1-4])", h)
                if m_num:
                    mapeo[idx] = f"nota_{m_num.group(1)}"
                else:
                    nota_idx += 1
                    mapeo[idx] = f"nota_{min(nota_idx, 4)}"
            elif "apellido 1" in h or "apellido_1" in h or "primer apellido" in h:
                mapeo[idx] = "apellido_1"
            elif "apellido 2" in h or "apellido_2" in h or "segundo apellido" in h:
                mapeo[idx] = "apellido_2"
            elif "apellido" in h:
                mapeo[idx] = "apellidos"
            elif h == "tlf_nom" or "nombre" in h or "contacto" in h or "cliente" in h or "name" in h:
                mapeo[idx] = "nombre"
            elif h == "calle":
                mapeo[idx] = "calle"
            elif h in ("numero", "num", "nº", "no"):
                mapeo[idx] = "numero"
            elif h == "piso":
                mapeo[idx] = "piso"
            elif h == "puerta":
                mapeo[idx] = "puerta"
            elif h == "escalera":
                mapeo[idx] = "escalera"
            elif h == "tlf_dir" or "direccion" in h or "domicilio" in h or "calle" in h or "address" in h:
                mapeo[idx] = "direccion"
            elif h == "tlf_pob" or "poblacion" in h or "provincia" in h or "ciudad" in h or "localidad" in h or "municipio" in h:
                mapeo[idx] = "poblacion"
            elif h in ("cp", "c.p.", "c.p") or "codigo postal" in h:
                mapeo[idx] = "cp"
            elif h == "tlf_notas" or "observacion" in h or "comentario" in h:
                mapeo[idx] = "observaciones"
            elif h == "tlf_aux" or "auxiliar" in h or "empresa" in h or "referencia" in h:
                mapeo[idx] = "auxiliar"

        return mapeo if len(mapeo) >= 2 else None

    def _reparar_emails_partidos_en_fila(self, fila):
        """
        Recompone emails que la base de datos antigua partió entre dos columnas adyacentes
        por límite de longitud (ej: 'fyniguez@howdeniberi' + 'a.com' o 'juan.salazar  quiron' + 'salud.es').
        """
        fila_out = list(fila)
        i = 0
        while i < len(fila_out) - 1:
            actual = fila_out[i]
            siguiente = fila_out[i + 1]
            if not actual:
                i += 1
                continue

            # Buscar el siguiente índice cercano no vacío (adyacente o 1 columna vacía en medio)
            j = i + 1
            if not siguiente and i + 2 < len(fila_out) and fila_out[i + 2]:
                # Solo saltar 1 hueco si la celda actual claramente tiene '@' o parece email partido
                if "@" in actual or re.search(r"[a-zA-Z0-9._-]+\s{2,}[a-zA-Z]+$", actual):
                    j = i + 2
                    siguiente = fila_out[j]

            if siguiente:
                s_compact = re.sub(r"\s+", "", siguiente)
                es_sufijo_dominio = bool(
                    re.match(r"^[a-zA-Z0-9.-]*\.(com|es|org|net|eu|io|info|edu)$", s_compact, re.IGNORECASE)
                    or s_compact.lower() in ("s", "es", "com", "net", "org", "eu")
                )
                parece_inicio_email = (
                    ("@" in actual and not re.search(r"\.[a-zA-Z]{2,}$", actual.strip()))
                    or bool(re.search(r"[a-zA-Z0-9._-]+\s{2,}[a-zA-Z0-9.-]+$", actual))
                )
                if parece_inicio_email and es_sufijo_dominio:
                    # Unir sin espacio si estaba partido a mitad de palabra/dominio
                    combinado = actual.rstrip() + s_compact
                    fila_out[i] = combinado
                    fila_out[j] = ""
                    i = j + 1
                    continue
            i += 1
        return fila_out

    def _procesar_fila(self, fila, mapeo_columnas=None):
        """Procesa una fila limpia y construye el objeto Contacto."""
        if not any(fila):
            return None

        fila = self._reparar_emails_partidos_en_fila(fila)
        mapeo = mapeo_columnas or self.MAPEO_CLASICO_14_COLS
        datos = self._extraer_datos_completos(fila, mapeo)

        etiqueta_nombre = ""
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
            nombre, apellido_1, apellido_2, etiqueta_nombre = self._procesar_nombre_inteligente(datos["nombre"])

        # Si el nombre contenía especialidad/título (ej: "Dr. - Cirugía Plástica"), conservarlo en auxiliar/observaciones
        if etiqueta_nombre:
            if not datos["auxiliar"]:
                datos["auxiliar"] = etiqueta_nombre
            elif etiqueta_nombre.lower() not in datos["auxiliar"].lower():
                datos["observaciones_extra"].insert(0, etiqueta_nombre)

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
        """Mantiene la firma clásica de 3 valores (nombre, apellido_1, apellido_2)."""
        n, a1, a2, _ = self._procesar_nombre_inteligente(nombre_completo)
        return n, a1, a2

    def _es_entidad(self, texto_limpio):
        """Determina si el nombre corresponde a una empresa, clínica, servicio o nota y no a una persona."""
        if not texto_limpio:
            return True
        if any(ch.isdigit() for ch in texto_limpio):
            return True
        if '"' in texto_limpio or "/" in texto_limpio or ":" in texto_limpio or "@" in texto_limpio:
            return True

        norm = _sin_acentos(texto_limpio).upper()
        tokens = re.findall(r"[A-Z0-9-]+", norm)
        if not tokens:
            return True

        # Siglas con puntos tipo "A.M.A." o "A.M.A"
        if re.fullmatch(r"(?:[A-Z]\.){2,}[A-Z]?", norm.replace(" ", "")):
            return True

        # Si contiene alguna palabra clave de entidad/servicio
        for tok in tokens:
            if tok in PALABRAS_ENTIDAD:
                return True
            for sub in tok.split("-"):
                if sub in PALABRAS_ENTIDAD:
                    return True

        return False

    def _procesar_nombre_inteligente(self, nombre_bruto):
        """
        Separa inteligentemente personas en (nombre, apellido_1, apellido_2, etiqueta_extra),
        conservando empresas, hospitales, departamentos y notas íntegros en `nombre`.
        """
        if not nombre_bruto:
            return "", "", "", ""

        texto = re.sub(r"\s+", " ", str(nombre_bruto)).strip()
        if not texto:
            return "", "", "", ""

        # Extraer anotaciones entre paréntesis (p. ej. "(CIRUGÍA PLÁSTICA)", "(OTORRINO)")
        etiquetas = []
        def _capturar_parentesis(m):
            contenido = m.group(1).strip()
            if contenido:
                etiquetas.append(contenido)
            return " "

        sin_par = re.sub(r"\(([^)]*)\)", _capturar_parentesis, texto)
        # Cerrar paréntesis huérfano al final (ej: "NEUROCIRUJANO)" o "CARDIOLOGO)")
        sin_par = re.sub(r"\)\s*$", "", sin_par)
        sin_par = re.sub(r"\s+", " ", sin_par).strip(" ,.-:")

        # Si ya parece una entidad/hospital/servicio, conservar el nombre íntegro sin trocear
        if self._es_entidad(texto) or self._es_entidad(sin_par):
            return self._formatear_nombre_entidad(texto), "", "", ""

        # Detectar y extraer títulos profesionales (DR., DRA., PROF., ABOGADA, SR., DON...)
        titulo_detectado = ""
        patrones_titulo = [
            (r"\bDRA\.?\b", "Dra."),
            (r"\bDR\.?\b", "Dr."),
            (r"\bDOCTOR\.?\b", "Dr."),
            (r"\bDOCTORA\.?\b", "Dra."),
            (r"\bPROFESOR\b", "Prof."),
            (r"\bPROF\.?\b", "Prof."),
            (r"\bABOGADA\b", "Abogada"),
            (r"\bABOGADO\b", "Abogado"),
            (r"\bING\.?\b", "Ing."),
            (r"\bLIC\.?\b", "Lic."),
            (r"\bSRA\.?\b", "Sra."),
            (r"\bSR\.?\b", "Sr."),
            (r"\bDON\b", "Don"),
        ]
        base = sin_par
        for patron, etiqueta in patrones_titulo:
            if re.search(patron, base, flags=re.IGNORECASE):
                if not titulo_detectado:
                    titulo_detectado = etiqueta
                base = re.sub(patron, "", base, flags=re.IGNORECASE)

        base = re.sub(r"\s*,\s*", ", ", base)
        base = re.sub(r"(?:,\s*)+$", "", base)
        base = re.sub(r"^(?:,\s*)+", "", base)
        base = re.sub(r"\s+", " ", base).strip(" ,.-:")

        if not base:
            return self._formatear_nombre_entidad(texto), "", "", ""

        etiqueta_final = " - ".join(
            p for p in ([titulo_detectado] + [capitalizar_texto(e) for e in etiquetas]) if p
        )

        # Caso 1: Formato con coma "APELLIDO1 [APELLIDO2], NOMBRE"
        if "," in base:
            izquierda, derecha = [p.strip() for p in base.split(",", 1)]
            if izquierda and derecha:
                ap1, ap2 = self._dividir_apellidos(izquierda)
                return capitalizar_texto(derecha), ap1, ap2, etiqueta_final
            base = izquierda or derecha

        # Caso 2: Una sola palabra restante (ej. "ABREU, DR." -> "Dr. Abreu"; "ALINA" -> "Alina")
        palabras = base.split()
        if len(palabras) == 1:
            if titulo_detectado:
                return f"{titulo_detectado} {capitalizar_texto(palabras[0])}", "", "", " - ".join(
                    capitalizar_texto(e) for e in etiquetas
                )
            return capitalizar_texto(palabras[0]), "", "", etiqueta_final

        # Caso 3: 2 o más palabras sin coma -> detectar si empieza por nombre o termina en nombre
        tokens_norm = [_sin_acentos(p).upper().strip(".") for p in palabras]
        empieza_por_nombre = tokens_norm[0] in NOMBRES_ESPANOLES
        termina_en_nombre = tokens_norm[-1] in NOMBRES_ESPANOLES

        # Detectar nombre compuesto al final (ej: "GARCIA LOPEZ JOSE MANUEL", "VEGA JOSE ANTONIO")
        if termina_en_nombre and not empieza_por_nombre:
            if len(tokens_norm) >= 3 and tokens_norm[-2] in NOMBRES_ESPANOLES:
                nombre_str = " ".join(palabras[-2:])
                apellidos_str = " ".join(palabras[:-2])
            else:
                nombre_str = palabras[-1]
                apellidos_str = " ".join(palabras[:-1])
            ap1, ap2 = self._dividir_apellidos(apellidos_str)
            return capitalizar_texto(nombre_str), ap1, ap2, etiqueta_final

        # Detectar nombre compuesto al principio (ej: "JOSE LUIS VELASCO", "ANA MARIA GARCIA")
        if empieza_por_nombre:
            if len(tokens_norm) >= 3 and tokens_norm[1] in NOMBRES_ESPANOLES:
                nombre_str = " ".join(palabras[:2])
                apellidos_str = " ".join(palabras[2:])
            else:
                nombre_str = palabras[0]
                apellidos_str = " ".join(palabras[1:])
            ap1, ap2 = self._dividir_apellidos(apellidos_str)
            return capitalizar_texto(nombre_str), ap1, ap2, etiqueta_final

        # Si tenía título de doctor/profesor pero ningún nombre reconocido (ej: "ALVAREZ SALA DR." -> dos apellidos sin pila)
        if titulo_detectado:
            ap1, ap2 = self._dividir_apellidos(base)
            return f"{titulo_detectado} {ap1}".strip(), ap2, "", " - ".join(
                capitalizar_texto(e) for e in etiquetas
            )

        # Fallback natural para nombres de 2-3 palabras sin título ni palabras de entidad
        if len(palabras) == 2:
            return capitalizar_texto(palabras[0]), capitalizar_texto(palabras[1]), "", etiqueta_final
        if len(palabras) == 3:
            return capitalizar_texto(palabras[0]), capitalizar_texto(palabras[1]), capitalizar_texto(palabras[2]), etiqueta_final

        # 4+ palabras sin nombre propio conocido -> probablemente entidad o frase; dejar intacto en nombre
        return self._formatear_nombre_entidad(texto), "", "", ""

    def _dividir_apellidos(self, texto_apellidos):
        """Divide apellidos respetando partículas compuestas ('De La', 'Del', 'San')."""
        palabras = texto_apellidos.split()
        if not palabras:
            return "", ""
        if len(palabras) == 1:
            return capitalizar_texto(palabras[0]), ""

        # Agrupar partículas con el apellido siguiente
        grupos = []
        buf = []
        for p in palabras:
            p_norm = _sin_acentos(p).upper()
            buf.append(p)
            if p_norm not in PARTICULAS_APELLIDO:
                grupos.append(" ".join(buf))
                buf = []
        if buf:
            if grupos:
                grupos[-1] = f"{grupos[-1]} {' '.join(buf)}"
            else:
                grupos.append(" ".join(buf))

        if len(grupos) == 1:
            return capitalizar_texto(grupos[0]), ""
        return capitalizar_texto(grupos[0]), capitalizar_texto(" ".join(grupos[1:]))

    def _formatear_nombre_entidad(self, texto):
        """Limpia espacios múltiples conservando siglas legibles en entidades."""
        limpio = re.sub(r"\s+", " ", texto).strip()
        if limpio.isupper() and len(limpio) > 6 and " " in limpio:
            siglas = {"RUBER", "ASISA", "ADESLAS", "CEMTRO", "FREMAP", "SANITAS", "UNITECO", "MAPFRE", "QUIRON"}
            def _cap_palabra(m):
                w = m.group(0)
                if len(w) <= 3 or w in siglas:
                    return w
                return w[0] + w[1:].lower()
            return re.sub(r"[A-ZÁÉÍÓÚÜÑ]+", _cap_palabra, limpio)
        return limpio

    def _parece_direccion_postal(self, texto):
        """Determina si un texto de Dirección/Población es realmente una dirección postal y no un teléfono/email/nota."""
        if not texto:
            return False
        t_low = _sin_acentos(texto).lower().strip()

        # Descartar si es claramente email, IBAN, CIF, clave o solo teléfono
        if "@" in t_low or re.search(r"\bES\s?\d{2}\s?\d{4}", texto, re.IGNORECASE):
            return False
        if any(k in t_low for k in ("usuario", "contrase", "clave", "password", "pass.", "cif", "dni", "nif", "poliza", "swift", "/año")):
            return False
        # Si quitando teléfonos y separadores apenas queda nada, no es dirección
        sin_tels = re.sub(r"[\+\d\s\-\./()]", "", texto)
        if len(sin_tels) < 3:
            return False

        # Señales claras de dirección postal
        if re.search(r"\b\d{5}\b", t_low):
            return True
        if any(p in t_low for p in PALABRAS_DIRECCION):
            return True
        # Patrón clásico "NombreCalle, 12" o "NombreCalle 12 - 3º"
        if re.search(r"[a-z]{3,},?\s+\d{1,3}(?:\s*[-ºª°]|\b)", t_low):
            # Asegurar que no es "NombrePersona 612345678" ni "ext. 302"
            if not re.search(r"\b\d{6,}\b", t_low) and "ext" not in t_low and "busca" not in t_low:
                return True

        return False

    def _extraer_datos_completos(self, fila, mapeo_columnas=None):
        """Extrae teléfonos, extensiones, notas emparejadas, emails, direcciones y observaciones sin pérdida."""
        mapeo = mapeo_columnas or self.MAPEO_CLASICO_14_COLS
        datos = {
            "nombre": "",
            "apellido_1": "",
            "apellido_2": "",
            "apellidos": "",
            "pares_telefono": [],  # lista de (telefono, nota)
            "emails": [],
            "direcciones": [],
            "calle": "",
            "numero": "",
            "piso": "",
            "puerta": "",
            "escalera": "",
            "poblacion": "",
            "cp": "",
            "observaciones": "",
            "observaciones_extra": [],
            "auxiliar": "",
        }

        # Recolectar primero los pares (telefono_i, nota_i) para mantener su asociación exacta
        slots_tel = {}
        slots_nota = {}

        for idx, valor_str in enumerate(fila):
            if not valor_str:
                continue

            tipo = mapeo.get(idx, "desconocido")

            # Emails en cualquier columna (incluidos emails con espacios tipo 'user   dominio.com')
            for em in self._extraer_emails(valor_str):
                if em not in datos["emails"]:
                    datos["emails"].append(em)

            if tipo == "nombre" and not datos["nombre"]:
                datos["nombre"] = valor_str
            elif tipo == "apellido_1":
                datos["apellido_1"] = valor_str
            elif tipo == "apellido_2":
                datos["apellido_2"] = valor_str
            elif tipo == "apellidos":
                datos["apellidos"] = valor_str
            elif tipo.startswith("telefono_"):
                slot = int(tipo.split("_")[1])
                slots_tel[slot] = valor_str
            elif tipo.startswith("nota_"):
                slot = int(tipo.split("_")[1])
                slots_nota[slot] = valor_str
            elif tipo == "calle":
                datos["calle"] = valor_str
            elif tipo == "numero":
                datos["numero"] = valor_str
            elif tipo == "piso":
                datos["piso"] = valor_str
            elif tipo == "puerta":
                datos["puerta"] = valor_str
            elif tipo == "escalera":
                datos["escalera"] = valor_str
            elif tipo == "direccion":
                # Extraer teléfonos si vinieron en Dirección (muy frecuente en la agenda antigua)
                tels_en_dir = self._extraer_telefonos(valor_str, permitir_cortos=False)
                for t in tels_en_dir:
                    self._agregar_par_telefono(datos["pares_telefono"], t, "")
                if self._parece_direccion_postal(valor_str):
                    datos["direcciones"].append(valor_str)
                else:
                    # Conservar el contenido en observaciones para no perder nada
                    if not self._es_solo_telefono_o_email(valor_str, tels_en_dir, datos["emails"]):
                        datos["observaciones_extra"].append(valor_str)
            elif tipo == "poblacion":
                tels_en_pob = self._extraer_telefonos(valor_str, permitir_cortos=False)
                for t in tels_en_pob:
                    self._agregar_par_telefono(datos["pares_telefono"], t, "")
                if self._parece_direccion_postal(valor_str):
                    datos["poblacion"] = f"{datos['poblacion']} {valor_str}".strip()
                else:
                    if not self._es_solo_telefono_o_email(valor_str, tels_en_pob, datos["emails"]):
                        datos["observaciones_extra"].append(valor_str)
            elif tipo == "cp":
                datos["cp"] = valor_str
            elif tipo == "observaciones":
                datos["observaciones"] = valor_str
                # Extraer teléfonos sueltos solo si hacen falta (se añaden al final si sobran huecos)
            elif tipo == "auxiliar":
                datos["auxiliar"] = valor_str
            elif tipo == "email":
                # Si la columna email contiene algo más además del email (ej. 'olga secre 636181962 otorresb@fcc.es')
                tels_em = self._extraer_telefonos(valor_str, permitir_cortos=False)
                for t in tels_em:
                    self._agregar_par_telefono(datos["pares_telefono"], t, "")
                if not self._es_solo_telefono_o_email(valor_str, tels_em, datos["emails"]):
                    datos["observaciones_extra"].append(valor_str)

        # Procesar slots explícitos 1..4 con prioridad, emparejando cada teléfono con su nota
        pares_prioritarios = []
        for slot in range(1, 5):
            raw_tel = slots_tel.get(slot, "")
            raw_nota = slots_nota.get(slot, "")

            if not raw_tel and not raw_nota:
                continue

            # Ignorar notas basura que son solo '-' o '/'
            nota_limpia = "" if raw_nota.strip() in ("-", "/", ".", "--", "///", "/.") else raw_nota.strip()

            if raw_tel:
                tels = self._extraer_telefonos(raw_tel, permitir_cortos=True)
                if tels:
                    # Detectar sufijo de extensión tipo '915645454-5763'
                    m_ext = re.search(r"\b\d{9}\s*-\s*(\d{2,5})\b", raw_tel)
                    extra_ext = f"ext. {m_ext.group(1)}" if m_ext else ""
                    nota_comb = " ".join(p for p in (nota_limpia, extra_ext) if p).strip()
                    pares_prioritarios.append((tels[0], nota_comb))
                    for t_extra in tels[1:]:
                        pares_prioritarios.append((t_extra, ""))
                    # Si raw_tel además tenía texto descriptivo (ej. 'Laura 888111' o '914069686 Analisis clinicos')
                    resto = self._texto_restante_sin_telefonos(raw_tel)
                    if resto and resto.lower() not in nota_comb.lower():
                        if not nota_comb:
                            pares_prioritarios[-len(tels)] = (tels[0], resto)
                        else:
                            datos["observaciones_extra"].append(f"{resto} ({tels[0]})")
                else:
                    # No era un teléfono (ej. un nombre, email o dirección mal ubicada) -> no perderlo
                    combinado = " ".join(p for p in (raw_tel, nota_limpia) if p).strip()
                    if combinado and not self._es_solo_telefono_o_email(combinado, [], datos["emails"]):
                        datos["observaciones_extra"].append(combinado)
            elif nota_limpia:
                # Había nota sin teléfono en este slot -> extraer teléfono si contiene uno o guardar en observaciones
                tels_en_nota = self._extraer_telefonos(nota_limpia, permitir_cortos=False)
                if tels_en_nota:
                    resto = self._texto_restante_sin_telefonos(nota_limpia)
                    pares_prioritarios.append((tels_en_nota[0], resto))
                elif not self._es_solo_telefono_o_email(nota_limpia, [], datos["emails"]):
                    datos["observaciones_extra"].append(nota_limpia)

        # Combinar: primero los teléfonos de columnas Teléfono 1..4, luego los rescatados de Dirección/Población
        todos_pares = []
        for t, n in pares_prioritarios + datos["pares_telefono"]:
            self._agregar_par_telefono(todos_pares, t, n)

        # Si hay más de 4 teléfonos, mover los excedentes a observaciones para no perder ninguno
        if len(todos_pares) > 4:
            for t_extra, n_extra in todos_pares[4:]:
                etq = f"{t_extra} ({n_extra})" if n_extra else t_extra
                datos["observaciones_extra"].append(f"Tel. adicional: {etq}")

        datos["pares_telefono"] = todos_pares[:4]
        return datos

    def _agregar_par_telefono(self, lista_pares, telefono, nota):
        digitos_nuevo = telefono.lstrip("+")
        for idx, (t_exist, n_exist) in enumerate(lista_pares):
            if t_exist.lstrip("+") == digitos_nuevo:
                if nota and not n_exist:
                    lista_pares[idx] = (t_exist, nota)
                return
        lista_pares.append((telefono, nota))

    def _es_solo_telefono_o_email(self, texto, telefonos, emails):
        """Indica si el texto no aporta información adicional más allá de los teléfonos/emails ya extraídos."""
        limpio = texto
        for em in emails:
            limpio = re.sub(re.escape(em), "", limpio, flags=re.IGNORECASE)
        limpio = re.sub(r"[\+\d\s\-\./(),:;]", "", limpio)
        return len(limpio) < 2

    def _texto_restante_sin_telefonos(self, texto):
        resto = re.sub(r"\+?\d[\d\s\-\./]{5,}\d", " ", texto)
        resto = re.sub(r"\b\d{3,6}\b", " ", resto)
        resto = re.sub(r"\s+", " ", resto).strip(" ,-/:;()")
        return resto if len(resto) >= 2 else ""

    def _extraer_telefonos(self, texto, permitir_cortos=False):
        """
        Extrae teléfonos estándar (9–15 dígitos, incluidos internacionales '+34' y '00-49-...')
        y, cuando `permitir_cortos=True`, también extensiones/números cortos de 4–8 dígitos.
        """
        if not texto:
            return []

        # Evitar falsos positivos de fechas ISO ('2025-02-02'), IBANs o notación científica
        texto_limpio = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " ", texto)
        texto_limpio = re.sub(r"\bES\s?\d{2}(?:\s?\d{4}){4,5}\b", " ", texto_limpio, flags=re.IGNORECASE)
        texto_limpio = re.sub(r"\d+\.\d+e\+\d+", " ", texto_limpio, flags=re.IGNORECASE)

        telefonos = []
        patrones = [
            r"\+\d{1,3}[\s\-\.]?\d(?:[\s\-\.]?\d){8,12}\b",         # Internacional (+34 ...)
            r"\b00[\s\-]?\d{2}[\s\-]?\d{2,3}[\s\-]?\d{5,9}\b",      # Internacional (00-49-...)
            r"\b\d{2,3}[\s\-\.]\d{3}[\s\-\.]\d{2}[\s\-\.]\d{2}\b",  # 91 345 94 10
            r"\b\d{2,3}[\s\-\.]\d{2}[\s\-\.]\d{2}[\s\-\.]\d{2}\b",  # 629 02 04 99
            r"\b\d{3}[\s\-\.]\d{3}[\s\-\.]\d{3}\b",                 # 612 345 678
            r"\b\d{2,3}[\s\-]\d{6,7}\b",                            # 91-4355282
            r"\b\d{9,15}\b",                                        # 9–15 dígitos seguidos
        ]

        texto_restante = texto_limpio
        for patron in patrones:
            for match in re.finditer(patron, texto_restante):
                bruto = match.group()
                tiene_mas = bruto.strip().startswith("+")
                digitos = re.sub(r"[^\d]", "", bruto)
                if 9 <= len(digitos) <= 15:
                    norm = f"+{digitos}" if tiene_mas else digitos
                    if digitos not in [t.lstrip("+") for t in telefonos]:
                        telefonos.append(norm)
            texto_restante = re.sub(patron, " ", texto_restante)

        # Extensiones hospitalarias / números antiguos de 4–8 dígitos en columnas de teléfono
        if permitir_cortos and not telefonos:
            for match in re.finditer(r"\b\d{4,8}\b", texto_restante):
                digitos = match.group()
                # Descartar años sueltos tipo 2012-2026 si el texto contiene palabras de contrato/fecha
                if len(digitos) == 4 and digitos.startswith(("19", "20")) and any(
                    k in texto.lower() for k in ("oct", "nov", "dic", "ene", "feb", "mar", "abr", "contrato", "baja")
                ):
                    continue
                if digitos not in [t.lstrip("+") for t in telefonos]:
                    telefonos.append(digitos)

        return telefonos

    def _extraer_emails(self, texto):
        """Extrae emails válidos e intenta reparar emails con espacios antes del dominio o TLD."""
        if not texto:
            return []

        emails = []

        # Reparar casos como 'proveedores@unionmadrilena. Es' o 'angelamogu22@hotmail. com'
        reparado = re.sub(r"@([A-Za-z0-9.-]+)\.\s+([A-Za-z]{2,})\b", r"@\1.\2", texto)
        # Reparar 'usuario-arroba. dominio.com'
        reparado = re.sub(r"([A-Za-z0-9._%+-]+)-arroba\.?\s+([A-Za-z0-9.-]+\.[A-Za-z]{2,})\b", r"\1@\2", reparado, flags=re.IGNORECASE)
        # Reparar 'usuario   dominio.com' (2+ espacios sustituyendo '@')
        reparado = re.sub(
            r"\b([A-Za-z0-9._%+-]+)\s{2,}([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.(?:com|es|org|net|eu|io))\b",
            r"\1@\2",
            reparado,
            flags=re.IGNORECASE,
        )

        patron_email = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
        for match in re.findall(patron_email, reparado, re.IGNORECASE):
            email_norm = match.lower()
            if email_norm not in emails:
                emails.append(email_norm)

        return emails

    def _crear_direccion_inteligente(self, datos):
        """Construye Direccion usando campos explícitos si existen o extrayéndolos de Dirección/Población."""
        # Si vienen columnas explícitas de una exportación estructurada, usarlas directamente
        if any(datos.get(k) for k in ("calle", "numero", "piso", "puerta", "escalera")):
            return Direccion(
                calle=datos.get("calle") or "",
                numero=datos.get("numero") or "",
                piso=datos.get("piso") or "",
                puerta=datos.get("puerta") or "",
                escalera=datos.get("escalera") or "",
                cp=datos.get("cp") or "",
                provincia=datos.get("poblacion") or "",
            )

        texto_direccion = " ".join(datos["direcciones"]).strip()
        poblacion = (datos.get("poblacion") or "").strip()
        cp = (datos.get("cp") or "").strip()
        provincia = ""

        # Limpiar emails o teléfonos incrustados dentro de una dirección postal
        for em in datos["emails"]:
            texto_direccion = re.sub(re.escape(em), "", texto_direccion, flags=re.IGNORECASE)
            poblacion = re.sub(re.escape(em), "", poblacion, flags=re.IGNORECASE)
        texto_direccion = re.sub(r"\b\d{2,3}[\s\-]?\d{3}[\s\-]?\d{2,3}[\s\-]?\d{2}\b", "", texto_direccion).strip(" ,-")
        poblacion = re.sub(r"\b\d{2,3}[\s\-]?\d{3}[\s\-]?\d{2,3}[\s\-]?\d{2}\b", "", poblacion).strip(" ,-")

        # Si Dirección estaba vacía pero Población contiene una calle con número/piso, promoverla a dirección
        if not texto_direccion and poblacion and re.search(
            r"(?:c/|calle|avda|pso|plaza|pza|ctra|,\s*\d{1,3}\b|\d{1,2}\s*[ºª°])",
            poblacion,
            re.IGNORECASE,
        ):
            texto_direccion = poblacion
            poblacion = ""

        if poblacion:
            cp_pob = re.search(r"\b\d{5}\b", poblacion)
            if cp_pob and not cp:
                cp = cp_pob.group()
                poblacion = poblacion.replace(cp, "").strip(" ,-()")
            provincia = re.sub(r"\s+", " ", poblacion).strip(" ,-")

        calle = ""
        numero = ""
        piso = ""
        puerta = ""
        escalera = ""

        if texto_direccion:
            cp_match = re.search(r"\b\d{5}\b", texto_direccion)
            if cp_match:
                if not cp:
                    cp = cp_match.group()
                despues_cp = texto_direccion[cp_match.end():].strip(" ,-()")
                if despues_cp and not provincia:
                    provincia = despues_cp
                texto_direccion = texto_direccion[:cp_match.start()].strip(" ,-")

            piso_match = re.search(r"(\d{1,2})\s*(?:º|ª|°)\s*(?:piso|plta\.?|planta|p\.?)?", texto_direccion, re.IGNORECASE)
            if piso_match:
                piso = piso_match.group(1)

            puerta_match = re.search(r"(?:puerta|pta\.?)\s*([A-Za-z0-9]+)", texto_direccion, re.IGNORECASE)
            if puerta_match:
                puerta = puerta_match.group(1)

            escalera_match = re.search(r"(?:escalera|esc\.?)\s*([A-Za-z0-9]+)", texto_direccion, re.IGNORECASE)
            if escalera_match:
                escalera = escalera_match.group(1)

            numero_match = re.search(
                r"\b(\d{1,4})\b(?!\s*(?:º|ª|°|piso|plta|planta|p\b|pta|puerta|esc|escalera|cp|provincia))",
                texto_direccion,
                re.IGNORECASE,
            )
            if numero_match:
                numero = numero_match.group(1)

            calle = texto_direccion
            calle = re.sub(r"(?:puerta|pta\.?)\s*[A-Za-z0-9]+", "", calle, flags=re.IGNORECASE)
            calle = re.sub(r"(?:escalera|esc\.?)\s*[A-Za-z0-9]+", "", calle, flags=re.IGNORECASE)
            calle = re.sub(r"\b\d{1,2}\s*(?:º|ª|°)\s*(?:piso|plta\.?|planta|p\.?)?", "", calle, flags=re.IGNORECASE)
            if numero:
                calle = re.sub(rf"\b{re.escape(numero)}\b", "", calle, count=1)
            calle = re.sub(r"[,;\s]*-[,;\s]*", " ", calle)
            calle = re.sub(r"\s*,\s*", ", ", calle)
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
        """Crea InfoContactos combinando teléfonos emparejados, emails y observaciones sin pérdida."""
        pares = datos["pares_telefono"]

        def _get_par(i):
            if i < len(pares):
                t, n = pares[i]
                return t or None, n or None
            return None, None

        t1, n1 = _get_par(0)
        t2, n2 = _get_par(1)
        t3, n3 = _get_par(2)
        t4, n4 = _get_par(3)

        email = datos["emails"][0] if datos["emails"] else None

        obs_partes = []
        if datos["observaciones"]:
            obs_partes.append(datos["observaciones"])
        # Si hay emails adicionales, conservarlos en observaciones
        if len(datos["emails"]) > 1:
            obs_partes.append("Otros emails: " + ", ".join(datos["emails"][1:]))
        for extra in datos["observaciones_extra"]:
            if extra and extra not in obs_partes:
                obs_partes.append(extra)

        observaciones = " | ".join(obs_partes)

        return InfoContactos(
            email=email,
            telefono_1=t1,
            telefono_2=t2,
            telefono_3=t3,
            telefono_4=t4,
            nota_1=n1,
            nota_2=n2,
            nota_3=n3,
            nota_4=n4,
            observaciones=observaciones,
            auxiliar=datos["auxiliar"],
        )
