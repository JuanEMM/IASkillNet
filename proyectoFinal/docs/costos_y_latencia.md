# Costo y tiempo de respuesta

Medido el 2026-12-14 por `docs/generar_evidencia.py` en Windows 11, Python 3.13.6: 100 consultas por HTTP al servidor, una tras otra, en el mismo equipo y sin Docker.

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

**No se ha medido.** Estos números no dicen nada sobre Gemini. Para medirlo: poner la clave en `.env`, `MODELO=real`, construir el índice y repetir las consultas. La consola (`/#/consola`) muestra en el paso «Modelo» el tiempo (`ms`) y los `tokens` de cada llamada.

| Qué gasta cuota | Cuándo |
|---|---|
| `gemini-embedding-001` | Al indexar (todos los fragmentos) y en cada consulta |
| `gemini-3.5-flash-lite` | En cada consulta con fragmentos y en cada pregunta propuesta |

El costo por consulta se calcula con los tokens medidos y la tarifa vigente de Google, que conviene revisar en el momento: no se anota aquí.
