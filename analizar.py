"""Armar una consulta multimodal y comprobar sus citas antes de publicar el informe."""

import argparse
import base64
import json
import math
import os
import sys
from pathlib import Path
from string import Template
from xml.sax.saxutils import escape

import anthropic
from dotenv import dotenv_values

from ingesta import Seccion, agrupar, cargar_documento
from validacion import Analisis, verificar

RAIZ = Path(__file__).resolve().parent
ENTRADAS = RAIZ / "inputs"
PREGUNTA = "¿Qué observamos en las dos series de latencia y qué deberíamos verificar antes de decidir un despliegue?"


def imagen_base64(ruta: Path) -> dict:
    maximo_bytes = 5_000_000
    with ruta.open("rb") as archivo:
        datos = archivo.read(maximo_bytes + 1)
    if len(datos) > maximo_bytes:
        raise ValueError("La imagen supera el límite local de 5 MB.")
    if ruta.suffix.lower() == ".png" and datos.startswith(b"\x89PNG\r\n\x1a\n"):
        mime = "image/png"
    elif ruta.suffix.lower() in (".jpg", ".jpeg") and datos.startswith(b"\xff\xd8\xff"):
        mime = "image/jpeg"
    else:
        raise ValueError("La entrada visual debe ser un PNG o JPEG local.")
    return {
        "type": "image",
        "source": {"type": "base64", "media_type": mime, "data": base64.b64encode(datos).decode("ascii")},
    }


def mensaje(secciones: list[Seccion], imagen: dict, pregunta: str) -> list[dict]:
    bloque = Template((RAIZ / "plantilla.xml").read_text(encoding="utf-8")).substitute(
        documentos="\n".join(seccion.a_xml() for seccion in secciones),
        pregunta=escape(pregunta),
    )
    documentos, consulta = bloque.split("<!-- IMAGEN -->")
    return [{
        "role": "user",
        "content": [
            {"type": "text", "text": documentos.strip()},
            imagen,
            {"type": "text", "text": consulta.strip()},
        ],
    }]


def consultar(
    cliente: anthropic.Anthropic, mensajes: list[dict], modelo: str, limite: int
) -> tuple[Analisis, int]:
    conteo = cliente.messages.count_tokens(model=modelo, messages=mensajes).input_tokens
    if conteo > limite:
        raise ValueError(f"Contexto estimado por Anthropic: {conteo:,} tokens. Reducí el conjunto de capítulos.")
    respuesta = cliente.messages.parse(
        model=modelo, messages=mensajes, max_tokens=4_096, output_format=Analisis,
        output_config={"effort": "medium"},
    )
    if respuesta.stop_reason != "end_turn" or respuesta.parsed_output is None:
        raise ValueError(f"Respuesta incompleta de Claude: {respuesta.stop_reason}.")
    return respuesta.parsed_output, conteo


def presentacion(analisis: Analisis, origen: str) -> str:
    lineas = ["# Informe de latencia de la Biblioteca Demo", "", f"Origen: {origen}.", ""]
    for numero, hallazgo in enumerate(analisis.hallazgos, start=1):
        lineas.extend([
            f"## Hallazgo {numero} · {hallazgo.fuente} / {hallazgo.capitulo}", "",
            *[f"> {linea}" for linea in hallazgo.cita.splitlines()], "",
            hallazgo.interpretacion, "",
        ])
    visual = analisis.visual
    lineas.extend([
        "## Lectura de la figura", "",
        f"Eje X: {visual.eje_x or 'ilegible'} ({visual.unidad_x or 'unidad no visible'}).",
        f"Eje Y: {visual.eje_y or 'ilegible'} ({visual.unidad_y or 'unidad no visible'}).", "",
        visual.interpretacion, "", f"Incertidumbre: {visual.incertidumbre}", "",
        "## Próximo paso", "", analisis.recomendacion, "", f"Confianza: {analisis.confianza}.", "",
    ])
    return "\n".join(lineas)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    modos = parser.add_mutually_exclusive_group(required=True)
    modos.add_argument("--simular", action="store_true")
    modos.add_argument("--api", action="store_true")
    alcance = parser.add_mutually_exclusive_group()
    alcance.add_argument("--contexto-completo", action="store_true")
    alcance.add_argument("--capitulo", action="append", help="Repetir para cada ID que debe enviarse.")
    parser.add_argument("--documento", type=Path, default=ENTRADAS / "manual_muestra.md")
    parser.add_argument("--imagen", type=Path, default=ENTRADAS / "latencia_biblioteca.png")
    parser.add_argument("--fixture", type=Path, default=ENTRADAS / "respuesta_simulada.json")
    parser.add_argument("--pregunta", default=PREGUNTA)
    parser.add_argument("--lote-chars", type=int, default=48_000)
    parser.add_argument("--limite-tokens-entrada", type=int, default=350_000)
    parser.add_argument("--salida", type=Path, default=RAIZ / "output" / "informe")
    args = parser.parse_args()

    try:
        if not 1 <= args.limite_tokens_entrada <= 950_000:
            raise ValueError("El límite de entrada debe estar entre 1 y 950.000 tokens.")
        secciones = cargar_documento(args.documento)
        lotes = agrupar(secciones, args.lote_chars)
        ids_queridos = set(args.capitulo or ("C01", "C02", "C03"))
        seleccion = secciones if args.contexto_completo else [s for s in secciones if s.capitulo in ids_queridos]
        if not args.contexto_completo and ids_queridos != {s.capitulo for s in seleccion}:
            raise ValueError("Uno o más capítulos solicitados no están en el documento.")
        mensajes = mensaje(seleccion, imagen_base64(args.imagen), args.pregunta)
        total_caracteres = sum(len(s.texto) for s in secciones)
        modelo = None
        tokens_api = None
        if args.simular:
            analisis = Analisis.model_validate_json(args.fixture.read_text(encoding="utf-8-sig"))
            origen = "simulación local con respuesta de ejemplo"
        else:
            config = dotenv_values(RAIZ / ".env")
            clave = os.environ.get("ANTHROPIC_API_KEY") or config.get("ANTHROPIC_API_KEY")
            if not clave:
                raise ValueError("Falta ANTHROPIC_API_KEY.")
            modelo = os.environ.get("ANTHROPIC_MODEL") or config.get("ANTHROPIC_MODEL") or "claude-fable-5"
            with anthropic.Anthropic(api_key=clave, base_url="https://api.anthropic.com",
                                     max_retries=0, timeout=180.0) as cliente:
                analisis, tokens_api = consultar(cliente, mensajes, modelo, args.limite_tokens_entrada)
            origen = "API de Anthropic"

        verificar(analisis, seleccion)
        reporte = {
            "origen": origen,
            "modelo_solicitado": modelo,
            "documento": args.documento.name,
            "imagen": args.imagen.name,
            "capitulos_disponibles": len(secciones),
            "lotes_locales": len(lotes),
            "capitulos_en_contexto": [s.capitulo for s in seleccion],
            "caracteres_texto_documental": total_caracteres,
            "palabras_texto_documental": sum(len(s.texto.split()) for s in secciones),
            "estimacion_local_documento_chars_dividido_4": math.ceil(total_caracteres / 4),
            "caracteres_xml_en_contexto": len(mensajes[0]["content"][0]["text"]),
            "tokens_entrada_estimados_por_anthropic": tokens_api,
            "citas_literales_validadas": len(analisis.hallazgos),
            "analisis": analisis.model_dump(mode="json"),
        }
        args.salida.mkdir(parents=True, exist_ok=True)
        (args.salida / "analisis.json").write_text(
            json.dumps(reporte, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        (args.salida / "informe.md").write_text(presentacion(analisis, origen), encoding="utf-8")
        print(f"{len(secciones)} capítulos, {len(lotes)} lotes, {len(seleccion)} capítulos en contexto.")
        print(f"Informe guardado con {len(analisis.hallazgos)} citas verificadas.")
    except anthropic.APIError as error:
        codigo = getattr(error, "status_code", None)
        print(f"Falló Anthropic: {type(error).__name__}, estado={codigo}.", file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        print(f"Análisis interrumpido: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
