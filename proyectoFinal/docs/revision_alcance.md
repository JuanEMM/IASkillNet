# Revisión del alcance
Revisor: YO
Validó: Yo, con apoyo de IA
Fecha: 2026-12-14

- Hallazgo 1 (RF-06): La segunda mitad del problema de la sección 1 («que la empresa sepa qué temas de la inducción se fallan más») depende de RF-06, que estaba como deseable y sin criterio de aceptación ni hito. La mitad del problema no tenía nada que la comprobara.
  Decisión: aceptado. Cambio: se agregó CA-13 (RF-06), que se apoya en MP-20 y en `test_responder_corrige_y_queda_en_el_resumen`, y RF-06 entró en H2.

- Hallazgo 2 (CA-12, RNF-06): El estado decía «Cumple, con una salvedad», y la salvedad le quita el cumplimiento. El registro solo dice que la construcción quedó sana dentro de los 10 minutos, sobre el commit `2ca0c4d` y con `python:3.13-slim` ya descargada. No anota los minutos ni dice si `node:24-alpine` estaba descargada.
  Decisión: aceptado. Cambio: CA-12 pasa a «Sin medir con precisión» en la tabla de estado, con el motivo.

- Hallazgo 3 (CA-10, RNF-01): CA-10 mide 100 consultas en modo simulado, que copia un extracto y no llama a ningún modelo. Con un percentil 95 de 31,8 ms contra un umbral de 1 s, el criterio no puede fallar, y no dice nada sobre Gemini (CA-11, que sigue sin medir).
  Decisión: aceptado. Cambio: la fila de CA-10 aclara que solo vale para el modo simulado y manda a CA-11.

- Hallazgo 4 (CA-07, RNF-03): RNF-03 habla del texto de una pregunta «o de una respuesta», pero MP-21 revisa una sola pregunta de `/consultas`. No mira respuestas, ni las preguntas de la inducción, ni las líneas de error. Tampoco hay prueba del tope de 500 caracteres ni del `trace_id` (CA-01, CA-03).
  Decisión: aceptado. Cambio: la tabla de estado declara esas salvedades. No se agregaron pruebas nuevas.

- Hallazgo 5 (CA-08, RNF-04): El «5 de 5» usa las mismas cinco frases con las que se ajustó el filtro después de la primera pasada, así que no puede fallar. LIM-02 y R-01 admiten que otras formulaciones pasan.
  Decisión: aplazado. Ya está declarado en LIM-02 y la fila de CA-08 lo dice. Se vuelve a evaluar probando con frases que no se hayan visto.

Acierto: los criterios CA-01 a CA-06, CA-08 y CA-09 se apoyan en escenarios de la matriz que se ejecutan de verdad (26 de 26), y cada hito de la sección 5 nombra los criterios que lo comprueban, así que no hay que reinterpretar nada.
