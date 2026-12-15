# Portal del trabajador

Casi nadie lee el reglamento interno de su empresa. Este proyecto deja preguntárselo: escribes una duda con tus palabras y el portal responde citando el artículo de donde sale. También arma una inducción: una IA propone preguntas de práctica y una persona las aprueba antes de que las vea cualquier trabajador. Tiene tres secciones, que son el reglamento interno, los beneficios y los bonos.

> Los beneficios y los bonos son inventados para el ejercicio, no son los de ninguna empresa. En el reglamento interno (`datos/reglamento.md`) se cambiaron por datos ficticios el nombre de la empresa, la dirección, las personas, los teléfonos y los correos.

Este archivo explica cómo levantarlo. La ficha, los diagramas, las matrices, las decisiones y las limitaciones están en [docs/](docs/README.md), y el video de demostración en [video/](video/portal_trabajador_demo.mp4).

## Qué se puede hacer

El portal tiene cinco pantallas. En *Preguntar* escribes una duda y recibes la respuesta con su fuente, y cada fuente abre el texto original del artículo. En *Inducción* respondes situaciones y ves la corrección de inmediato. En *Revisión* la IA propone una pregunta y una persona la aprueba o la descarta. *Resultados* muestra los aciertos y las preguntas que más se fallan. Y la consola en vivo (`/#/consola`) va mostrando cada paso de cada petición mientras ocurre.

## Requisitos

Los comandos se ejecutan desde `proyectoFinal` y se probaron en Windows con PowerShell.

Lo más simple es usar Docker. Necesitas [Docker Desktop](https://www.docker.com/products/docker-desktop/) abierto y con el motor funcionando, internet la primera vez y los puertos 8000 y 8080 libres. No hace falta instalar Python ni Node.

Sin Docker necesitas [Python **3.13**](https://www.python.org/downloads/) (con la 3.15 la instalación falla), [Node.js **24**](https://nodejs.org/) y los mismos puertos libres.

Para cargar un reglamento propio hace falta Python y `pdftotext`, que viene con Git para Windows. Y para el modo real, además, una clave de [Google AI Studio](https://aistudio.google.com/apikey).

No necesitas ninguna clave para probarlo: parte en modo simulado.

## Instalación

#### Paso 1. Descargar

Con [Git](https://git-scm.com/downloads):

```powershell
git clone https://github.com/JuanEMM/IASkillNet.git
cd IASkillNet\proyectoFinal
```

Sin Git, entra a la página del repositorio, usa *Code → Download ZIP*, descomprime y abre una terminal dentro de la carpeta `proyectoFinal`.

Todos los comandos de este documento se ejecutan desde `proyectoFinal`.

#### Paso 2. Preparar el entorno (solo sin Docker)

Con Docker no hay nada que instalar, así que pasa a *Cómo arrancar*. Sin Docker, una sola vez:

```powershell
py -3.13 -m venv venv
venv\Scripts\pip install -r requirements-dev.txt
Copy-Item .env.example .env
cd interfaz\web; npm ci; npm run build; cd ..\..
```

`requirements-dev.txt` incluye `requirements.txt` (lo único que entra en la imagen) y suma pytest.

## Configuración

Las variables van en un archivo `.env`, que se copia de `.env.example` (sin comillas ni espacios alrededor del signo igual). Git lo ignora y no entra en las imágenes.

| Variable | Tipo | Valores | Para qué |
|---|---|---|---|
| `GEMINI_API_KEY` | Secreto | vacía o tu clave | La clave de Gemini, solo para el modo real. Vacía, el servicio arranca igual |
| `ENTORNO` | Configuración | `desarrollo` (por omisión) o `produccion` | Lo informa `/salud`. En producción la consola oculta el texto, salvo que `CONSOLA_MUESTRA_TEXTO` diga otra cosa |
| `MODELO` | Configuración | `simulado`, `real` o vacío | Quién responde. Vacío es como `real`, pero sin exigirlo. En `.env.example` y en Compose viene `simulado` |
| `PERMITIR_RESPALDO` | Configuración | `0` o `1` | Con 1, si falta la clave responde el modo simulado |
| `CONSOLA_MUESTRA_TEXTO` | Configuración | `0` o `1` | Si la consola muestra las preguntas y los fragmentos. `.env.example` trae 1 |
| `SOLO_EJEMPLO` | Configuración | `0` o `1` | Con 1 usa el reglamento corto de ejemplo, no el completo ni `datos/privado/` |
| `ESTADO_DIR` | Configuración | una carpeta | Dónde se guardan las preguntas y los aciertos (por omisión `datos/estado/`). Compose no la usa |
| `API_URL` | Configuración | dirección de la API | La usa la interfaz (por omisión `http://127.0.0.1:8000`). Compose ya la define, por eso no está en `.env.example` |

Para revisar el compose usa siempre `docker compose config --quiet`, que no imprime nada si está bien. Sin `--quiet` muestra la clave en pantalla.

## Cómo arrancar

#### Opción A: con Docker

```powershell
docker compose up -d --build
```

La primera vez descarga imágenes y paquetes, así que necesita internet y tarda un par de minutos. No hace falta crear un `.env`: sin él arranca en modo simulado y sin clave. Solo lo necesitas si quieres cambiar alguna variable. Docker crea las carpetas `datos/estado/`, `datos/privado/` e `indice/` la primera vez, y git las ignora.

Abre <http://127.0.0.1:8080>. Abajo a la izquierda tiene que decir *Modo simulado*.

#### Opción B: sin Docker

Abre dos terminales, las dos en `proyectoFinal`, y déjalas abiertas.

```powershell
# terminal 1: la API
venv\Scripts\python -m uvicorn servicio.main:app --port 8000
```

```powershell
# terminal 2: la interfaz
venv\Scripts\python -m uvicorn interfaz.main:app --port 8080
```

Abre <http://127.0.0.1:8080>.

## Cómo comprobar que funciona

1. <http://127.0.0.1:8000/salud> responde `"estado":"ok"` y `"modelo_activo":"simulado"`.
2. En *Preguntar*, escribe `¿Tengo seguro dental?`. Tiene que responder con el dato y su fuente.
3. En *Revisión*, pulsa *Proponer una pregunta* y luego *Aprobar*.
4. En *Inducción*, responde las preguntas. La que aprobaste aparece al final de la lista; las demás son las preguntas iniciales del proyecto (`datos/preguntas.json`).

La consola en vivo está en <http://127.0.0.1:8080/#/consola> y la documentación de la API en <http://127.0.0.1:8000/docs>. Ahí puedes probar cada ruta con *Try it out*, que es lo más cómodo si quieres usar la API sin la página. Desde otra terminal, los acentos en el cuerpo pueden dar un error 400.

## Cómo detener

Con Docker, `docker compose down`. Las preguntas y los resultados quedan en `datos/estado/`. Las dos imágenes se quedan en tu equipo (unos 1,1 GB); para borrarlas, `docker compose down --rmi local`.

Sin Docker, `Ctrl+C` en cada terminal.

## Cargar un reglamento propio

Es opcional. Necesita Python (también si usas Docker) y `pdftotext`, que viene con Git para Windows.

```powershell
py -3.13 cargar_reglamento.py "ruta\al\reglamento.pdf"
```

Deja el texto ordenado por capítulos y artículos en `datos/privado/reglamento.md`, y ese archivo reemplaza al del repositorio. Después reinicia la API: con Docker, `docker compose restart api`; sin Docker, `Ctrl+C` en la terminal 1 y vuelve a levantarla.

También hay un reglamento corto e inventado, de 10 artículos (`datos/ejemplo/`), que usan las pruebas. Para levantar el portal con él, pon `SOLO_EJEMPLO=1` en `.env` y, con Docker, ejecuta `docker compose up -d`; sin Docker, reinicia la API.

## Modos del modelo

| `MODELO` | Búsqueda y respuesta | Clave |
|---|---|---|
| `simulado` | Por palabras (BM25); copia las oraciones más parecidas | No |
| `real` o vacío | Embeddings de Gemini en Chroma, y respuesta de Gemini | Sí |

Para usar el modo real:

1. Crea una clave en [Google AI Studio](https://aistudio.google.com/apikey).
2. Abre el archivo `.env`, pega tu clave a continuación de `GEMINI_API_KEY=` y pon `MODELO=real`.
3. Construye el índice. El primer comando solo muestra qué se enviaría; el segundo envía el texto a Google y gasta cuota. El reglamento son unos 500 fragmentos, así que puede tardar varios minutos o chocar con el límite de la cuota gratuita. Ojo que todavía no se ha probado con Gemini (LIM-05).

Con Docker:

```powershell
docker compose run --rm api python indexar_corpus.py
docker compose run --rm api python indexar_corpus.py --enviar
docker compose up -d
```

Sin Docker (y después reinicia la API):

```powershell
venv\Scripts\python indexar_corpus.py
venv\Scripts\python indexar_corpus.py --enviar
```

Con `PERMITIR_RESPALDO=1`, si falta la clave responde el modo simulado.

## Pruebas

Con el entorno de la opción B, desde `proyectoFinal`:

```powershell
venv\Scripts\python -m pytest -q
```

Usan los documentos de ejemplo y no necesitan clave ni red. El camino real se prueba con embeddings y un modelo falsos.

## Decisiones técnicas

Cada decisión está explicada en [docs/decisiones.md](docs/decisiones.md), con lo que se descartó y lo que cuesta. Estas son las diez:

- D-01: hay dos caminos. El modo real usa Chroma y Gemini, y el simulado busca por palabras (BM25), sin red ni clave.
- D-02: una respuesta sale solo si sus cifras y sus fuentes están en lo recuperado.
- D-03: el grafo de LangGraph se detiene hasta que una persona aprueba cada pregunta, antes de publicarla.
- D-04: los documentos son Markdown, y el reglamento publicado no trae datos que identifiquen a nadie. `datos/privado/` lo reemplaza en tu equipo y no se sube.
- D-05: son dos contenedores, y la interfaz solo reenvía a la API: no tiene lógica ni clave.
- D-06: el estado va en un archivo y las pausas en memoria, sin base de datos.
- D-07: no hay inicio de sesión, y Compose publica los puertos solo en `127.0.0.1`.
- D-08: indexar es un paso aparte, y `indexar_corpus.py` solo envía con `--enviar`.
- D-09: los registros no llevan texto. La consola lo muestra desde la memoria y los registros guardan solo cantidades y tiempos.
- D-10: el modelo es Gemini, con `gemini-3.5-flash-lite` y `gemini-embedding-001`.

## Limitaciones conocidas

Cada una está en [docs/limitaciones.md](docs/limitaciones.md), con su origen, su efecto y lo que se decidió.

- LIM-01: el modo simulado busca por palabras. Puede no encontrar algo dicho de otra forma, o traer un artículo vecino.
- LIM-02: el filtro contra intentos de manipulación va por patrones. Frena las formas comunes, no todas.
- LIM-03: la verificación de respaldo solo mira cifras en dígitos y fuentes.
- LIM-04: no hay inicio de sesión, así que cualquiera que abra la página puede aprobar preguntas.
- LIM-05: el modo real nunca se ejecutó con Gemini. Los tiempos y los costos son solo del modo simulado.
- LIM-06: las trazas viven en memoria y el estado va en un archivo JSON.
- LIM-07: las preguntas de inducción del modo simulado son básicas, y por eso se aprueban a mano.
- LIM-08: no se ha probado en Linux ni en Mac.
- LIM-09: la matriz de pruebas, los ejemplos de la API y el video usan el reglamento corto de ejemplo.

Cada vez que cambies los documentos hay que reconstruir el índice del modo real.

## Estructura de carpetas

```
navegador ──> interfaz (8080) ──/api/*──> API FastAPI (8000) ──> modelo simulado
              React + proxy                                  └─> Chroma + Gemini
```

Una consulta pasa por el filtro de seguridad, la recuperación, el descarte de fragmentos sospechosos, el prompt, el modelo, la limpieza de la salida y la verificación de respaldo. Si no hay respaldo, el portal dice que no encontró nada. La inducción es un grafo de LangGraph, `proponer → comprobar → supervisar → publicar`, que se detiene en `supervisar` (`interrupt`).

```
servicio/             la API: main, logica, cadena, buscador, rag_real, induccion, seguridad...
interfaz/             el proxy (interfaz/main.py) y la página React (web/)
datos/                reglamento, beneficios, bonos, preguntas y el reglamento de ejemplo
tests/                pruebas sin clave ni red
docs/                 ficha, diagramas, matrices, decisiones, limitaciones y registro
cargar_reglamento.py  pasa un reglamento en PDF a datos/privado/
indexar_corpus.py     construye el índice de Chroma (modo real)
compose.yaml          API + interfaz
```

## API

| Método y ruta | Qué hace |
|---|---|
| `GET /salud` | Estado y modelo activo |
| `GET /secciones` | Secciones cargadas: `reglamento`, `beneficios` y `bonos` |
| `GET /documentos/{id}` | Texto de un artículo. El `{id}` es la `fuente` de una respuesta, por ejemplo `reg-27` |
| `POST /consultas` | `{"pregunta": "...", "seccion": "bonos"}` (la sección es opcional) |
| `POST /induccion/preguntas` | `{"seccion": "beneficios"}`: propone una pregunta |
| `GET /induccion/pendientes` | Preguntas por aprobar |
| `POST /induccion/preguntas/{id}/decision` | `{"aprobar": true}` aprueba y `{"aprobar": false}` rechaza |
| `GET /induccion/practica` | Preguntas aprobadas, para practicar |
| `POST /induccion/respuestas` | `{"pregunta_id": "...", "opcion": 0}`: corrige la respuesta |
| `GET /induccion/resumen` | Resultados |
| `GET /trazas?desde=0` | Los eventos que muestra la consola |

Cada respuesta de `/consultas` trae `items`. En cada uno, `atributo` dice de qué trata, `valor` es la respuesta, `calidad` va de 1 a 5 (el modo simulado siempre pone 3, porque copia un extracto) y `fuente` es el id del artículo de donde sale: se abre con `/documentos/{id}`.

Los ejemplos con respuestas reales están en [docs/api.md](docs/api.md).

## Problemas frecuentes

| Mensaje o síntoma | Qué hacer |
|---|---|
| `dockerDesktopLinuxEngine ... cannot find the file` | Docker Desktop está cerrado. Ábrelo, espera a que parta y repite |
| `port is already allocated` o `error while attempting to bind` | Otro programa usa el puerto 8000 u 8080. Ciérralo y repite |
| `py -3.13` no encuentra esa versión | Instala Python 3.13 |
| `No matching distribution found for onnxruntime` | El entorno se creó con otro Python. Borra la carpeta `venv` y créala de nuevo con `py -3.13` |
| PowerShell no deja ejecutar `npm` (scripts deshabilitados) | Escribe `npm.cmd` en vez de `npm` |
| La página dice «Falta construir la página» | Repite la línea de `npm` y reinicia la interfaz |
| La página carga pero dice «Sin conexión» | La API no está encendida. Mira la terminal 1 o `docker compose ps` |
| La consulta responde 503 `configuracion_incompleta` | Se pidió el modo real sin clave. Pon `MODELO=simulado` |
| 503 `modelo_no_disponible` con «el indice no esta construido» | Falta indexar: `indexar_corpus.py --enviar` |
| Cambié `.env` y no pasa nada | Con Docker hay que hacer `docker compose up -d`; `restart` no basta. Sin Docker, reinicia la API |
| En Linux falla *Proponer una pregunta* (no se probó en Linux) | Probablemente es un permiso: `sudo chown -R 10001 datos/estado indice` |
