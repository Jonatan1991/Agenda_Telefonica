import json
import os

from utils.validaciones import validar_email, validar_nombre, validar_telefono, validar_apellido
from models.contacto_models import Contacto


class AgendaTelefonica:
    def __init__(self, archivo_datos="data/bd_agenda.json"):
        self.archivo_datos = archivo_datos
        self.contactos = {}
        self.ultimo_id = 0
        self.cargar_contactos()

    # ========================================================
    # MÉTODOS DE PERSISTENCIA (JSON)
    # ========================================================
    def cargar_contactos(self):
        """Carga los contactos desde el archivo JSON.
        Si no existe o está vacío/corrupto, inicia una agenda vacía.
        """
        if not os.path.exists(self.archivo_datos):
            self.contactos = {}
            self.ultimo_id = 0
            return

        with open(self.archivo_datos, "r", encoding="utf-8") as archivo:
            try:
                datos = json.load(archivo)
                self.contactos = datos if isinstance(datos, dict) else {}
                self.ultimo_id = self._obtener_ultimo_id()
            except json.JSONDecodeError:
                self.contactos = {}
                self.ultimo_id = 0

    def guardar(self):
        """Guarda los contactos actuales en el archivo JSON creando la carpeta si no existe."""
        directorio = os.path.dirname(self.archivo_datos)
        if directorio:
            os.makedirs(directorio, exist_ok=True)
        with open(self.archivo_datos, "w", encoding="utf-8") as archivo:
            json.dump(self.contactos, archivo, indent=4, ensure_ascii=False)

    def _obtener_ultimo_id(self):
        """Obtiene el ID numérico más alto existente."""
        if not self.contactos:
            return 0
        ids_numericos = [int(i) for i in self.contactos.keys() if str(i).isdigit()]
        return max(ids_numericos) if ids_numericos else 0

    def _validar_contacto(self, contacto: Contacto):
        """Valida y normaliza los campos de un contacto antes de guardarlo."""
        contacto.nombre = validar_nombre(contacto.nombre)
        contacto.apellido_1 = validar_apellido(contacto.apellido_1, obligatorio=False)
        contacto.apellido_2 = validar_apellido(contacto.apellido_2, obligatorio=False)
        if contacto.info_contactos:
            info = contacto.info_contactos
            info.telefono_1 = validar_telefono(info.telefono_1) if (info.telefono_1 and str(info.telefono_1).strip()) else None
            info.telefono_2 = validar_telefono(info.telefono_2) if (info.telefono_2 and str(info.telefono_2).strip()) else None
            info.telefono_3 = validar_telefono(info.telefono_3) if (info.telefono_3 and str(info.telefono_3).strip()) else None
            info.telefono_4 = validar_telefono(info.telefono_4) if (info.telefono_4 and str(info.telefono_4).strip()) else None
            info.email = validar_email(info.email) if (info.email and str(info.email).strip()) else None

    # ========================================================
    # CRUD
    # ========================================================
    def agregar_contacto(self, contacto: Contacto):
        """Valida y añade un nuevo contacto generando un ID único."""
        self._validar_contacto(contacto)

        self.ultimo_id += 1
        id_contacto = str(self.ultimo_id)
        self.contactos[id_contacto] = contacto.to_dict()

        self.guardar()
        return id_contacto

    def agregar_contacto_sin_validaciones(self, contacto: Contacto, guardar=True):
        """Añade un nuevo contacto sin aplicar validaciones (usado para importación)."""
        self.ultimo_id += 1
        id_contacto = str(self.ultimo_id)

        self.contactos[id_contacto] = contacto.to_dict()

        if guardar:
            self.guardar()
        return id_contacto

    def buscar_por_nombre(self, nombre):
        """Devuelve un diccionario con los contactos cuyo nombre o apellidos contienen el texto dado."""
        texto = (nombre or "").strip().lower()
        resultados = {}
        for id_contacto, datos in self.contactos.items():
            nombre_completo = " ".join(
                p for p in (
                    datos.get("nombre"),
                    datos.get("apellido_1"),
                    datos.get("apellido_2"),
                ) if p
            ).lower()
            if texto in nombre_completo:
                resultados[id_contacto] = datos
        return resultados

    def obtener_todos(self):
        """Devuelve todos los contactos."""
        return self.contactos

    def mostrar_contactos(self, contactos=None):
        """Imprime una lista de contactos en consola."""
        if contactos is None:
            contactos = self.contactos

        if not contactos:
            print("La agenda está vacía o no hay coincidencias.")
            return

        print("\nLista de contactos")
        print("-" * 30)

        for id_contacto, datos in contactos.items():
            datos = datos or {}
            print(f"ID: {id_contacto}")
            print(f"Nombre: {datos.get('nombre') or ''}")
            print(f"Apellido 1: {datos.get('apellido_1') or ''}")
            print(f"Apellido 2: {datos.get('apellido_2') or ''}")
            print("Dirección:")
            dir_ = datos.get("direccion") or {}
            print(f"  Calle: {dir_.get('calle') or ''}")
            print(f"  Número: {dir_.get('numero') or ''}")
            print(f"  Piso: {dir_.get('piso') or ''}")
            print(f"  Puerta: {dir_.get('puerta') or ''}")
            print(f"  Escalera: {dir_.get('escalera') or ''}")
            print(f"  CP: {dir_.get('cp') or ''}")
            print(f"  Provincia: {dir_.get('provincia') or ''}")
            print("Datos de contacto:")
            info_ = datos.get("info_contactos") or {}
            print(f"  Email: {info_.get('email') or ''}")
            print(f"  Teléfono 1: {info_.get('telefono_1') or ''}")
            print(f"  Nota 1: {info_.get('nota_1') or ''}")
            print(f"  Teléfono 2: {info_.get('telefono_2') or ''}")
            print(f"  Nota 2: {info_.get('nota_2') or ''}")
            print(f"  Teléfono 3: {info_.get('telefono_3') or ''}")
            print(f"  Nota 3: {info_.get('nota_3') or ''}")
            print(f"  Teléfono 4: {info_.get('telefono_4') or ''}")
            print(f"  Nota 4: {info_.get('nota_4') or ''}")
            print(f"  Observaciones: {info_.get('observaciones') or ''}")
            print(f"  Auxiliar: {info_.get('auxiliar') or ''}")
            print("-" * 30)

    def editar_contacto(self, id_contacto, contacto: Contacto):
        """Edita un contacto existente tras validarlo."""
        if id_contacto not in self.contactos:
            return False

        self._validar_contacto(contacto)
        self.contactos[id_contacto] = contacto.to_dict()

        self.guardar()
        return True

    def eliminar_contacto(self, id_contacto):
        """Elimina un contacto por ID."""
        if id_contacto not in self.contactos:
            return False

        del self.contactos[id_contacto]
        self.guardar()
        return True
