# Costo y tiempo de respuesta

Lo midió `docs/generar_evidencia.py` el 2026-12-14, en Windows 11 con Python 3.13.6. Son 100 consultas por HTTP al servidor, una tras otra, en el mismo equipo y sin Docker.

## Modo simulado (medido)

| Medida | Valor |
|---|---|
| Consultas | 100 |
| Mediana | 17.5 ms |
| Percentil 95 | 31.8 ms |
| Máximo (incluye la primera, que construye el índice) | 32.7 ms |
| Tamaño del prompt, promedio | 994 caracteres |
| Tamaño del prompt, máximo | 1187 caracteres |
| Costo en dinero | 0: no llama a ningún servicio externo |

## Modo real con Gemini (pendiente)

Esto todavía no se midió, y los números de arriba no dicen nada sobre Gemini. Para medirlo hay que poner la clave en `.env`, usar `MODELO=real`, construir el índice y repetir las consultas. La consola (`/#/consola`) muestra, en el paso «Modelo», el tiempo (`ms`) y los `tokens` de cada llamada.

| Qué gasta cuota | Cuándo |
|---|---|
| `gemini-embedding-001` | Al indexar (todos los fragmentos) y en cada consulta |
| `gemini-3.5-flash-lite` | En cada consulta con fragmentos y en cada pregunta propuesta |

El costo por consulta sale de los tokens medidos y de la tarifa vigente de Google. Esa tarifa cambia, así que conviene mirarla el día de la medición y no se anota aquí.
