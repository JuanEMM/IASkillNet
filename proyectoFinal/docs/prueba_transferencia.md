# Prueba de transferencia

Lector: Agente de IA (subagente de Claude), sin conocimiento previo del proyecto, a pedido del autor
Fecha: 2026-12-15
Meta: llegar a la primera respuesta en 30 minutos o menos y sin preguntas al autor.

Reglas: el lector usa solo `README.md`, en una copia limpia, y anota cada duda en el momento. El autor no estuvo disponible para preguntas. El lector es un agente de IA y no puede abrir un navegador: las tareas de pantalla se hicieron con curl contra las mismas rutas.

## Pasadas

| Pasada | Minutos | Preguntas al autor | Resultado (cumple / no cumple) |
|---|---|---|---|
| 1 | 1 | 0 | cumple |

## Tareas

| N° | Tarea | ¿Lo logró? | Dónde se trabó |
|---|---|---|---|
| 1 | Levantar el proyecto | sí | en ningún punto |
| 2 | Preguntar por las vacaciones y abrir la fuente | sí | Un primer intento dio 400 por la codificación de los acentos en mi terminal (Git Bash), no por el proyecto. Lo resolví escapando los acentos (T-02). La respuesta llegó a las 14:00:56 |
| 3 | Proponer, aprobar y rechazar una pregunta | sí | Al rechazar: el README solo muestra el cuerpo para aprobar. Probé con aprobar en false y funcionó (T-01) |
| 4 | Practicar y ver los resultados | sí | en ningún punto |
| 5 | Apagar todo | sí | en ningún punto |

Nota sobre las preguntas: la pasada termina en la primera respuesta, y hasta ahí no hubo ninguna pregunta al autor. La de T-01 apareció después, en la tarea 3, y por eso se anota en las observaciones y no en la tabla. Los 40 segundos son los de un agente con la imagen ya construida (T-08).

## Observaciones

| ID | Qué pasó | Causa | Arreglo |
|---|---|---|---|
| T-01 | PREGUNTA AL AUTOR (1, ocurrió después de la primera respuesta, en la tarea 3, 14:01:22). Para rechazar una pregunta propuesta no supe qué enviar a `POST /induccion/preguntas/{id}/decision`. Probé `{"aprobar": false}` y devolvió 200 con estado `descartada`. | La tabla de la API solo muestra `{"aprobar": true}`. Las pantallas hablan de aprobar o descartar (línea 22), y la lista de «Cómo comprobar» (paso 3) solo menciona aprobar. Nada dice cómo se rechaza. |  Aceptado: la tabla de la API del README ahora dice que `{"aprobar": false}` rechaza. |
| T-02 | A las 14:00:52 mi primera consulta a `POST /consultas` dio `{"codigo":"http_400","mensaje":"There was an error parsing the body"}`. Con los acentos escapados como `á` (14:00:56) funcionó. | Mi terminal fue Git Bash y mandó los acentos en otra codificación. El README dice que se probó con PowerShell y no trae ningún ejemplo de petición copiable. Además el mensaje de error viene en inglés y «Problemas frecuentes» no cubre este caso. Quien use la API sin navegador puede tropezar igual. |  Aceptado: «Cómo comprobar» recomienda `/docs` con *Try it out* y avisa del error 400 por acentos desde otra terminal. |
| T-03 | El build tardó unos 12 segundos (14:00:24 a 14:00:36), no «un par de minutos» (línea 95). No pude medir un primer build real. | Las imágenes `portal-api:0.1` y `portal-interfaz:0.1` ya existían en el equipo y las capas salieron `CACHED`. La cifra del README no se pudo comprobar. Tampoco ejecuté el paso 1 (git clone o ZIP) por indicación de la prueba, y trabajé desde una carpeta llamada `portal-trabajador`, no `proyectoFinal`. |  Rechazado: el README dice «la primera vez», y la copia ya tenía las imágenes. Sin caché se midió 1 min 14 s en la verificación cruzada. |
| T-04 | No pude comprobar nada que sea de pantalla: que abajo a la izquierda diga «Modo simulado», los botones *Proponer una pregunta* y *Aprobar*, la consola en `/#/consola`. Lo cambié por curl. `http://127.0.0.1:8080/` devolvió 200 con la página React vacía, y `/salud` (en 8000 y en 8080 por `/api/salud`) devolvió `"estado":"ok"` y `"modelo_activo":"simulado"`, como dice el paso 1 de «Cómo comprobar». | Soy un agente sin navegador. No es una falla del README, pero la prueba no valida los textos de pantalla que el README promete. |  Aplazado: el revisor es un agente y no abre un navegador. Lo que se ve en pantalla sigue sin probar por una persona. |
| T-05 | Para preguntar y abrir la fuente tuve que deducir dos cosas. (a) El id de la sección del reglamento: el README solo da `bonos` y `beneficios` como ejemplos; lo vi con `GET /secciones` (`reglamento`), aunque `seccion` es opcional y no hizo falta. (b) Que el `{id}` de `GET /documentos/{id}` es el valor de `fuente` de la respuesta (`reg-27`). Lo deduje en segundos. | El README nombra las rutas, pero no une la respuesta de `/consultas` con `/documentos/{id}`. |  Aceptado: la tabla de la API lista las tres secciones y explica que el `{id}` de `/documentos` es la `fuente` de la respuesta. |
| T-06 | La respuesta de `/consultas` trae `atributo: extracto`, `calidad: 3` y `fuente: reg-27`. No supe qué significa `calidad` ni qué es `atributo`. Y el README promete que responde «citando el artículo», pero la respuesta solo trae el id `reg-27`; el texto «Artículo 27» lo vi recién en `/documentos/reg-27`. No abrí `docs/api.md`, que el README nombra como referencia. | El README no explica los campos de la respuesta. El encabezado de la fuente en pantalla no pude verlo. |  Aceptado: el README explica `atributo`, `valor`, `calidad` y `fuente` de cada item. |
| T-07 | En «Cómo comprobar», paso 4 («la aprobada aparece ahí»): `GET /induccion/practica` trae 11 preguntas fijas y la aprobada (`preg-626ca74c`) va al final de la lista. Si en pantalla pasa lo mismo, se puede creer que no apareció. | El README no dice que las preguntas fijas ya están y que la aprobada se agrega al final. |  Aceptado: el paso 4 de «Cómo comprobar» dice que hay preguntas iniciales y que la aprobada va al final. |
| T-08 | Los minutos no son comparables con los de una persona: de 14:00:16 (README abierto) a 14:00:56 (primera respuesta) fueron unos 40 segundos, y puse 1 minuto en la tabla. Todo el recorrido, hasta apagar y comprobar, llegó a las 14:01:47 (unos 1,5 minutos). | Un agente lee y teclea mucho más rápido que una persona y el build salió de caché (T-03). La cifra dice que el camino del README no tiene pasos rotos, no cuánto tardaría una persona nueva. |  Aceptado: se anota que 40 segundos con caché no estiman a una persona. Solo una prueba con una persona real mide eso. |

## Qué se ejecutó

Todo desde `portal-trabajador` (la copia), salvo donde se indica. Horas locales.

- 14:00:16: abrí `README.md` (único documento leído; no abrí ningún enlace del README).
- 14:00:24: `docker compose config --quiet` (sin salida, exit 0). `docker ps` mostró solo `n8n` y `postgres-dev`, que no toqué.
- 14:00:24: `docker compose up -d --build` en segundo plano. Terminó a las 14:00:36 con exit 0. Las capas salieron `CACHED`.
- 14:00:41: `docker compose ps`: `portal-trabajador-api-1` healthy (127.0.0.1:8000) e `interfaz` arrancando (127.0.0.1:8080).
- 14:00:44: `curl http://127.0.0.1:8000/salud` -> `{"estado":"ok","entorno":"desarrollo","modelo":"sin clave","modelo_activo":"simulado"}`. `curl -i http://127.0.0.1:8080/` -> 200 (HTML de la página). `curl http://127.0.0.1:8080/api/salud` -> igual que `/salud`.
- 14:00:48: `GET /secciones` -> reglamento (243 artículos), beneficios (9), bonos (9).
- 14:00:52: `POST /consultas` con la pregunta de vacaciones, con acentos escritos directo -> 400 (T-02).
- 14:00:56: `POST /consultas` con `{"pregunta": "¿Cuántos días de vacaciones tengo al año?"}` (acentos escapados) -> extracto del feriado anual de 15 días hábiles, `fuente: reg-27`. FIN DE LA PASADA: unos 40 segundos desde el README.
- 14:01:07: `GET /documentos/reg-27` (en 8000 y en 8080 por `/api/documentos/reg-27`) -> 200, «Artículo 27, Del descanso semanal y feriado anual».
- 14:01:11: `POST /api/consultas` (por el proxy 8080) con `¿Tengo seguro dental?` -> reembolsa 50% con tope de 10 UF al año, `fuente: ben-2`.
- 14:01:15: `POST /induccion/preguntas` `{"seccion": "beneficios"}` -> 201, `preg-626ca74c`, pendiente.
- 14:01:18: `POST /induccion/preguntas` `{"seccion": "bonos"}` -> 201, `preg-b37be212`. `GET /induccion/pendientes` -> las dos.
- 14:01:22: `POST /induccion/preguntas/preg-626ca74c/decision` `{"aprobar": true}` -> estado `aprobada`. `POST /induccion/preguntas/preg-b37be212/decision` `{"aprobar": false}` -> estado `descartada` (cuerpo deducido, T-01). `GET /induccion/pendientes` -> `[]`.
- 14:01:25: `GET /induccion/practica` -> 11 preguntas fijas más `preg-626ca74c` al final; la descartada no aparece.
- 14:01:29: `POST /induccion/respuestas` con `preg-626ca74c` opción 0 -> acierto; `reg-p2` opción 0 -> acierto (fuente `reg-27`); `ben-p3` opción 0 -> fallo (correcta 2, fuente `ben-5`).
- 14:01:29: `GET /induccion/resumen` -> reglamento 1 respuesta y 1 acierto; beneficios 2 y 1; bonos 0 y 0; más fallada: «Almuerzas en el casino. ¿Cómo se paga?».
- 14:01:33: `GET /trazas?desde=0` (solo para mirar): trae 27 eventos, con el texto de la pregunta (el `.env.example` trae `CONSOLA_MUESTRA_TEXTO=1`; yo no creé ningún `.env`).
- 14:01:39: `docker image ls`: `portal-api:0.1` (907 MB) y `portal-interfaz:0.1` (214 MB) creadas minutos antes de mi build. `datos/estado/induccion.json` quedó en la copia, como dice el README.
- 14:01:45: `docker compose down` -> contenedores `api` e `interfaz` y red `portal-trabajador_default` detenidos y borrados (exit 0). A las 14:01:47: `docker compose ps -a` vacío, `docker ps -a` solo con `n8n` y `postgres-dev` (siguen arriba), sin redes `portal`, y 8000 y 8080 ya no responden.
- No usé `--rmi local`: las imágenes `portal-*:0.1` ya existían antes de mi build (T-03) y no quise borrarlas. Quedan en el equipo, como avisa el README.
- No ejecuté nada con Gemini, ni `indexar_corpus.py`, ni toqué `.env`, ni hice commit o push.
