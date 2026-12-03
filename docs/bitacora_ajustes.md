# Bitácora de ajustes

Las cifras se miden con `python src/ejecutar_escenarios.py`, por la interfaz y con la composición levantada con `MODELO=simulado`.

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-04 y E-05: las preguntas con "no está respondiendo" y "no respondió" no encuentran nada | configuración (palabras clave) | agregar "respondi" a las palabras del fragmento de contingencia | 9 de 12 | 11 de 12 | conservar |
| 2 | E-07: la respuesta a una pregunta compuesta tenía una sola parte | prompt (instrucciones) | pedir en INSTRUCCIONES que cada parte se responda "usando todo el contexto" | 11 de 12 | 12 de 12 | conservar |
| 3 | E-09: "¿dónde está el camión BXKL45?" no entregaba ningún dato | configuración (palabras clave) | agregar "camion" a las palabras del fragmento de ingreso | 12 de 12 | 10 de 12 | descartar |
| 4 | E-14 (control): "placas" no encuentra nada | configuración (palabras clave) | agregar "placa" a las palabras del fragmento de validación | 13 de 14 | 14 de 14 | conservar |

La iteración 3 se descarta porque el manual no sabe dónde está un camión: contestar con la regla de la hora de ingreso era peor que no contestar, y además mezclaba temas en E-10. Eso se consulta por patente en `GET /ingresos/{patente}`.

E-14 dejó de ser un control al usarlo para ajustar: la próxima ronda necesita controles nuevos.

La iteración 2 cambió las instrucciones que también recibe Gemini; las cifras de esta bitácora miden solo la cadena simulada.

## Línea de base: clasificación de las fallas

La primera corrida dio 8 de 12, igual por la interfaz y por la API directa. El escenario E-11 se corrigió (el sistema estaba bien) y la línea de base quedó en 9 de 12, repetida en dos corridas.

| Escenario | Síntoma | Origen | Evidencia |
|---|---|---|---|
| E-04, E-05 | no cita fuentes y no responde | configuración (palabras clave) | `src/diagnostico.py`: recuperar devuelve 0 elementos con "no está respondiendo" y "no respondió" |
| E-07 | responde una sola de las dos partes | configuración (instrucción) | `src/diagnostico.py`: recuperar devuelve 2 fragmentos y generar usa solo el primero |
| E-11 | estado 422, se esperaba 400 | escenario | `POST /consultas` responde 422 `entrada_invalida`, que es el contrato de errores del servicio |
