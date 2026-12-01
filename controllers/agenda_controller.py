from models.agenda_models import AgendaTelefonica
from models.contacto_models import Contacto
from controllers.import_controller import ImportController
from controllers.export_controller import ExportController


class AgendaController:

    def __init__(self):
        self.agenda = AgendaTelefonica()

    def agregar_contacto(self, contacto: Contacto):
        return self.agenda.agregar_contacto(contacto)

    def obtener_contactos(self):
        return self.agenda.obtener_todos()

    def buscar_contacto(self, nombre):
        return self.agenda.buscar_por_nombre(nombre)

    def editar_contacto(self, id_contacto, contacto: Contacto):
        return self.agenda.editar_contacto(id_contacto, contacto)

    def eliminar_contacto(self, id_contacto):
        return self.agenda.eliminar_contacto(id_contacto)

    def importar_contactos_excel(self, ruta_archivo):
        """
        Importa contactos desde un archivo Excel (.xlsx) o CSV (.csv),
        ejecutando automáticamente la limpieza/migración de datos y
        guardando el archivo JSON una sola vez al finalizar.
        """
        import_controller = ImportController()
        contactos, errores, estadisticas = import_controller.importar_archivo(ruta_archivo)

        contactos_agregados = 0
        errores_agregado = []

        for contacto in contactos:
            try:
                self.agenda.agregar_contacto_sin_validaciones(contacto, guardar=False)
                contactos_agregados += 1
            except Exception as e:
                errores_agregado.append(f"Error al agregar {contacto.nombre}: {str(e)}")

        if contactos_agregados > 0:
            self.agenda.guardar()

        return {
            "contactos_importados": contactos_agregados,
            "errores_importacion": errores,
            "errores_agregado": errores_agregado,
            "estadisticas": estadisticas,
        }

    def exportar_contactos(self, ruta_archivo, contactos=None):
        """
        Exporta los contactos indicados (o todos los de la agenda) a Excel (.xlsx) o CSV (.csv).
        """
        datos = self.obtener_contactos() if contactos is None else contactos
        export_controller = ExportController()
        return export_controller.exportar_archivo(datos, ruta_archivo)
