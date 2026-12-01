"""Validar salida estructurada y vincular citas con su capítulo exacto."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from ingesta import Seccion


class Registro(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class Hallazgo(Registro):
    fuente: str
    capitulo: str
    cita: str = Field(min_length=40)
    interpretacion: str = Field(min_length=1)


class Visual(Registro):
    eje_x: str | None
    unidad_x: str | None
    eje_y: str | None
    unidad_y: str | None
    x_comparado: int | None
    sin_cache: float | None
    con_cache: float | None
    interpretacion: str = Field(min_length=1)
    incertidumbre: str = Field(min_length=1)


class Analisis(Registro):
    hallazgos: list[Hallazgo] = Field(min_length=3, max_length=3)
    visual: Visual
    recomendacion: str = Field(min_length=1)
    confianza: Literal["baja", "media", "alta"]


def verificar(analisis: Analisis, secciones: list[Seccion]) -> None:
    capitulos = {(s.fuente, s.capitulo): s.texto for s in secciones}
    usadas: set[str] = set()
    for hallazgo in analisis.hallazgos:
        entrada = (hallazgo.fuente, hallazgo.capitulo)
        texto = capitulos.get(entrada)
        if texto is None:
            raise ValueError(f"Fuente o capítulo fuera del contexto: {entrada!r}.")
        if hallazgo.cita not in texto:
            raise ValueError(f"Cita literal ausente en el capítulo declarado: {entrada!r}.")
        if hallazgo.cita in usadas:
            raise ValueError("Cada hallazgo necesita una cita distinta.")
        usadas.add(hallazgo.cita)

    visual = analisis.visual
    for valor, unidad in (
        (visual.x_comparado, visual.unidad_x),
        (visual.sin_cache, visual.unidad_y),
        (visual.con_cache, visual.unidad_y),
    ):
        if valor is not None and (unidad is None or not unidad.strip()):
            raise ValueError("La lectura visual numérica necesita su unidad.")
