# Portal del trabajador

El reglamento interno casi nunca se lee. Este proyecto permite **preguntarle** en lenguaje
común, responde **citando el artículo**, y arma una **inducción** con preguntas que una persona
aprueba antes de que lleguen a los trabajadores. Tiene tres secciones: Reglamento interno,
Beneficios y Bonos.

> **Beneficios y Bonos son información inventada** para el ejercicio: no son beneficios reales de
> ninguna empresa. El reglamento que viene en el repositorio (`datos/ejemplo/`) también es
> inventado. Un reglamento real se carga en el equipo y no se sube.

## Qué se puede hacer

| Pantalla | Para qué |
|---|---|
| Preguntar | Chat con respuestas y su fuente; cada fuente abre el texto original |
| Inducción | Responder situaciones y ver la corrección al instante |
| Revisión | La IA propone una pregunta y una persona la aprueba o descarta |
| Resultados | Aciertos y preguntas que más se fallan |
| Consola en vivo (`/#/consola`) | Cada paso de cada petición, mientras ocurre |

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
datos/                beneficios, bonos, preguntas y el reglamento de ejemplo
tests/                pruebas sin clave ni red
cargar_reglamento.py  pasa un reglamento en PDF a datos/privado/
indexar_corpus.py     construye el índice de Chroma (modo real)
compose.yaml          API + interfaz
```

## Ejecutar con Docker

Desde `proyectoFinal/`:

```bash
docker compose up -d --build
```

Abre <http://127.0.0.1:8080> (consola: <http://127.0.0.1:8080/#/consola>; documentación de la
API: <http://127.0.0.1:8000/docs>). Parte en modo simulado: no necesita clave. Se apaga con
`docker compose down`.

## Ejecutar sin Docker

Python 3.13 y Node 24, en PowerShell, desde `proyectoFinal/`:

```powershell
python -m venv venv
venv\Scripts\pip install -r requirements-dev.txt
Copy-Item .env.example .env
cd interfaz\web; npm ci; npm run build; cd ..\..
```

En una terminal la API y en otra la interfaz:

```powershell
venv\Scripts\python -m uvicorn servicio.main:app --port 8000
```

```powershell
venv\Scripts\python -m uvicorn interfaz.main:app --port 8080
```

## Cargar un reglamento propio

```powershell
venv\Scripts\python cargar_reglamento.py "ruta\al\reglamento.pdf"
```

Deja el texto ordenado por capítulos y artículos en `datos/privado/reglamento.md`, que
reemplaza al de ejemplo. Necesita `pdftotext` (viene con Git para Windows). Reinicia la API
después de cargarlo.

Para mostrar o entregar el proyecto solo con datos inventados, aunque exista un reglamento
cargado, pon `SOLO_EJEMPLO=1` en `.env` y reinicia.

## Modos del modelo

| `MODELO` | Búsqueda y respuesta | Clave |
|---|---|---|
| `simulado` | Por palabras (BM25); copia las oraciones más parecidas | No |
| `real` o vacío | Embeddings de Gemini en Chroma y respuesta de Gemini | Sí |

Para el modo real: pon `GEMINI_API_KEY` y `MODELO=real` en `.env` y construye el índice.

```powershell
venv\Scripts\python indexar_corpus.py            # muestra qué se enviaría, sin enviar
venv\Scripts\python indexar_corpus.py --enviar   # envía el texto a Google y gasta cuota
```

Con `PERMITIR_RESPALDO=1`, si falta la clave atiende el modo simulado.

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
- El modo simulado busca por palabras: puede no encontrar algo dicho de otra forma o traer un
  artículo vecino. Sus preguntas de inducción son básicas, y por eso se aprueban a mano.
- El estado (preguntas y aciertos) va en un archivo JSON y las trazas viven en memoria.
- Después de cambiar los documentos hay que reconstruir el índice del modo real.
