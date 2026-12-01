# Manual técnico de la Biblioteca Demo

Fuente: manual_biblioteca_demo

## [C01] Diseño y método
Este piloto sintético compara búsquedas sobre catálogos de 100, 250, 500, 750 y 1000 fichas. La comparación usa dos series de latencia P95 en milisegundos, con caché y sin caché, bajo el mismo catálogo sintético. P95 representa el percentil 95 y no el tiempo medio. El tamaño del catálogo se expresa en fichas. La configuración de red y la distribución de tiempos individuales no están disponibles.

## [C02] Resultados documentados
A 1000 fichas, el P95 fue de 205 ms sin caché y de 67 ms con caché. La diferencia absoluta a ese tamaño fue 138 ms y se calcula con los rótulos del escenario. En la serie sin caché, el indicador baja de 134 ms con 500 fichas a 112 ms con 750 fichas. El descenso es un punto que merece revisión; el material no permite asignarle una causa.

## [C03] Alcance y decisión
Las mediciones son sintéticas y el ejercicio no incluye dispersión, repeticiones ni pruebas de producción. Los resultados sirven para definir la siguiente prueba, no para prometer un ahorro operativo. Antes de tomar una decisión de despliegue se recomienda medir de nuevo con carga reproducible, registrar número de corridas y comparar percentiles en las mismas condiciones.

## [C04] Registro de cambios
El equipo conserva las fuentes, el método de medición y el periodo de validez de cada dato en el inventario. La revisión compara observaciones contra las fuentes citadas antes de etiquetar un hallazgo como confirmado.

## [C05] Calendario de mantenimiento
La revisión del catálogo se abre cuando se modifica el esquema de metadatos. El equipo de mantenimiento registra qué fichas requieren intervención y cuándo se revisó cada cambio.
