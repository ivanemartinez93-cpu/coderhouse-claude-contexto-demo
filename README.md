# Preentrega 2 · Análisis multimodal con contexto largo

El caso compara latencia de búsqueda con y sin caché en la Biblioteca Demo. La fuente escrita acompaña a un PNG técnico de la primera preentrega. Los dos insumos son sintéticos. El informe registra exactamente tres citas literales con su fuente y capítulo, las interpreta después y trae una lectura visual separada con unidades e incertidumbre.

## Reproducir localmente

Con Python 3.10 o superior, desde esta carpeta:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python generar_manual.py
.venv\Scripts\python analizar.py --simular --documento output/manual_extendido.md --contexto-completo --salida output/demo-larga
```

En Linux o macOS, reemplazá `.venv\Scripts\python` por `.venv/bin/python`. El generador conserva los capítulos de método, resultados y límites de `inputs/manual_muestra.md` y agrega 216 capítulos de protocolos de prueba identificados, con variantes de componente, carga, perfil, escenario y cantidad de corridas. Esos protocolos son planes sintéticos. Los datos observados del ejercicio están solo en los primeros capítulos. Los archivos generados incluyen `analisis.json` e `informe.md`.

`--simular` arma el mensaje con el documento y la imagen y usa el JSON ficticio incluido. No llama a Anthropic. La estimación local usa caracteres del cuerpo del documento divididos por cuatro, con el total de palabras como referencia adicional. La cifra simula una entrada de más de 100.000 tokens. Para medir el contexto con el tokenizador de Claude se necesita el endpoint oficial. [Conteo de tokens](https://platform.claude.com/docs/en/build-with-claude/token-counting)

## Ingesta, lotes y validación

1. `ingesta.py` espera títulos `## [ID] Título`, conserva ID/fuente y agrupa en lotes de hasta 48.000 caracteres XML sin cortar capítulos. `--lote-chars` permite ajustar el tamaño. El modo normal selecciona C01, C02 y C03 de esos capítulos. Para una pregunta distinta, indicá uno o más `--capitulo ID`. `--contexto-completo` incluye todos los capítulos con su procedencia en una consulta. Los lotes son locales y no disparan llamadas individuales.
2. `plantilla.xml` coloca los bloques de documentos primero. El segundo bloque es un PNG o JPEG base64. El último bloque incorpora las instrucciones y la pregunta. Los tres forman un solo mensaje multimodal. [Guía de contexto largo](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
3. `validacion.py` exige tres hallazgos y coteja cada cita, con coincidencia exacta, contra la fuente y el capítulo incluidos en ese mensaje. Una cita inventada, duplicada o atribuida a una fuente o capítulo incorrectos detiene la salida. Cualquier lectura numérica de la figura requiere su unidad. La validación literal comprueba procedencia. Una persona debe revisar si la interpretación está justificada y si los números visuales siguen la figura.

Para un texto que excede el presupuesto, seleccioná los capítulos provisionalmente relevantes, conserva sus IDs y revisá la cobertura antes de concluir. Si faltan fuentes esenciales, agregalas o reducí el alcance. La prueba incluida conserva todo el manual para comprobar la construcción de un mensaje largo.

## Ejecutar con Claude

Creá `.env` a partir de `.env.example` o configurá `ANTHROPIC_API_KEY` en el entorno. El modo `--api` envía los datos a Anthropic y la generación consume créditos. Se ejecuta con `claude-fable-5` por defecto y puede cambiarse con `ANTHROPIC_MODEL`. Antes de generar consulta el contador de Anthropic y respeta el tope configurado por `--limite-tokens-entrada`, de 350.000 por defecto. [Ficha de Claude Fable 5](https://platform.claude.com/docs/en/models/fable-5/overview)

```powershell
.venv\Scripts\python analizar.py --api --documento output/manual_extendido.md --capitulo C01 --capitulo C02 --capitulo C03 --salida output/informe-api
```

En la muestra, a 1000 fichas se observan 205 ms sin caché y 67 ms con caché. Los datos no muestran dispersión, repeticiones ni producción. La recomendación es repetir las pruebas bajo condiciones controladas. El resultado publicado como muestra se generó en modo simulado. No es evidencia de ejecución con la API real.

La corrida local verificó 221 capítulos, 24 lotes, 156.133 palabras y 3 citas literales. La estimación heurística del cuerpo fue de 253.524 tokens. Una respuesta HTTP simulada permitió comprobar el empaquetado base64, el orden del mensaje, el esquema JSON y el tope de entrada. Otras pruebas verificaron que el programa rechaza citas inventadas, una fuente o capítulo incorrectos y una medición visual sin unidad.
