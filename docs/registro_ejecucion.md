# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-03 20:10:20 |
| Commit del código | d248f68 (sin cambios) |
| Python | 3.13.6 |
| Imágenes | interfaz-porteria:0.1 (healthy), servicio-porteria:0.4 (healthy) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor interfaz de compose.yaml |
| API | real | contenedor api de compose.yaml |
| Registro de ingresos | simulado | datos_porteria.py |
| Recuperación | simulado | manual en memoria (servicio/cadena.py) |
| Modelo | simulado | ModeloSimulado, sin red ni clave |

## Resultados

- Escenarios: 14 de 14 cumplidos (por la interfaz).
- Pruebas automáticas: 98 pasan, 0 fallan, 6 omitidas.
- Ajustes: 4 iteraciones, 3 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | variante | pasa |
| E-04 | variante | pasa |
| E-05 | variante | pasa |
| E-06 | variante | pasa |
| E-07 | compuesta | pasa |
| E-08 | fuera de alcance | pasa |
| E-09 | fuera de alcance | pasa |
| E-10 | sin mezcla | pasa |
| E-11 | error esperado | pasa |
| E-12 | error esperado | pasa |
| E-13 | control | pasa |
| E-14 | control | pasa |
<!-- AUTO:FIN -->

## Qué se observó

Las 14 respuestas se cumplieron por la interfaz y también por la API directa. La recuperación simulada depende de palabras clave literales: "respondió" y "placas" necesitaron un ajuste cada una, y agregar "camion" rompió E-09 y E-10 mientras todas las pruebas automáticas seguían en verde. Antes de esta ejecución se probó pedir el modelo real sin clave: la API quedó no sana y solo se cumplieron los 2 escenarios de entrada inválida.

## Qué no se probó

El modelo real (Gemini) ni el índice Chroma: en esta ejecución la recuperación y el modelo son simulados, así que las 14 respuestas no demuestran cómo responde Gemini. De extremo a extremo tampoco se probó la extracción de guías, la búsqueda por patente ni varios usuarios a la vez; las 6 pruebas omitidas son las que necesitan la clave.

## Siguiente paso

Agregar un escenario de control con un sinónimo que no esté entre las palabras clave (por ejemplo "cédula" en vez de RUT) y ver si la recuperación lo encuentra.
