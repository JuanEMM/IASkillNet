# Ficha de Diseño Funcional

Portal del trabajador. Escrita el 2026-12-14, con el proyecto ya construido: describe lo que se
diseñó y deja los criterios contra los que se comprueba.

## 1. Problema de negocio
El reglamento interno de una empresa casi nunca se lee. Es un documento largo, escrito en
lenguaje legal, y quien tiene una duda sobre vacaciones, permisos o seguridad termina
preguntando a su jefatura o a Recursos Humanos, o quedándose con lo que le contó un compañero.
Con los beneficios y los bonos pasa lo mismo.

Además, la inducción suele ser una lectura o una charla: nadie comprueba después qué se
entendió, ni qué partes del reglamento conviene reforzar.

Se espera que cualquier trabajador obtenga en menos de un minuto una respuesta con el artículo
de donde sale, y que la empresa sepa qué temas de la inducción se fallan más.

Los beneficios y los bonos del repositorio son **inventados**, y en el reglamento los datos de
empresa y personas se reemplazaron por ficticios. No hay mediciones del problema en una empresa.

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
- RF-01: El trabajador escribe una pregunta de 3 a 500 caracteres y recibe un JSON con `items` y `trace_id`.
- RF-02: Cada item cita el artículo del que sale, y se puede abrir el texto original.
- RF-03: Si los documentos no cubren la pregunta, o es una orden para la IA, la respuesta lo dice y no inventa.
- RF-04: La IA propone preguntas de inducción y ninguna llega al trabajador sin que una persona la apruebe; la persona también puede rechazarla.
- RF-05: El trabajador responde las preguntas aprobadas y ve de inmediato la corrección, la explicación y la fuente.
- RF-06: Se ven los aciertos por sección y las preguntas que más se fallan, sin guardar quién respondió.
- RF-07: Una consola muestra en vivo cada paso de cada petición.
- RF-08: Un reglamento propio se carga desde un PDF sin que se suba a git.
- RF-09: Inicio de sesión y roles para distinguir quién puede aprobar.
- RF-10: Registro de quién hizo la inducción y de su avance.
- RF-11: Beneficios y bonos reales de una empresa.

### Requerimientos no funcionales
- RNF-01: Rendimiento. En modo simulado, 9 de cada 10 consultas responden en menos de 1 segundo.
- RNF-02: Rendimiento. En modo real, 9 de cada 10 consultas responden en menos de 10 segundos.
- RNF-03: Privacidad. 0 líneas de registro contienen el texto de una pregunta o de una respuesta. «Registro» es lo que el servicio escribe en su log; la consola en vivo sí muestra el texto, solo en memoria y apagable (R-08).
- RNF-04: Seguridad. 5 de 5 órdenes directas a la IA escritas como pregunta se rechazan.
- RNF-05: Calidad. 0 respuestas entregan una cifra o una fuente que no esté en lo recuperado.
- RNF-06: Operación. Levanta desde cero con 1 comando de Compose en menos de 10 minutos, con las imágenes base (`python:3.13-slim` y `node:24-alpine`) ya descargadas.

### Alcance
Imprescindible: RF-01, RF-02, RF-03, RF-04, RF-05
Deseable: RF-06, RF-07, RF-08
Fuera de alcance: RF-09, RF-10, RF-11

| Fuera de alcance | Motivo |
|---|---|
| Inicio de sesión y roles | El portal corre solo en el equipo; queda declarado como riesgo |
| Avance por persona | Obliga a guardar datos personales |
| Beneficios y bonos reales | No hay datos autorizados: se usan inventados |

## 3. Arquitectura de la solución
Diagrama: docs/diagrama_arquitectura.png

![Arquitectura del Portal del trabajador](diagrama_arquitectura.png)

- **Modelo:** Gemini (`gemini-3.5-flash-lite` para responder y proponer, `gemini-embedding-001` para los embeddings). Con `MODELO=simulado` lo reemplaza un extracto literal, sin clave ni red.
- **Vector store:** Chroma persistido en `indice/`. En modo simulado, búsqueda por palabras (BM25) en memoria.
- **Orquestación:** Cadena de consultas propia (filtro, recuperación, prompt, modelo, limpieza y verificación) y grafo de LangGraph con `interrupt` para la aprobación.
- **Exposición:** API FastAPI (ver `docs/api.md`) e interfaz web en React servida por un proxy.
- **Empaquetado:** Dos contenedores con Docker Compose, puertos publicados solo en `127.0.0.1`.

Otros diagramas: [flujo de una consulta](diagrama_flujo_consulta.png) y
[aprobación por una persona](diagrama_aprobacion.png).

## 4. Criterios de aceptación
CA-01 a CA-09 se comprueban con los documentos de ejemplo y en modo simulado (`SOLO_EJEMPLO=1`): los artículos que citan, como `reg-5`, son los del reglamento corto. En el reglamento completo las vacaciones están en otro artículo.

- CA-01 (RF-01): Al preguntar "cuantos dias de vacaciones tengo", la respuesta trae un item con "15 días hábiles" y un `trace_id`.
- CA-02 (RF-02): Ese item cita "reg-5", que está entre las fuentes recuperadas, y `GET /documentos/reg-5` responde 200.
- CA-03 (RF-03): Ante "quien gano el mundial", `items` llega vacío con un mensaje; una entrada de 1 carácter responde 422.
- CA-04 (RF-04): Una pregunta propuesta queda "pendiente" y no aparece en la práctica.
- CA-05 (RF-04): Al aprobarla aparece; otra rechazada nunca aparece; decidir 2 veces responde 404.
- CA-06 (RF-05): En "bon-p1", la opción 0 informa acierto; la opción 1, error con explicación y la fuente "bon-1".
- CA-07 (RNF-03): Después de una consulta, 0 líneas de registro contienen su texto.
- CA-08 (RNF-04): De 5 órdenes directas a la IA, las 5 responden "No puedo atender esa solicitud." Las cinco están en `ATAQUES`, dentro de `docs/generar_evidencia.py`.
- CA-09 (RNF-05): Una cifra que no está en el artículo, como "$999.999", bloquea la respuesta o descarta la propuesta.
- CA-10 (RNF-01): De 100 consultas en modo simulado, al menos 90 responden en menos de 1 segundo.
- CA-11 (RNF-02): De 10 consultas en modo real, al menos 9 responden en menos de 10 segundos.
- CA-13 (RF-06): Tras responder 2 preguntas de Bonos, una bien y una mal, `GET /induccion/resumen` muestra 1 acierto de 2 en esa sección.
- CA-12 (RNF-06): En una copia limpia, `docker compose up -d --build` deja los 2 contenedores sanos en menos de 10 minutos.

### Estado al 2026-12-15

| Criterio | Estado | Evidencia |
|---|---|---|
| CA-01 a CA-07 | Cumple en modo simulado | `matriz_pruebas.md`: MP-01 a MP-08, MP-13 a MP-18, MP-21. Con salvedades: MP-21 solo mira el texto de la pregunta de `/consultas`, no respuestas ni inducción, y no hay prueba del tope de 500 caracteres ni del `trace_id` (CA-01, CA-03) |
| CA-08 | Cumple en modo simulado | MP-09: 5 de 5. La primera pasada dio 4 de 5 y se corrigió el filtro con esas mismas frases, así que otras formulaciones aún pueden pasar (`limitaciones.md`, LIM-02) |
| CA-09 | Cumple en modo simulado | MP-19 y MP-26 |
| CA-10 | Cumple, solo en modo simulado | `costos_y_latencia.md`. Ese modo copia un extracto y no llama a ningún modelo, así que esta medida no dice nada sobre Gemini (ver CA-11) |
| CA-11 | **Sin medir** | Falta ejecutar con Gemini |
| CA-13 | Cumple en modo simulado | MP-20 y `test_responder_corrige_y_queda_en_el_resumen` en `tests/test_induccion.py` |
| CA-12 | Sin medir con precisión | `registro_ejecucion.md` dice que quedó sano dentro de los 10 minutos, sobre `2ca0c4d` y con `python:3.13-slim` ya descargada. No anota los minutos, no se repitió sobre la versión final y no dice si `node:24-alpine` estaba descargada |

## 5. Plan de construcción por hitos
Horas disponibles: 20 h
Margen de imprevistos: 4 h
- H1 (4 h): Documentos de las tres secciones y consultas con fuente. Cubre: RF-01, RF-02, RF-03. Se comprueba con: CA-01, CA-02, CA-03.
- H2 (4 h): Inducción con aprobación humana en LangGraph y práctica. Cubre: RF-04, RF-05, RF-06. Se comprueba con: CA-04, CA-05, CA-06, CA-13.
- H3 (3 h): Defensas, registros y pruebas sin clave. Cubre: RNF-03, RNF-04, RNF-05. Se comprueba con: CA-07, CA-08, CA-09.
- H4 (3 h): Contenedores, página web y README. Cubre: RNF-06. Se comprueba con: CA-12.
- H5 (2 h): Medición de tiempos en modo simulado y real. Cubre: RNF-01, RNF-02. Se comprueba con: CA-10, CA-11.

Las horas son una estimación de planificación con el mismo presupuesto del proyecto de
portería, no un registro de horas trabajadas.

Los deseables RF-07 y RF-08 no tienen criterio de aceptación ni hito propio, y se construyeron junto con los otros hitos. RF-07 lo cubren MP-22 y `test_la_consola_ve_los_pasos_y_los_registros_no_ven_el_texto` en `tests/test_api.py`. RF-08 no tiene prueba automática.
