# Decisiones de arquitectura

Cada decisión cuenta qué se eligió, por qué, qué se descartó y qué cuesta. El README las resume y aquí está el detalle. Un identificador no se reutiliza: si una decisión cambia, la vieja queda como reemplazada y se escribe otra.

## D-01 Dos caminos: modo real y modo simulado

- **Estado:** vigente
- **Contexto:** Un trabajador pregunta con sus propias palabras. Las pruebas y la demostración, en cambio,
  tienen que dar siempre lo mismo, sin red, sin clave y sin gastar cuota.
- **Decisión:** El modo real busca con Chroma y responde con Gemini. Con `MODELO=simulado` busca por
  palabras (BM25), en memoria, y copia las oraciones del documento que más se parecen a la pregunta.
- **Alternativas descartadas:** Dejar solo el modo real: sin clave no corren las pruebas ni la demo.
  Dejar solo el simulado: no entiende una pregunta dicha de otra manera.
- **Costo:** Hay dos caminos que mantener y el simulado se equivoca más (LIM-01). Además, el real nunca
  se ha ejecutado con Gemini (LIM-05).

## D-02 Responder solo con respaldo

- **Estado:** vigente
- **Contexto:** Un modelo puede inventar una cifra o un artículo, y en un reglamento eso confunde a
  quien lo lee.
- **Decisión:** La respuesta sale solo si sus cifras y sus fuentes aparecen en los fragmentos que se
  recuperaron. Si no, el portal dice que no encontró nada.
- **Alternativas descartadas:** Confiar en lo que pide el prompt. El modelo puede ignorarlo y nadie se
  daría cuenta.
- **Costo:** A veces bloquea una respuesta correcta que escribe una cifra de otra forma, y no detecta una
  frase agregada sin cifras (LIM-03).

## D-03 Aprobación humana antes de publicar, no valoración después

- **Estado:** vigente
- **Contexto:** Las preguntas de inducción las propone una IA y las ven todos los trabajadores, así que
  un error se repite en cada uno. El curso pide que una persona supervise los puntos de riesgo de un
  agente.
- **Decisión:** El grafo de LangGraph se detiene (`interrupt`) hasta que una persona aprueba o rechaza
  cada pregunta propuesta.
- **Alternativas descartadas:** Los botones «me sirvió» / «no es lo que busco» bajo cada respuesta. Eso
  es una valoración: la respuesta ya se entregó y nada espera una decisión. Tampoco se aprueba cada
  respuesta del chat, porque el trabajador tendría que esperar.
- **Costo:** Las respuestas del chat no pasan por ninguna persona, y quien aprueba también puede
  equivocarse.

## D-04 Documentos en Markdown, y reglamento publicado sin datos identificables

- **Estado:** vigente
- **Contexto:** El reglamento original trae el nombre de la empresa y datos de personas, así que no se
  puede subir tal cual a un repositorio público.
- **Decisión:** Cada sección es un archivo ordenado por capítulos y artículos. `datos/reglamento.md` es
  el reglamento del proyecto, con el nombre de la empresa, la dirección, las personas, los teléfonos y
  los correos cambiados por datos ficticios. `datos/privado/` lo reemplaza en el equipo de cada uno y
  no se sube. `datos/ejemplo/` tiene uno corto e inventado para las pruebas y la matriz
  (`SOLO_EJEMPLO=1`).
- **Alternativas descartadas:** Leer el PDF en cada consulta. Subir el original, que trae datos de
  personas. Entregar solo el inventado, que no sirve para preguntas reales como la de la ropa de trabajo.
- **Costo:** Salvo los datos cambiados, el texto es el original (R-14). Cada vez que cambia un documento
  hay que reiniciar y, en modo real, volver a indexar.

## D-05 Dos contenedores

- **Estado:** vigente
- **Contexto:** La interfaz solo tiene que llamar a la API. No necesita el modelo ni la clave.
- **Decisión:** La interfaz entrega la página y reenvía `/api/*`. No tiene lógica ni clave.
- **Alternativas descartadas:** Un solo contenedor con la página y la clave juntas, porque una falla en la
  página dejaría el secreto a la vista.
- **Costo:** Son dos imágenes que construir y mantener, cada una con su Dockerfile.

## D-06 Estado en un archivo y pausas en memoria

- **Estado:** vigente
- **Contexto:** El proyecto es chico y corre en una sola instancia. Las preguntas, los aciertos y la
  pausa del grafo son pocos datos.
- **Decisión:** Las preguntas y los aciertos van en un JSON. El punto de pausa del grafo queda en
  memoria, así que si el servicio se reinicia el grafo vuelve a correr hasta la pausa.
- **Alternativas descartadas:** Una base de datos, que es demasiado para un proyecto de este tamaño.
- **Costo:** No sirve con varias instancias a la vez, no hay copia de respaldo y la consola pierde sus
  eventos al reiniciar (LIM-06).

## D-07 Sin inicio de sesión, solo en el propio equipo

- **Estado:** vigente
- **Contexto:** Las cuentas y los roles quedaron fuera del alcance, y el portal solo se prueba en un
  computador.
- **Decisión:** Compose publica los puertos solo en `127.0.0.1`.
- **Alternativas descartadas:** Cuentas y roles, que se dejaron fuera del alcance (RF-09).
- **Costo:** Cualquiera que llegue a la página puede aprobar preguntas (LIM-04).

## D-08 Indexar es un paso aparte y explícito

- **Estado:** vigente
- **Contexto:** Indexar manda el texto completo del reglamento a Google y gasta cuota.
- **Decisión:** `indexar_corpus.py` muestra qué enviaría y solo envía si se le pasa `--enviar`.
- **Alternativas descartadas:** Indexar al arrancar, porque el reglamento saldría hacia Google sin que
  quien levanta el proyecto lo sepa.
- **Costo:** Hay un paso manual antes de usar el modo real.

## D-09 Registros sin texto, consola con texto en memoria

- **Estado:** vigente
- **Contexto:** Una pregunta puede traer datos de una persona. Aun así, la consola tiene que mostrar cada
  paso para que se vea cómo funciona el sistema.
- **Decisión:** Los registros guardan el paso, el `trace_id`, cantidades y tiempos. El texto se guarda
  aparte, en memoria, y solo lo usa la consola.
- **Alternativas descartadas:** Escribir las preguntas y los fragmentos en los registros, donde quedarían
  guardados sin que nadie los controle.
- **Costo:** Para investigar un caso que ya pasó no hay texto que mirar.

## D-10 Gemini como modelo

- **Estado:** vigente
- **Contexto:** El servicio de portería ya usa Gemini. Cambiar de modelo obligaría a repetir la comparación
  de `docs/decision-arquitectura.md`, en la raíz del repositorio.
- **Decisión:** `gemini-3.5-flash-lite` para responder y proponer preguntas, y `gemini-embedding-001`
  para los embeddings, los mismos del proyecto de portería.
- **Alternativas descartadas:** Otro proveedor, que pediría una comparación nueva de costo y calidad y
  en este proyecto no hay tiempo para hacerla.
- **Costo:** Depende de la cuota y de que la API de Google esté disponible.
