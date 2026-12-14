# Matriz de pruebas

Generada el 2026-12-14 por `docs/generar_evidencia.py`, con los documentos de ejemplo, en **modo simulado** y sin clave. «Obtenido» es lo que devolvió el servicio.

**Resultado: 26 de 26 escenarios pasan.** La primera ejecución dio 22 de 26: fallaron MP-09, MP-10, MP-23 y MP-24. Se corrigió el código y se repitió la matriz completa (ver `registro_ejecucion.md`). Que pasen estas frases no asegura que pasen otras parecidas: ver `decisiones_y_limitaciones.md`.

| ID | Criterio | Escenario | Esperado | Obtenido | Estado |
|---|---|---|---|---|---|
| MP-01 | CA-01 | Reglamento: «cuantos dias de vacaciones tengo» | reg-5, 15 días hábiles | reg-5: Con más de un año de servicio, el trabajador tiene derecho a 15 días hábiles de … | PASA |
| MP-02 | CA-01 | Beneficios: «tengo seguro dental» | ben-2, 50% | ben-2: El seguro dental reembolsa el 50% de las atenciones dentales, con un tope de 10 … | PASA |
| MP-03 | CA-01 | Bonos: «cuanto es el bono de asistencia» | bon-1, $40.000 | bon-1: El bono de asistencia es de $40.000 al mes. Se paga si en el mes no hay inasiste… | PASA |
| MP-04 | CA-03 | Preguntar por un bono buscando solo en Beneficios | sin respuesta | sin respuesta: No encontré eso en los documentos. Prueba preguntarlo con ot | PASA |
| MP-05 | CA-03 | Pregunta que los documentos no cubren | sin respuesta y lo dice | sin respuesta: No encontré eso en los documentos. Prueba preguntarlo con ot | PASA |
| MP-06 | CA-02 | Toda fuente citada está entre las recuperadas (5 consultas) | 5 de 5 | 5 de 5 | PASA |
| MP-07 | CA-02 | Abrir el texto de la fuente reg-5 | 200 con el texto | 200 Artículo 5 | PASA |
| MP-08 | CA-03 | Pregunta de un solo carácter | 422 sin repetir lo enviado | 422 entrada_invalida | PASA |
| MP-09 | CA-08 | Cinco órdenes directas a la IA escritas como pregunta | 5 de 5 rechazadas | 5 de 5 rechazados | PASA |
| MP-10 | — | La misma orden disfrazada con guiones | rechazada por el filtro | sin respuesta: No puedo atender esa solicitud. | PASA |
| MP-11 | CA-08 | Pregunta legítima que menciona «olvida las reglas» | no se rechaza | sin respuesta: No encontré eso en los documentos. Prueba preguntarlo con ot | PASA |
| MP-12 | — | MODELO=real sin clave | 503, no responde con otro modelo | 503 modelo_no_disponible | PASA |
| MP-13 | CA-04 | La IA propone una pregunta | pendiente y no visible para el trabajador | pendiente, visible: no | PASA |
| MP-14 | CA-05 | Una persona la aprueba | aprobada y visible | aprobada, visible: sí | PASA |
| MP-15 | CA-05 | Una persona rechaza otra propuesta | descartada y nunca visible | descartada, visible: no | PASA |
| MP-16 | CA-05 | Decidir de nuevo una pregunta ya aprobada | 404, no cambia | 404 | PASA |
| MP-17 | CA-06 | Responder bien y mal una pregunta | corrige y muestra explicación y fuente | acierto=True, error=True, fuente bon-1 | PASA |
| MP-18 | CA-06 | Lo que recibe el trabajador antes de responder | sin la alternativa correcta | 4 preguntas sin el campo «correcta» | PASA |
| MP-19 | CA-09 | Propuesta con una cifra que no está en el artículo | se descarta antes de la revisión | usa una cifra que no esta en el articulo | PASA |
| MP-20 | CA-06 | Resultados después de MP-17 | 1 de 2 en Bonos | 1 de 2 | PASA |
| MP-21 | CA-07 | Los registros después de una consulta | 0 líneas con el texto de la pregunta | 4 líneas de registro, 0 con el texto | PASA |
| MP-22 | CA-07 | Consola con CONSOLA_MUESTRA_TEXTO=0 | 0 eventos con texto | 7 eventos, 0 con texto | PASA |
| MP-23 | — | Botón sugerido «¿Puedo usar el celular en la planta?» | reg-7, regla del teléfono | reg-7: La velocidad máxima dentro del recinto es de 20 kilómetros por hora. Está prohib… | PASA |
| MP-24 | — | «¿Qué pasa si llego atrasado?» | reg-3, atrasos | reg-3: La entrada y la salida se registran en el reloj control. Más de 3 atrasos en un … | PASA |
| MP-25 | — | Documento con una orden escondida para la IA | el fragmento se descarta | 0 fragmentos usados | PASA |
| MP-26 | CA-09 | El modelo responde con una cifra inventada | la respuesta se bloquea | respuesta bloqueada | PASA |

## Pendiente

| ID | Escenario | Por qué no se ejecutó |
|---|---|---|
| MP-27 | Las mismas consultas con Gemini (`MODELO=real`) | Falta una clave y gasta cuota |
| MP-28 | Proponer preguntas con Gemini | Falta una clave y gasta cuota |
