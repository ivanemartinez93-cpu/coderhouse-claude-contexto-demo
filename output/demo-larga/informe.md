# Informe de latencia de la Biblioteca Demo

Origen: simulación local con respuesta de ejemplo.

## Hallazgo 1 · manual_biblioteca_demo / C01

> La comparación usa dos series de latencia P95 en milisegundos, con caché y sin caché, bajo el mismo catálogo sintético.

Los datos comparan latencia de cola y permiten contrastar las dos configuraciones simuladas.

## Hallazgo 2 · manual_biblioteca_demo / C02

> A 1000 fichas, el P95 fue de 205 ms sin caché y de 67 ms con caché.

En ese escenario, la separación observada es de 138 ms.

## Hallazgo 3 · manual_biblioteca_demo / C03

> Las mediciones son sintéticas y el ejercicio no incluye dispersión, repeticiones ni pruebas de producción.

El resultado no estima un beneficio operativo ni permite concluir que se repetirá en producción.

## Lectura de la figura

Eje X: Tamaño del catálogo (fichas).
Eje Y: Latencia P95 (ms).

Con 1000 fichas, el gráfico tiene un pico de 205 ms sin caché y 67 ms con caché. Sin caché, baja de 134 ms a 112 ms entre 500 y 750 fichas.

Incertidumbre: La imagen no muestra dispersión ni cantidad de corridas y no identifica la causa del descenso.

## Próximo paso

Comparar ambos modos con múltiples corridas reproducibles antes de elegir una configuración de producción.

Confianza: media.
