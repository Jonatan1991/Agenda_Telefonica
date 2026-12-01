# ============================================================
# INTERFAZ DE CONSOLA (solo para interactuar con la agenda)
# ============================================================

from controllers.agenda_controller import AgendaController
from models.contacto_models import Contacto
from models.contacto_info_models import InfoContactos
from models.direccion_models import Direccion


def menu():
    """Muestra el menú principal."""
    print("""
📞 AGENDA TELEFÓNICA
1. Añadir contacto
2. Mostrar contactos
3. Buscar por nombre
4. Editar contacto
5. Eliminar contacto
6. Salir
""")


def iniciar_consola():
    """Punto de entrada del programa en consola."""
    agenda = AgendaController()

    while True:
        menu()
        opcion = input("Opción: ").strip()

        # Añadir contacto
        if opcion == "1":
            nombre = input("Nombre: ")
            apellido_1 = input("Primer apellido (opcional): ")
            apellido_2 = input("Segundo apellido (opcional): ")
            telefono = input("Teléfono (opcional): ").strip() or None
            email = input("Email (opcional): ").strip() or None

            direccion = {
                "calle": input("Calle: "),
                "numero": input("Número: "),
                "piso": input("Piso (opcional): "),
                "puerta": input("Puerta (opcional): "),
                "escalera": input("Escalera (opcional): "),
                "cp": input("CP: "),
                "provincia": input("Provincia: "),
            }

            direccion_obj = Direccion.from_dict(direccion) if any(v.strip() for v in direccion.values()) else None
            info_obj = InfoContactos(email=email, telefono_1=telefono)

            contacto_obj = Contacto(
                nombre=nombre,
                apellido_1=apellido_1,
                apellido_2=apellido_2,
                direccion=direccion_obj,
                info_contactos=info_obj,
            )

            try:
                nuevo_id = agenda.agregar_contacto(contacto_obj)
                print(f"✅ Contacto añadido con ID {nuevo_id}")
            except ValueError as error:
                print("❌ Error:", error)

        # Mostrar contactos
        elif opcion == "2":
            contactos = agenda.obtener_contactos()
            agenda.agenda.mostrar_contactos(contactos)

        # Buscar
        elif opcion == "3":
            texto = input("Contacto a buscar: ")
            resultados = agenda.buscar_contacto(texto)
            agenda.agenda.mostrar_contactos(resultados)

        # Editar
        elif opcion == "4":
            id_contacto = input("ID del contacto: ").strip()
            if id_contacto not in agenda.agenda.contactos:
                print("❌ ID no encontrado")
            else:
                datos_existentes = agenda.agenda.contactos[id_contacto]
                contacto_existente = Contacto.from_dict(datos_existentes)

                print("(deje vacío para no modificar)")
                nombre = input(f"Nuevo nombre ({contacto_existente.nombre or ''}): ").strip() or contacto_existente.nombre
                apellido_1 = input(f"Primer apellido ({contacto_existente.apellido_1 or ''}): ").strip() or contacto_existente.apellido_1
                apellido_2 = input(f"Segundo apellido ({contacto_existente.apellido_2 or ''}): ").strip() or contacto_existente.apellido_2

                info_dict = contacto_existente.info_contactos.to_dict() if contacto_existente.info_contactos else {}
                telefono_1 = input(f"Teléfono 1 ({info_dict.get('telefono_1') or ''}): ").strip() or info_dict.get("telefono_1")
                email = input(f"Email ({info_dict.get('email') or ''}): ").strip() or info_dict.get("email")
                info_dict["telefono_1"] = telefono_1
                info_dict["email"] = email
                nueva_info = InfoContactos.from_dict(info_dict)

                print("-- Dirección --")
                dir_dict = contacto_existente.direccion.to_dict() if contacto_existente.direccion else {}
                calle = input(f"Calle ({dir_dict.get('calle') or ''}): ").strip() or dir_dict.get("calle", "")
                numero = input(f"Número ({dir_dict.get('numero') or ''}): ").strip() or dir_dict.get("numero", "")
                piso = input(f"Piso ({dir_dict.get('piso') or ''}): ").strip() or dir_dict.get("piso", "")
                puerta = input(f"Puerta ({dir_dict.get('puerta') or ''}): ").strip() or dir_dict.get("puerta", "")
                escalera = input(f"Escalera ({dir_dict.get('escalera') or ''}): ").strip() or dir_dict.get("escalera", "")
                cp = input(f"CP ({dir_dict.get('cp') or ''}): ").strip() or dir_dict.get("cp", "")
                provincia = input(f"Provincia ({dir_dict.get('provincia') or ''}): ").strip() or dir_dict.get("provincia", "")

                nueva_direccion = Direccion(
                    calle=calle,
                    numero=numero,
                    piso=piso,
                    puerta=puerta,
                    escalera=escalera,
                    cp=cp,
                    provincia=provincia,
                )

                contacto_actualizado = Contacto(
                    nombre=nombre,
                    apellido_1=apellido_1,
                    apellido_2=apellido_2,
                    direccion=nueva_direccion,
                    info_contactos=nueva_info,
                )

                try:
                    success = agenda.editar_contacto(id_contacto, contacto_actualizado)
                    if success:
                        print("✏️ Contacto editado")
                    else:
                        print("❌ No se pudo editar")
                except ValueError as error:
                    print("❌ Error:", error)

        # Eliminar
        elif opcion == "5":
            id_contacto = input("ID a eliminar: ").strip()
            if agenda.eliminar_contacto(id_contacto):
                print("🗑️ Contacto eliminado")
            else:
                print("❌ ID no encontrado")

        # Salir
        elif opcion == "6":
            print("👋 Hasta luego")
            break

        else:
            print("❌ Opción no válida")
