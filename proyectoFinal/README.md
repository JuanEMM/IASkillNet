# Portal del trabajador

El reglamento interno casi nunca se lee. Este proyecto permite **preguntarle** en lenguaje
común, responde **citando el artículo**, y arma una **inducción** con preguntas que una persona
aprueba antes de que lleguen a los trabajadores. Tiene tres secciones: Reglamento interno,
Beneficios y Bonos.

> **Beneficios y Bonos son información inventada** para el ejercicio: no son beneficios reales de
> ninguna empresa. En el **reglamento interno** (`datos/reglamento.md`), el nombre de la empresa,
> la dirección, las personas, los teléfonos y los correos se reemplazaron por datos ficticios.

Este archivo explica cómo levantarlo. La ficha, los diagramas, las pruebas, los riesgos, las
decisiones y la guía de operación están en [docs/](docs/README.md), y el video de demostración,
en [video/](video/portal_trabajador_demo.mp4).

## Qué se puede hacer

| Pantalla | Para qué |
|---|---|
| Preguntar | Chat con respuestas y su fuente; cada fuente abre el texto original |
| Inducción | Responder situaciones y ver la corrección al instante |
| Revisión | La IA propone una pregunta y una persona la aprueba o descarta |
| Resultados | Aciertos y preguntas que más se fallan |
| Consola en vivo (`/#/consola`) | Cada paso de cada petición, mientras ocurre |

## Levantar el proyecto

No necesitas ninguna clave: parte en **modo simulado**. Los pasos se
probaron en Windows con PowerShell.

### Paso 1. Descargar

Con [Git](https://git-scm.com/downloads):

```powershell
git clone https://github.com/JuanEMM/IASkillNet.git
cd IASkillNet\proyectoFinal
```

Sin Git: en la página del repositorio, **Code → Download ZIP**, descomprime y abre una terminal
dentro de la carpeta `proyectoFinal`.

**Todos los comandos de este documento se ejecutan desde `proyectoFinal`.**

### Paso 2. Elegir una de las dos opciones

#### Opción A: con Docker (recomendada)

Solo necesitas [Docker Desktop](https://www.docker.com/products/docker-desktop/), **abierto** y
con el motor funcionando. No hace falta instalar Python ni Node.

```powershell
docker compose up -d --build
```

La primera vez descarga imágenes y paquetes: necesita internet y puede tardar varios minutos.

Abre <http://127.0.0.1:8080>. Abajo a la izquierda debe decir **Modo simulado**.

Para apagar: `docker compose down`. Para volver a encender: `docker compose up -d`.

#### Opción B: sin Docker

Necesitas [Python **3.13**](https://www.python.org/downloads/) y
[Node.js **24**](https://nodejs.org/). Tiene que ser Python 3.13: las versiones de las librerías
están fijadas para él, y con 3.15, por ejemplo, la instalación falla.

Preparar (una sola vez):

```powershell
py -3.13 -m venv venv
venv\Scripts\pip install -r requirements-dev.txt
Copy-Item .env.example .env
cd interfaz\web; npm ci; npm run build; cd ..\..
```

Levantar: abre **dos terminales**, las dos en `proyectoFinal`, y déjalas abiertas.

```powershell
# terminal 1: la API
venv\Scripts\python -m uvicorn servicio.main:app --port 8000
```

```powershell
# terminal 2: la interfaz
venv\Scripts\python -m uvicorn interfaz.main:app --port 8080
```

Abre <http://127.0.0.1:8080>. Se apaga con `Ctrl+C` en cada terminal.

### Paso 3. Comprobar que funciona

1. En **Preguntar**, escribe `¿Tengo seguro dental?`: responde con el dato y su fuente.
2. En **Revisión**, pulsa *Proponer una pregunta* y luego *Aprobar*.
3. En **Inducción**, responde las preguntas.

Consola en vivo: <http://127.0.0.1:8080/#/consola>. Documentación de la API:
<http://127.0.0.1:8000/docs>.

### Si algo falla

| Mensaje o síntoma | Qué hacer |
|---|---|
| `dockerDesktopLinuxEngine ... cannot find the file` | Docker Desktop está cerrado: ábrelo, espera y repite |
| `port is already allocated` o `error while attempting to bind` | Otro programa usa el puerto 8000 u 8080: ciérralo y repite |
| `py -3.13` no encuentra esa versión | Instala Python 3.13 |
| `No matching distribution found for onnxruntime` | El entorno se creó con otro Python: borra la carpeta `venv` y créalo con `py -3.13` |
| PowerShell no deja ejecutar `npm` (scripts deshabilitados) | Escribe `npm.cmd` en vez de `npm` |
| La página dice «Falta construir la página» | Repite la línea de `npm` y reinicia la interfaz |
| La página carga pero dice «Sin conexión» | La API no está encendida: revisa la terminal 1 o `docker compose ps` |
| En Linux falla *Proponer una pregunta* (no probado en Linux) | Probablemente es un permiso: `sudo chown -R 10001 datos/estado indice` |

## Cargar un reglamento propio

Opcional. Necesita Python (también si usas Docker) y `pdftotext`, que viene con Git para Windows.

```powershell
py -3.13 cargar_reglamento.py "ruta\al\reglamento.pdf"
```

Deja el texto ordenado por capítulos y artículos en `datos/privado/reglamento.md`, que
reemplaza al del repositorio. Después reinicia la API: con Docker, `docker compose restart api`;
sin Docker, `Ctrl+C` en la terminal 1 y vuelve a levantarla.

Hay además un reglamento corto e inventado, de 10 artículos (`datos/ejemplo/`), que usan las
pruebas. Para levantar el portal con él, pon `SOLO_EJEMPLO=1` en `.env` (si no existe: `Copy-Item .env.example .env`). Después,
con Docker ejecuta `docker compose up -d`; sin Docker, reinicia la API.

## Modos del modelo

| `MODELO` | Búsqueda y respuesta | Clave |
|---|---|---|
| `simulado` | Por palabras (BM25); copia las oraciones más parecidas | No |
| `real` o vacío | Embeddings de Gemini en Chroma y respuesta de Gemini | Sí |

Para usar el modo real:

1. Crea una clave en [Google AI Studio](https://aistudio.google.com/apikey).
2. Abre el archivo `.env` (si no existe: `Copy-Item .env.example .env`), pega tu clave a
   continuación de `GEMINI_API_KEY=` y pon `MODELO=real`. Ese archivo no se sube.
3. Construye el índice. El primer comando solo muestra qué se enviaría; el segundo **envía el
   texto a Google y gasta cuota**. El reglamento son unos 500 fragmentos: puede tardar varios
   minutos o chocar con el límite de la cuota gratuita (no se ha probado con Gemini).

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

## Cómo está armado

```
navegador ──> interfaz (8080) ──/api/*──> API FastAPI (8000) ──> modelo simulado
              React + proxy                                  └─> Chroma + Gemini
```

La interfaz no tiene lógica ni clave: solo entrega la página y reenvía a la API.

Cada consulta pasa por: filtro de seguridad → recuperación → descarte de fragmentos
sospechosos → prompt → modelo → limpieza de la salida → verificación de respaldo (cada cifra y
cada fuente deben estar en lo recuperado). Si no hay respaldo, responde que no lo encontró.

La inducción es un grafo de LangGraph: `proponer → comprobar → supervisar → publicar`. En
`supervisar` el grafo se detiene (`interrupt`) hasta que una persona decide.

```
servicio/             API: main, logica, cadena, buscador, rag_real, induccion, seguridad...
interfaz/             proxy (main.py) y página React (web/)
datos/                reglamento, beneficios, bonos, preguntas y el reglamento de ejemplo
tests/                pruebas sin clave ni red
cargar_reglamento.py  pasa un reglamento en PDF a datos/privado/
indexar_corpus.py     construye el índice de Chroma (modo real)
compose.yaml          API + interfaz
```

## API

| Método y ruta | Qué hace |
|---|---|
| `GET /salud` | Estado y modelo activo |
| `GET /secciones`, `GET /documentos/{id}` | Secciones cargadas y texto de un artículo |
| `POST /consultas` | `{"pregunta": "...", "seccion": "bonos"}` (sección opcional) |
| `POST /induccion/preguntas` | Proponer una pregunta |
| `GET /induccion/pendientes` | Preguntas por aprobar |
| `POST /induccion/preguntas/{id}/decision` | `{"aprobar": true}` |
| `GET /induccion/practica`, `POST /induccion/respuestas` | Practicar y corregir |
| `GET /induccion/resumen` | Resultados |
| `GET /trazas?desde=0` | Eventos que muestra la consola |

## Pruebas

Con el entorno de la opción B:

```powershell
venv\Scripts\python -m pytest
```

Usan los documentos de ejemplo, sin clave ni red. El camino real se prueba con embeddings y
modelo falsos.

## Seguridad y límites

- **No hay inicio de sesión**: cualquiera que abra la página puede aprobar preguntas. Por eso
  Compose publica los puertos solo en el propio equipo.
- La clave entra por variable de entorno; las imágenes no incluyen `.env`, el reglamento
  privado ni el índice.
- Los registros guardan cantidades y largos, no el texto. La consola sí muestra el texto en
  pantalla (en memoria); se apaga con `CONSOLA_MUESTRA_TEXTO=0`.
- `ENTORNO` es `desarrollo` (por omisión) o `produccion`. En `produccion` la consola no muestra el
  texto, salvo que `CONSOLA_MUESTRA_TEXTO=1`, que es lo que trae `.env.example`.
- El filtro contra intentos de manipulación funciona por patrones: frena las formas comunes, no
  todas.
- El modo simulado busca por palabras: puede no encontrar algo dicho de otra forma o traer un
  artículo vecino. Sus preguntas de inducción son básicas, y por eso se aprueban a mano.
- El estado (preguntas y aciertos) va en un archivo JSON y las trazas viven en memoria.
- Después de cambiar los documentos hay que reconstruir el índice del modo real.
