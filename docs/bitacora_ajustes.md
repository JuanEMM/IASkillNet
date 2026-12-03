# Bitácora de ajustes

Las cifras se miden con `python src/ejecutar_escenarios.py`, por la interfaz y con la composición levantada con `MODELO=simulado`.

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-04 y E-05: las preguntas con "no está respondiendo" y "no respondió" no encuentran nada | configuración (palabras clave) | agregar "respondi" a las palabras del fragmento de contingencia | 9 de 12 | 11 de 12 | conservar |
| 2 | E-07: la respuesta a una pregunta compuesta tenía una sola parte | prompt (instrucciones) | pedir en INSTRUCCIONES que cada parte se responda "usando todo el contexto" | 11 de 12 | 12 de 12 | conservar |

## Línea de base: clasificación de las fallas

La primera corrida dio 8 de 12, igual por la interfaz y por la API directa. El escenario E-11 se corrigió (el sistema estaba bien) y la línea de base quedó en 9 de 12, repetida en dos corridas.

| Escenario | Síntoma | Origen | Evidencia |
|---|---|---|---|
| E-04, E-05 | no cita fuentes y no responde | configuración (palabras clave) | `src/diagnostico.py`: recuperar devuelve 0 elementos con "no está respondiendo" y "no respondió" |
| E-07 | responde una sola de las dos partes | configuración (instrucción) | `src/diagnostico.py`: recuperar devuelve 2 fragmentos y generar usa solo el primero |
| E-11 | estado 422, se esperaba 400 | escenario | `POST /consultas` responde 422 `entrada_invalida`, que es el contrato de errores del servicio |
