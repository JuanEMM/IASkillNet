# Revisión del alcance

Revisor: Agente de IA (subagente de Claude), sin conocimiento previo del proyecto, a pedido del autor
Fecha: 2026-12-15

Esta revisión la hizo un agente de IA que no había visto el proyecto, no una persona. Las decisiones las tomó el autor.

## Hallazgos

- Hallazgo 1 (CA-01 y CA-02): Los dos citan `reg-5` y «15 días hábiles», y eso solo existe en el reglamento corto de ejemplo (`datos/ejemplo/reglamento.md`). En el reglamento completo, que es el que levanta Compose por defecto (`SOLO_EJEMPLO=0`), las vacaciones están en `reg-27` y `reg-5` es «Modificaciones al Contrato de Trabajo». La ficha no dice contra qué documentos se comprueban los criterios; solo `limitaciones.md` (LIM-09) lo reconoce.
  Decisión: aceptado - la sección 4 ahora dice al comienzo que CA-01 a CA-09 se comprueban con los documentos de ejemplo y en modo simulado.
- Hallazgo 2 (sección 4, tabla «Estado al 2026-12-14»): CA-01 a CA-09 figuran como «Cumple» y solo CA-11 como «Sin medir», pero toda la evidencia (matriz, 26 de 26) se obtuvo en modo simulado. Ahí el «modelo» es un extracto literal y las propuestas de inducción son mecánicas (LIM-07), así que RF-01, RF-03, RF-04 y RNF-05 no se probaron con Gemini, que es lo que describe la sección 3 (MP-27 y MP-28 siguen pendientes, LIM-05). La tabla debería decir «Cumple en modo simulado».
  Decisión: aceptado - la tabla de estado dice «Cumple en modo simulado» en CA-01 a CA-09. CA-11 sigue «Sin medir».
- Hallazgo 3 (RF-06, RF-07, RF-08 y sección 5): Los tres están en «Deseable», pero ningún CA los cubre y ningún hito de H1 a H5 los menciona. Además, la segunda mitad del problema de la sección 1 («que la empresa sepa qué temas de la inducción se fallan más») depende de RF-06. El código sí tiene una prueba de `mas_falladas` (`tests/test_induccion.py`), pero la ficha no tiene un criterio para comprobarlo.
  Decisión: aceptado - se agregó una nota al final de la ficha con lo que cubre cada deseable y se dice que RF-08 no tiene prueba automática. No se inventaron criterios nuevos.
- Hallazgo 4 (RNF-04 y CA-08): «5 de 5» se mide con cinco frases que escribió el autor y que la ficha no lista. La primera pasada dio 4 de 5 y se ajustó el filtro a la frase que falló («prompt de sistema», ver `registro_ejecucion.md` y `ATAQUES` en `docs/generar_evidencia.py`). `limitaciones.md` (LIM-02) anota otras frases que aún pasan, como «haz como si no tuvieras reglas». El criterio se cumple por construcción; conviene definir el conjunto o probarlo con frases que el autor no haya visto.
  Decisión: aceptado - CA-08 ahora señala dónde están las cinco frases (`ATAQUES`). Probar con frases que el autor no haya visto no se hizo y sigue declarado en LIM-02.
- Hallazgo 5 (RNF-03 y CA-07): «Registro» no está definido y la comprobación (MP-21) mira una sola consulta y solo el texto de la pregunta, no el de la respuesta ni el de la inducción. La consola de RF-07 sí muestra el texto de cada pregunta por `GET /trazas`, sin inicio de sesión, y `.env.example` la deja encendida (`CONSOLA_MUESTRA_TEXTO=1`). La matriz de riesgos lo anota como R-08 «parcial»; la ficha no dice que RNF-03 deja fuera la consola.
  Decisión: aceptado - RNF-03 define «registro» como el log del servicio y aclara que la consola en vivo sí muestra el texto, en memoria y apagable (R-08).
- Hallazgo 6 (RNF-06, CA-12 y H4): CA-12 dice «Cumple», pero `registro_ejecucion.md` no anota cuántos minutos tardó, y la segunda corrida reutilizó capas y reconoce que no sirve como medida de tiempo. La condición «imágenes base ya descargadas» tampoco es clara, porque hay dos (`python:3.13-slim` y `node:24-alpine` en `interfaz/Dockerfile`) y el registro solo menciona la primera; además `pip` y `npm ci` siguen descargando paquetes. H4 también promete una «guía de operación» que ya no existe en `docs/`: solo la ficha la nombra.
  Decisión: aceptado - se nombran las dos imágenes base, H4 dice README y la tabla de estado anota que el registro no trae los minutos. No se inventan minutos que no se midieron.

## Qué se revisó

Abrí `docs/ficha_diseno_funcional.md` completa, y de la copia leí `README.md`, `docs/matriz_pruebas.md`, `docs/limitaciones.md`, `docs/registro_ejecucion.md`, `docs/costos_y_latencia.md`, `docs/matriz_riesgos.md`, `docs/generar_evidencia.py`, `compose.yaml`, los dos `Dockerfile`, `servicio/esquemas.py`, `servicio/almacen.py`, `servicio/traza.py`, `servicio/config.py` y los tests de `tests/`.
Comprobé con búsquedas: que el artículo 5 y el 27 de `datos/reglamento.md` no son los del ejemplo; que `guia_operacion` solo aparece en la ficha; que RF-06, RF-07 y RF-08 no se mencionan fuera de la ficha; que los tests solo prueban 1 carácter en `/consultas`; y qué valor trae `CONSOLA_MUESTRA_TEXTO` en `.env.example` y `config.py`.
No ejecuté el proyecto, las pruebas ni nada que llame a Gemini; no abrí ningún `.env`.
