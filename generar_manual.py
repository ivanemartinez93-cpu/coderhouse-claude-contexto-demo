"""Extender el manual con un catálogo reproducible de planes de prueba sintéticos."""

import argparse
import itertools
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
MUESTRA = RAIZ / "inputs" / "manual_muestra.md"

COMPONENTES = {
    "índice de títulos": "compará las coincidencias por título completo y por palabra",
    "vista de filtros": "comprueba el recuento antes y después de seleccionar una materia",
    "caché de consulta": "ejecutá variantes con caché nueva y caché precargada",
    "lectura de metadatos": "revisá que materia, fecha y origen conserven su formato",
    "buscador de referencias": "revisá IDs inexistentes, duplicados y fuentes archivadas",
    "exportación de fichas": "comprobá los campos requeridos y la codificación del archivo",
}
CARGAS = (100, 250, 500, 1000)
PERFILES = ("consulta puntual", "navegación por materias", "revisión de procedencia")
ESCENARIOS = (
    "archivo disponible", "archivo ausente", "metadatos incompletos",
)
ITERACIONES = (1, 3, 5, 10, 20)


def apartado(componente: str, carga: int, perfil: str, escenario: str, repeticiones: int) -> str:
    return (
        f"Plan para {componente} con {carga} fichas durante {perfil} y escenario de {escenario}. "
        f"En esta variante, {COMPONENTES[componente]}. Ejecutá {repeticiones} repeticiones "
        "en condiciones comparables, anotando el tamaño, el perfil, la configuración y la hora. "
        "Conservá la medida en milisegundos y el rastro del escenario por separado. Una corrida sin datos "
        "se registra como faltante y no entra al percentil. Agrupá por versión del catálogo y nunca mezcles "
        "resultados de caché fría con caché caliente. Si una corrida se interrumpe, documentá el motivo "
        "y evitá sustituirla con un valor estimado. Antes de comparar versiones, verificá los campos "
        "que explican la diferencia entre escenarios. Contrastá el archivo generado con una consulta manual "
        "y guardá el identificador de la prueba para que otro revisor pueda repetirla. "
        "Esta ficha describe un protocolo sintético y no informa mediciones observadas."
    )


def generar(destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    planes = itertools.product(COMPONENTES, CARGAS, PERFILES, ESCENARIOS)
    with destino.open("w", encoding="utf-8") as archivo:
        archivo.write(MUESTRA.read_text(encoding="utf-8").rstrip())
        for indice, (componente, carga, perfil, escenario) in enumerate(planes, start=1):
            archivo.write(f"\n\n## [AP{indice:04d}] Protocolo de {componente}: {carga} fichas, {perfil}, {escenario}\n")
            for repeticiones in ITERACIONES:
                archivo.write(f"\n{apartado(componente, carga, perfil, escenario, repeticiones)}\n")
    print(f"Manual generado: {destino} | {destino.stat().st_size:,} bytes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=RAIZ / "output" / "manual_extendido.md")
    generar(parser.parse_args().salida)
