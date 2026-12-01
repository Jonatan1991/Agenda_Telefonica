import re
from utils.formateadores import normalizar_telefono, capitalizar_texto

# ==========================================
# VALIDACIONES DE LA AGENDA
# ==========================================


def validar_nombre(nombre):
    """Valida que el nombre tenga al menos 2 caracteres."""
    if not nombre or len(str(nombre).strip()) < 2:
        raise ValueError("El nombre debe tener al menos 2 caracteres")

    return capitalizar_texto(nombre)


def validar_telefono(telefono):
    """
    Valida que el teléfono o extensión tenga entre 3 y 15 dígitos
    y lo normaliza para mantener un formato uniforme.
    """
    telefono = normalizar_telefono(telefono)

    if telefono.startswith("+"):
        numero = telefono[1:]
    else:
        numero = telefono

    if not numero.isdigit():
        raise ValueError("El teléfono solo puede contener números")

    if len(numero) < 3 or len(numero) > 15:
        raise ValueError("El teléfono o extensión debe tener entre 3 y 15 dígitos")

    return telefono


def validar_email(email):
    """Valida el formato de un email."""
    if not email or len(str(email).strip()) == 0:
        raise ValueError("El email no puede estar vacío")

    email_limpio = str(email).strip()
    patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

    if not re.match(patron, email_limpio):
        raise ValueError("Escriba un email válido, ej: correo@dominio.com")

    return email_limpio


def validar_apellido(apellido, obligatorio=False):
    """Valida que el apellido tenga al menos 2 caracteres si se proporciona."""
    texto = str(apellido).strip() if apellido else ""
    if not texto:
        if obligatorio:
            raise ValueError("El apellido debe tener al menos 2 caracteres")
        return ""

    if len(texto) < 2:
        raise ValueError("El apellido debe tener al menos 2 caracteres")

    return capitalizar_texto(texto)
