# Portal del trabajador

El reglamento interno casi nunca se lee. Este proyecto permite **preguntarle** en lenguaje
común, responde **citando el artículo**, y arma una **inducción** con preguntas que una persona
aprueba antes de que lleguen a los trabajadores. Tiene tres secciones: Reglamento interno,
Beneficios y Bonos.

> **Beneficios y Bonos son información inventada** para el ejercicio: no son beneficios reales de
> ninguna empresa. En el **reglamento interno** (`datos/reglamento.md`), el nombre de la empresa,
> la dirección, las personas, los teléfonos y los correos se reemplazaron por datos ficticios.

Este archivo explica cómo levantarlo. La ficha, los diagramas, las matrices, las decisiones, las
limitaciones están en [docs/](docs/README.md), y el video de
demostración, en [video/](video/portal_trabajador_demo.mp4).

## Qué se puede hacer

| Pantalla | Para qué |
|---|---|
| Preguntar | Chat con respuestas y su fuente; cada fuente abre el texto original |
| Inducción | Responder situaciones y ver la corrección al instante |
| Revisión | La IA propone una pregunta y una persona la aprueba o descarta |
| Resultados | Aciertos y preguntas que más se fallan |
| Consola en vivo (`/#/consola`) | Cada paso de cada petición, mientras ocurre |

## Requisitos

Los comandos se ejecutan desde `proyectoFinal` y se probaron en Windows con PowerShell.

| Forma de uso | Necesitas |
|---|---|
| Con Docker (recomendada) | [Docker Desktop](https://www.docker.com/products/docker-desktop/) abierto y con el motor funcionando, internet la primera vez, puertos 8000 y 8080 libres. No hace falta instalar Python ni Node |
| Sin Docker | [Python **3.13**](https://www.python.org/downloads/) (no 3.15: la instalación falla), [Node.js **24**](https://nodejs.org/), puertos 8000 y 8080 libres |
| Cargar un reglamento propio | Python y `pdftotext` (viene con Git para Windows) |
| Modo real | Además, una clave de [Google AI Studio](https://aistudio.google.com/apikey) |

No necesitas ninguna clave para probarlo: parte en **modo simulado**.

## Instalación

#### Paso 1. Descargar

Con [Git](https://git-scm.com/downloads):

```powershell
git clone https://github.com/JuanEMM/IASkillNet.git
cd IASkillNet\proyectoFinal
```

Sin Git: en la página del repositorio, **Code → Download ZIP**, descomprime y abre una terminal
dentro de la carpeta `proyectoFinal`.

**Todos los comandos de este documento se ejecutan desde `proyectoFinal`.**

#### Paso 2. Preparar el entorno (solo sin Docker)

Con Docker no hay nada que instalar: pasa a *Cómo arrancar*. Sin Docker, una sola vez:

```powershell
py -3.13 -m venv venv
venv\Scripts\pip install -r requirements-dev.txt
Copy-Item .env.example .env
cd interfaz\web; npm ci; npm run build; cd ..\..
```

`requirements-dev.txt` incluye `requirements.txt` (lo único que entra en la imagen) y suma pytest.

## Configuración

Las variables van en `.env` (se copia de `.env.example`, sin comillas ni espacios alrededor del
signo igual) y no se suben a git ni entran en las imágenes.

| Variable | Tipo | Valores | Para qué |
|---|---|---|---|
| `GEMINI_API_KEY` | Secreto | vacía o tu clave | Clave de Gemini, solo para el modo real. Vacía, el servicio arranca igual |
| `ENTORNO` | Configuración | `desarrollo` (por omisión) o `produccion` | Lo informa `/salud`. En producción la consola oculta el texto, salvo que `CONSOLA_MUESTRA_TEXTO` diga otra cosa |
| `MODELO` | Configuración | `simulado`, `real` o vacío | Quién responde. Vacío equivale a `real` sin exigirlo. En `.env.example` y en Compose viene `simulado` |
| `PERMITIR_RESPALDO` | Configuración | `0` o `1` | Con 1, si falta la clave atiende el modo simulado |
| `CONSOLA_MUESTRA_TEXTO` | Configuración | `0` o `1` | Si la consola muestra preguntas y fragmentos. `.env.example` trae 1 |
| `SOLO_EJEMPLO` | Configuración | `0` o `1` | Con 1 usa el reglamento corto de ejemplo, no el completo ni `datos/privado/` |
| `ESTADO_DIR` | Configuración | una carpeta | Dónde se guardan preguntas y aciertos (por omisión `datos/estado/`). Compose no la usa |
| `API_URL` | Configuración | dirección de la API | La usa la interfaz (por omisión `http://127.0.0.1:8000`). Compose ya la define, por eso no está en `.env.example` |

Para revisar la composición usa siempre `docker compose config --quiet`, que no imprime nada si
está bien: sin `--quiet`, ese comando muestra la clave en pantalla.

## Cómo arrancar

#### Opción A: con Docker

```powershell
docker compose up -d --build
```

La primera vez descarga imágenes y paquetes: necesita internet y tarda un par de minutos.
No hace falta crear un `.env`: sin él arranca en modo simulado y sin clave. Solo lo necesitas si
quieres cambiar alguna variable. Docker crea las carpetas `datos/estado/`, `datos/privado/` e
`indice/` la primera vez; git las ignora.

Abre <http://127.0.0.1:8080>. Abajo a la izquierda debe decir **Modo simulado**.

#### Opción B: sin Docker

Abre **dos terminales**, las dos en `proyectoFinal`, y déjalas abiertas.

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
2. En **Preguntar**, escribe `¿Tengo seguro dental?`: responde con el dato y su fuente.
3. En **Revisión**, pulsa *Proponer una pregunta* y luego *Aprobar*.
4. En **Inducción**, responde las preguntas: la aprobada aparece ahí, al final de la lista. Las demás son las preguntas iniciales del proyecto (`datos/preguntas.json`).

Consola en vivo: <http://127.0.0.1:8080/#/consola>. Documentación de la API:
<http://127.0.0.1:8000/docs>. Ahí puedes probar cada ruta con *Try it out*, que es lo más cómodo si
quieres usar la API sin la página (desde otra terminal, los acentos en el cuerpo pueden dar un
error 400).

## Cómo detener

Con Docker: `docker compose down`. Las preguntas y los resultados quedan en `datos/estado/`.
Las dos imágenes se quedan en tu equipo (unos 1,1 GB); para borrarlas, `docker compose down --rmi local`.
Sin Docker: `Ctrl+C` en cada terminal.

## Cargar un reglamento propio

Opcional. Necesita Python (también si usas Docker) y `pdftotext`, que viene con Git para Windows.

```powershell
py -3.13 cargar_reglamento.py "ruta\al\reglamento.pdf"
```

Deja el texto ordenado por capítulos y artículos en `datos/privado/reglamento.md`, que
reemplaza al del repositorio. Después reinicia la API: con Docker, `docker compose restart api`;
sin Docker, `Ctrl+C` en la terminal 1 y vuelve a levantarla.

Hay además un reglamento corto e inventado, de 10 artículos (`datos/ejemplo/`), que usan las
pruebas. Para levantar el portal con él, pon `SOLO_EJEMPLO=1` en `.env`. Después, con Docker
ejecuta `docker compose up -d`; sin Docker, reinicia la API.

## Modos del modelo

| `MODELO` | Búsqueda y respuesta | Clave |
|---|---|---|
| `simulado` | Por palabras (BM25); copia las oraciones más parecidas | No |
| `real` o vacío | Embeddings de Gemini en Chroma y respuesta de Gemini | Sí |

Para usar el modo real:

1. Crea una clave en [Google AI Studio](https://aistudio.google.com/apikey).
2. Abre el archivo `.env`, pega tu clave a continuación de `GEMINI_API_KEY=` y pon `MODELO=real`.
3. Construye el índice. El primer comando solo muestra qué se enviaría; el segundo **envía el
   texto a Google y gasta cuota**. El reglamento son unos 500 fragmentos: puede tardar varios
   minutos o chocar con el límite de la cuota gratuita (no se ha probado con Gemini, LIM-05).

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

Con `PERMITIR_RESPALDO=1`, si falta la clave atiende el modo simulado.

## Pruebas

Con el entorno de la opción B, desde `proyectoFinal`:

```powershell
venv\Scripts\python -m pytest -q
```

Usan los documentos de ejemplo, sin clave ni red. El camino real se prueba con embeddings y
modelo falsos.

## Decisiones técnicas

El detalle de cada una, con las alternativas descartadas y lo que cuesta, está en
[docs/decisiones.md](docs/decisiones.md).

- **Dos caminos (D-01).** El modo real usa Chroma y Gemini; el simulado, palabras (BM25), sin red ni clave.
- **Responder solo con respaldo (D-02).** Cada cifra y cada fuente deben estar en lo recuperado.
- **Aprobación humana antes de publicar (D-03).** El grafo de LangGraph se detiene hasta que una persona decide.
- **Documentos en Markdown, reglamento sin datos identificables (D-04).** `datos/privado/` lo reemplaza en el equipo y no se sube.
- **Dos contenedores (D-05).** La interfaz solo reenvía a la API: no tiene lógica ni clave.
- **Estado en un archivo y pausas en memoria (D-06).** Sin base de datos.
- **Sin inicio de sesión, solo en el propio equipo (D-07).** Compose publica los puertos en `127.0.0.1`.
- **Indexar es un paso explícito (D-08).** `indexar_corpus.py` solo envía con `--enviar`.
- **Registros sin texto (D-09).** La consola muestra el texto desde la memoria; los registros, solo cantidades y tiempos.
- **Gemini como modelo (D-10).** `gemini-3.5-flash-lite` y `gemini-embedding-001`.

## Limitaciones conocidas

Cada una está en [docs/limitaciones.md](docs/limitaciones.md), con su origen, su efecto y lo que
se decidió.

- **LIM-01.** El modo simulado busca por palabras: puede no encontrar algo dicho de otra forma o traer un artículo vecino.
- **LIM-02.** El filtro contra intentos de manipulación funciona por patrones: frena las formas comunes, no todas.
- **LIM-03.** La verificación de respaldo solo mira cifras en dígitos y fuentes.
- **LIM-04.** No hay inicio de sesión: cualquiera que abra la página puede aprobar preguntas.
- **LIM-05.** El modo real nunca se ejecutó con Gemini: tiempos y costos son solo del modo simulado.
- **LIM-06.** Las trazas viven en memoria y el estado va en un archivo JSON.
- **LIM-07.** Las preguntas de inducción del modo simulado son básicas, y por eso se aprueban a mano.
- **LIM-08.** No se ha probado en Linux ni en Mac.
- **LIM-09.** La matriz de pruebas, los ejemplos de la API y el video usan el reglamento corto de ejemplo.

Después de cambiar los documentos hay que reconstruir el índice del modo real.

## Estructura de carpetas

```
navegador ──> interfaz (8080) ──/api/*──> API FastAPI (8000) ──> modelo simulado
              React + proxy                                  └─> Chroma + Gemini
```

Cada consulta pasa por: filtro de seguridad → recuperación → descarte de fragmentos
sospechosos → prompt → modelo → limpieza de la salida → verificación de respaldo. Si no hay
respaldo, responde que no lo encontró. La inducción es un grafo de LangGraph:
`proponer → comprobar → supervisar → publicar`; en `supervisar` se detiene (`interrupt`).

```
servicio/             API: main, logica, cadena, buscador, rag_real, induccion, seguridad...
interfaz/             proxy (interfaz/main.py) y página React (web/)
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
| `POST /consultas` | `{"pregunta": "...", "seccion": "bonos"}` (sección opcional) |
| `POST /induccion/preguntas` | `{"seccion": "beneficios"}`: propone una pregunta |
| `GET /induccion/pendientes` | Preguntas por aprobar |
| `POST /induccion/preguntas/{id}/decision` | `{"aprobar": true}` aprueba y `{"aprobar": false}` rechaza |
| `GET /induccion/practica` | Preguntas aprobadas, para practicar |
| `POST /induccion/respuestas` | `{"pregunta_id": "...", "opcion": 0}`: corrige la respuesta |
| `GET /induccion/resumen` | Resultados |
| `GET /trazas?desde=0` | Eventos que muestra la consola |

Cada respuesta de `/consultas` trae `items`. En cada uno, `atributo` dice de qué trata, `valor` es la
respuesta, `calidad` va de 1 a 5 (el modo simulado siempre pone 3, porque copia un extracto) y
`fuente` es el id del artículo del que sale: ábrelo con `/documentos/{id}`.

La referencia con ejemplos reales está en [docs/api.md](docs/api.md).

## Problemas frecuentes

| Mensaje o síntoma | Qué hacer |
|---|---|
| `dockerDesktopLinuxEngine ... cannot find the file` | Docker Desktop está cerrado: ábrelo, espera y repite |
| `port is already allocated` o `error while attempting to bind` | Otro programa usa el puerto 8000 u 8080: ciérralo y repite |
| `py -3.13` no encuentra esa versión | Instala Python 3.13 |
| `No matching distribution found for onnxruntime` | El entorno se creó con otro Python: borra la carpeta `venv` y créalo con `py -3.13` |
| PowerShell no deja ejecutar `npm` (scripts deshabilitados) | Escribe `npm.cmd` en vez de `npm` |
| La página dice «Falta construir la página» | Repite la línea de `npm` y reinicia la interfaz |
| La página carga pero dice «Sin conexión» | La API no está encendida: revisa la terminal 1 o `docker compose ps` |
| La consulta responde 503 `configuracion_incompleta` | Se pidió el modo real sin clave: pon `MODELO=simulado` |
| 503 `modelo_no_disponible` con «el indice no esta construido» | Falta indexar: `indexar_corpus.py --enviar` |
| Cambié `.env` y no pasa nada | Con Docker: `docker compose up -d` (no basta `restart`). Sin Docker: reinicia la API |
| En Linux falla *Proponer una pregunta* (no probado en Linux) | Probablemente es un permiso: `sudo chown -R 10001 datos/estado indice` |
