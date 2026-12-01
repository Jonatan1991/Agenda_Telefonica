#!/usr/bin/env python3
"""
Script opcional de línea de comandos para previsualizar o migrar
un archivo CSV/Excel de la agenda antigua usando el mismo motor
que ejecuta la interfaz gráfica al pulsar 'Importar Excel / CSV'.

Uso:
    python scripts/migrar_agenda_antigua.py ruta_archivo.csv --preview
    python scripts/migrar_agenda_antigua.py ruta_archivo.xlsx --volcar
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from controllers.agenda_controller import AgendaController
from controllers.import_controller import ImportController


def main():
    parser = argparse.ArgumentParser(description="Migrador de agenda antigua (CSV / Excel)")
    parser.add_argument("archivo", help="Ruta al archivo .csv o .xlsx a importar")
    parser.add_argument(
        "--volcar",
        action="store_true",
        help="Guarda los contactos en data/bd_agenda.json (sin este flag solo hace previsualización)",
    )
    parser.add_argument(
        "--muestra",
        type=int,
        default=15,
        help="Cantidad de registros de muestra a imprimir en modo previsualización",
    )
    args = parser.parse_args()

    ruta = Path(args.archivo)
    if not ruta.exists():
        print(f"Error: No existe el archivo {ruta}")
        sys.exit(1)

    if args.volcar:
        controller = AgendaController()
        res = controller.importar_contactos_excel(str(ruta))
        stats = res["estadisticas"]
        print(f"Importados en BD: {res['contactos_importados']}")
        print(f"Filas omitidas:   {stats.get('omitidas', 0)}")
        print(f"Duplicados:       {len(stats.get('duplicados', []))}")
        print(f"Errores:          {len(res['errores_importacion']) + len(res['errores_agregado'])}")
        return

    imp = ImportController()
    contactos, errores, stats = imp.importar_archivo(str(ruta))
    print(f"Previsualización de: {ruta.name}")
    print(f"  Contactos listos: {stats['importados']}")
    print(f"  Filas omitidas:   {stats['omitidas']}")
    print(f"  Duplicados:       {len(stats['duplicados'])}")
    print(f"  Errores:          {len(errores)}")
    print("\n--- Muestra ---")
    for c in contactos[: args.muestra]:
        info = c.info_contactos
        d = c.direccion
        print(
            f"- {c.nombre!r} | Ap1: {c.apellido_1!r} | Ap2: {c.apellido_2!r} "
            f"| Tel1: {info.telefono_1!r} | Email: {info.email!r} | Dir: {d.calle!r} {d.numero!r} ({d.provincia!r})"
        )


if __name__ == "__main__":
    main()
