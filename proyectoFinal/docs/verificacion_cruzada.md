# Verificación cruzada del despliegue

Revisor: Agente de IA (subagente de Claude), sin conocimiento previo del proyecto, a pedido del autor
Repositorio revisado: copia del árbol de trabajo de proyectoFinal del 2026-12-15 (sin commit; no se ejecutó el git clone del README)
Fecha: 2026-12-15
Se siguió únicamente: README.md

Esta verificación la hizo un agente de IA que no había visto el proyecto, no una persona. No pudo abrir un navegador: las filas de pantalla se comprobaron con curl, y la etiqueta «Modo simulado» no se vio en pantalla. Las decisiones sobre los hallazgos las tomó el autor.

## Resultado por criterio
- VC-1 (clon limpio): PASA - `docker compose up -d --build` construyó las dos imágenes con lo que había en la carpeta, sin tocar nada más; luego `docker compose build --no-cache` (sin caché, con descargas de pip y npm) terminó con exit 0 en 1 min 14 s.
- VC-2 (configuración documentada): PASA - existe `.env.example` con 7 de las 8 variables (GEMINI_API_KEY, ENTORNO, MODELO, PERMITIR_RESPALDO, CONSOLA_MUESTRA_TEXTO, SOLO_EJEMPLO, ESTADO_DIR; falta API_URL, que Compose define) cada una con un comentario encima, y la tabla de «Configuración» del README explica las 8 (tipo, valores, para qué); `docker compose config --quiet` terminó con exit 0 sin imprimir nada.
- VC-3 (arranque con un comando): PASA - con la carpeta sin `.env`, `docker compose up -d --build` creó la red y los dos contenedores y terminó con exit 0 (8 s, con caché; sin caché la construcción tarda 1 min 14 s).
- VC-4 (servicios sanos y alcanzables): PASA - `docker compose ps` mostró `portal-trabajador-api-1` y `portal-trabajador-interfaz-1` en `Up (healthy)`; `curl http://127.0.0.1:8000/salud` dio HTTP 200 con `{"estado":"ok",...,"modelo_activo":"simulado"}`, `http://127.0.0.1:8080/` dio 200 con el HTML de la página, `http://127.0.0.1:8000/docs` dio 200 y `http://127.0.0.1:8080/api/trazas?desde=0` (lo que lee la consola) devolvió los eventos.
- VC-5 (comportamiento verificable): PASA - las 4 filas se hicieron con curl contra las mismas direcciones (no abrí el navegador): /salud con `"estado":"ok"` y `"modelo_activo":"simulado"`; `¿Tengo seguro dental?` devolvió «reembolsa el 50% ... tope de 10 UF al año» con fuente `ben-2` y `/documentos/ben-2` devolvió el texto original; proponer una pregunta (beneficios) dio 201 pendiente y aprobar dio 200 `"estado":"aprobada"`; `/induccion/practica?seccion=beneficios` pasó de 3 a 4 preguntas y la aprobada (`preg-a7c11d7d`) aparece, y al responderla dio `"acierto":true`. La etiqueta «Modo simulado» de la esquina no la vi en pantalla: solo comprobé que el texto está en el JS de la página y que /salud informa `simulado`.
- VC-6 (sin secretos y apagado limpio): PASA - en la copia no hay `.env` (solo `.env.example`), `datos/privado` quedó vacío y la búsqueda de `AIza`, `sk-` y `GEMINI_API_KEY` con valor no dio nada; en las dos imágenes (reconstruidas sin caché) no hay `.env`, ni `privado`, ni PDF, ni los patrones, y la única variable con «KEY» es `GPG_KEY` de la imagen base de Python (clave pública, no secreta); dentro del contenedor `GEMINI_API_KEY=[]`; `docker compose down` quitó los 2 contenedores y la red `portal-trabajador_default`, y después `docker ps -a` solo muestra n8n y postgres-dev y `docker network ls` solo bridge, host, none y n8n_default.

## Hallazgos
- Hallazgo 1 (VC-5): `POST /induccion/preguntas` sin cuerpo respondió 422 «falta este campo»; la tabla «API» del README no dice qué cuerpo lleva, y hubo que abrir `/openapi.json` (enlazado desde /docs) para saber que es `{"seccion":"beneficios"}`; tampoco dice el cuerpo de `POST /induccion/respuestas` (lo probé con `{"pregunta_id":"...","opcion":0}` y funcionó).
  Decisión: aceptado - la tabla «API» del README ahora trae el cuerpo de `POST /induccion/preguntas` y de `POST /induccion/respuestas`.
- Hallazgo 2 (VC-2): `API_URL` está en la tabla de «Configuración» del README pero no en `.env.example` (el README dice que Compose ya la define); el `.env.example` queda con 7 variables y la tabla tiene 8.
  Decisión: aceptado - la tabla de configuración explica que `API_URL` no está en `.env.example` porque Compose la define, y que por omisión apunta a `http://127.0.0.1:8000`.
- Hallazgo 3 (VC-2): en la ruta «Con Docker» el README nunca manda copiar `.env.example` a `.env` (el `Copy-Item` está solo en el Paso 2 «solo sin Docker»); levanta bien igual porque `compose.yaml` trae valores por omisión (modelo simulado, sin clave), pero la sección «Configuración» dice que las variables van en `.env` y no aclara que con Docker es opcional hasta que quieras cambiar algo.
  Decisión: aceptado - el README dice que con Docker no hace falta crear un `.env`: sin él arranca en modo simulado y sin clave.
- Hallazgo 4 (VC-6): `docker compose down` dejó las imágenes `portal-api:0.1` (907 MB) y `portal-interfaz:0.1` (214 MB) en el equipo; el README no dice cómo borrarlas (por ejemplo `docker compose down --rmi local`), y «Cómo detener» no avisa que quedan.
  Decisión: aceptado - «Cómo detener» avisa que las imágenes quedan en el equipo y trae `docker compose down --rmi local` para borrarlas.
- Hallazgo 5 (VC-3): la primera corrida de `docker compose up -d --build` tardó 8 s porque casi todas las capas venían de caché de Docker, así que no medí el «varios minutos» del README con el primer comando; con `docker compose build --no-cache` tardó 1 min 14 s.
  Decisión: aceptado - el README ya no dice «varios minutos» sino «un par de minutos»; sin caché se midió 1 min 14 s.
- Hallazgo 6 (VC-1): al subir, Docker creó en la carpeta `datos/estado`, `datos/privado` e `indice` (están en `.gitignore`, no son del repositorio); en un clon real no existen hasta el primer `up`, y el README solo avisa de `datos/estado` en «Cómo detener».
  Decisión: aceptado - el README dice que Docker crea `datos/estado/`, `datos/privado/` e `indice/` la primera vez y que git las ignora.

## Qué se ejecutó
Todo desde `proyectoFinal` (la copia), sin `.env` y sin clave. Hora de primer comando: 13:55:30. Hora de término del apagado: 13:58:31. Tiempo total: unos 3 minutos.

- 13:55:30 — `date`, `ls -la`, `docker ps -a`, `docker network ls`: estado inicial (solo n8n y postgres-dev; redes bridge, host, none y n8n_default).
- 13:55:37 — `docker compose up -d --build` (Paso «Opción A»): terminó 13:55:45, exit 0, 8 s, capas en caché.
- 13:55:50 — revisión de archivos de la copia (`.env.example`, `.dockerignore`, `.gitignore`, `compose.yaml`, listado de carpetas).
- 13:55:58 — `docker compose ps` y `docker ps -a`: api y interfaz en `healthy`.
- 13:56:03 — `curl` a `:8000/salud`, `:8080/`, `:8000/docs`, `:8080/api/salud`, `:8000/secciones`.
- 13:56:08 — `POST /api/consultas` con `¿Tengo seguro dental?` (vía el proxy de 8080, como lo haría la página).
- 13:56:12 — `GET /documentos/ben-2` y `POST /induccion/preguntas` sin cuerpo (422); lectura de `/openapi.json` para ver el cuerpo.
- 13:56:23 — `POST /api/induccion/preguntas` con `{"seccion":"beneficios"}` (201) y `GET /api/induccion/pendientes`.
- 13:56:27 — `POST .../preguntas/preg-a7c11d7d/decision` con `{"aprobar": true}` (200) y pendientes vacío.
- 13:56:33 — `GET /api/induccion/practica` (aparece la aprobada), `POST /api/induccion/respuestas` (acierto) y `GET /api/induccion/resumen`.
- 13:56:37 — `GET /api/trazas?desde=0` y `docker compose config --quiet` (exit 0).
- 13:56:45 — búsqueda de secretos en la copia (`find` de `.env*`, `grep` de `AIza`, `sk-`, `GEMINI_API_KEY`) y en las imágenes con `docker run --rm --entrypoint sh <imagen> -c "..."`.
- 13:57:01 — `docker compose build --no-cache` (extra, no está en el README): terminó 13:58:15, exit 0, 1 min 14 s.
- 13:58:24 — segunda búsqueda de secretos en las imágenes reconstruidas.
- 13:58:29 — `docker compose exec api` para ver `GEMINI_API_KEY` (vacía); 13:58:29 `docker compose down` (README «Cómo detener»): terminó 13:58:31, exit 0.
- 13:58:31 — `docker ps -a`, `docker network ls`, `ls datos/estado` (queda `induccion.json`, como dice el README) y `curl` a 8000 y 8080 (sin respuesta: puertos libres).

No se usó Gemini, no se ejecutó `indexar_corpus.py`, no se hizo commit ni push, y no se tocaron n8n ni postgres-dev.
