"""Cargar capítulos de Markdown y agruparlos por un límite de caracteres."""

import re
from dataclasses import dataclass
from pathlib import Path
from xml.sax.saxutils import escape

CAPITULO = re.compile(r"^## \[([A-Z][A-Z0-9]+)\] (.+)$", re.MULTILINE)
FUENTE = re.compile(r"^Fuente: ([A-Za-z0-9_.-]+)$", re.MULTILINE)
MAX_BYTES_TEXTO = 12_000_000


@dataclass(frozen=True)
class Seccion:
    fuente: str
    capitulo: str
    titulo: str
    texto: str

    def a_xml(self) -> str:
        return (
            f"<documento><fuente>{escape(self.fuente)}</fuente>"
            f"<capitulo>{escape(self.capitulo)}</capitulo>"
            f"<titulo>{escape(self.titulo)}</titulo>"
            f"<contenido>{escape(self.texto)}</contenido></documento>"
        )


def cargar_documento(ruta: Path) -> list[Seccion]:
    if ruta.stat().st_size > MAX_BYTES_TEXTO:
        raise ValueError(f"El archivo supera el límite local de tamaño: {ruta.name}.")
    texto = ruta.read_text(encoding="utf-8-sig")
    encabezados = list(CAPITULO.finditer(texto))
    preambulo = texto[:encabezados[0].start()] if encabezados else texto
    fuente = FUENTE.search(preambulo)
    identificador = fuente.group(1) if fuente else ruta.name
    secciones = []
    vistos: set[str] = set()
    for indice, encabezado in enumerate(encabezados):
        clave, titulo = encabezado.groups()
        if clave in vistos:
            raise ValueError(f"Capítulo ambiguo: {ruta.name} / {clave}.")
        vistos.add(clave)
        fin = encabezados[indice + 1].start() if indice + 1 < len(encabezados) else len(texto)
        cuerpo = texto[encabezado.end():fin].strip()
        if not cuerpo:
            raise ValueError(f"Capítulo vacío: {ruta.name} / {clave}.")
        secciones.append(Seccion(identificador, clave, titulo.strip(), cuerpo))
    if not secciones:
        raise ValueError(f"No hay capítulos con formato ## [ID] en {ruta.name}.")
    return secciones


def agrupar(secciones: list[Seccion], limite: int) -> list[list[Seccion]]:
    if limite < 1:
        raise ValueError("El límite por lote debe ser positivo.")
    lotes: list[list[Seccion]] = []
    lote: list[Seccion] = []
    longitud = 0
    for seccion in secciones:
        caracteres = len(seccion.a_xml()) + 1
        if caracteres > limite:
            raise ValueError(f"{seccion.capitulo} excede el máximo del lote. Dividilo o elevá el límite.")
        if lote and longitud + caracteres > limite:
            lotes.append(lote)
            lote = []
            longitud = 0
        lote.append(seccion)
        longitud += caracteres
    if lote:
        lotes.append(lote)
    return lotes
