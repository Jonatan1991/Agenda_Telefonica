import re


def normalizar_telefono(telefono):
    """
    Elimina espacios, guiones y paréntesis del teléfono.
    """
    if not telefono:
        return ""
    telefono = str(telefono).strip()
    telefono = re.sub(r"[ \-()]", "", telefono)
    return telefono


def capitalizar_texto(texto):
    """
    Capitaliza el texto de forma segura (acepta None o vacío).
    """
    if not texto:
        return ""
    return str(texto).strip().title()
