# Servicio de portería

Servicio para la portería de una planta que recibe camiones de transporte: extrae los datos de las guías de transporte, responde consultas sobre ingresos y procedimientos citando la fuente de cada dato, y busca el ingreso de hoy de un camión por su patente. Incluye una interfaz web mínima para probarlo. Los datos son simulados.

Son dos servicios de Docker Compose: `api` (FastAPI) e `interfaz` (la página de prueba, que llama a la API).

## Requisitos

- Git, para clonar el repositorio.
- Docker con Compose, en ejecución (en Windows y macOS, Docker Desktop abierto). Comprueba con `docker compose version`.
- Los puertos 8000 y 8080 libres en tu equipo. `docker ps --filter publish=8000` muestra si lo usa otro contenedor; `netstat -ano | findstr :8000` (Windows) o `lsof -i :8000` (macOS y Linux), si lo usa otro programa.
- Conexión a internet, para construir las imágenes y para llamar a Gemini.
- Opcional, solo para los verificadores: Python 3.13 y las librerías de `requirements-dev.txt` (ver "Desarrollo sin Docker").

Todos los comandos se ejecutan desde la raíz del repositorio.

## Configuración

1. Copia el archivo de ejemplo:

| Sistema | Comando |
|---|---|
| Windows (PowerShell) | `Copy-Item .env.example .env` |
| Windows (cmd) | `copy .env.example .env` |
| macOS / Linux | `cp .env.example .env` |

2. Abre `.env` y completa los valores, sin comillas y sin espacios alrededor del signo igual:

| Variable | Tipo | De dónde sale |
|---|---|---|
| `GEMINI_API_KEY` | Secreto | Se genera en Google AI Studio (aistudio.google.com/apikey). Sin ella el servicio arranca igual: `/salud` informa `sin clave`, la búsqueda por patente funciona, y las consultas y extracciones responden 503. |
| `ENTORNO` | Configuración, opcional | `desarrollo` (valor por omisión) o `produccion`. |
| `MODELO` | Configuración, opcional | Quién atiende las consultas. Vacío (por omisión) o `real`: Chroma y Gemini. `simulado`: un manual en memoria y un modelo simulado, sin clave. Con `real` escrito y sin clave, la API se declara no sana. |
| `PERMITIR_RESPALDO` | Configuración, opcional | `0` (por omisión). `1` permite que un respaldo simulado atienda las consultas si falta la clave; `/salud` lo muestra. Ver `docs/respaldos.md`. |
| `OPENROUTER_API_KEY` | Secreto, opcional | El servicio no la usa y Compose no la entrega a los contenedores. Déjala vacía. |

El archivo `.env` no se sube a git ni entra en las imágenes. La dirección con que la interfaz llega a la API (`API_URL`) ya está en `compose.yaml` y no hay que cambiarla.

Para revisar la composición usa siempre `docker compose config --quiet`, que no imprime nada si está bien. Sin `--quiet`, ese comando muestra la clave en la pantalla.

## Cómo arrancar

```
docker compose up -d --build
```

La primera construcción tarda unos minutos. La interfaz arranca cuando la API ya está sana. Cuando el comando termina, la solución queda en:

- API y su documentación: http://127.0.0.1:8000/docs
- Interfaz web: http://127.0.0.1:8080

## Cómo comprobar que funciona

1. `docker compose ps` debe mostrar `api` e `interfaz` con estado `healthy` (puede tardar unos segundos).
2. http://127.0.0.1:8000/salud debe responder `"estado":"ok"`, con `"modelo":"configurado"` si definiste la clave o `"modelo":"sin clave"` si no.
3. En http://127.0.0.1:8080, escribe `BXKL45` en "Ingreso de hoy por patente" y pulsa Buscar: debe aparecer `"hora_ingreso": "07:40"` y `"fuente": "ingreso-0007"`. Funciona sin clave.
4. En el mismo lugar, pregunta `cuando ingreso el camion BXKL45` y pulsa Preguntar. Con clave, aparece un item con la fuente `ingreso-0007`; sin clave, el error `configuracion_incompleta`.
5. Opcional, con el entorno de Python activo:

| Comando | Resultado esperado |
|---|---|
| `python src/verificar_stack.py` | 7 de 7 comprobaciones. Levanta la composición, la prueba y **la apaga** al terminar. Sin clave omite los 3 casos que llaman a Gemini. |
| `python src/verificar_dockerfile.py` | 7 de 7 reglas (imagen de la API). |
| `python src/verificar_dockerfile.py src/interfaz/Dockerfile` | 7 de 7 reglas (imagen de la interfaz). |
| `python src/buscar_secretos.py servicio-porteria:0.4` | 5 de 5 comprobaciones. |
| `python src/verificar_entrega.py` | 7 de 7 comprobaciones, cuando la verificación cruzada ya está registrada. |

## Cómo detener

```
docker compose down
```

Detiene y elimina los contenedores y la red. Las imágenes quedan para la próxima vez; `docker compose down --rmi all` las elimina también.

## Problemas frecuentes

- **`port is already allocated` o `address already in use`.** Otro contenedor o programa usa el puerto. Detenlo, o cambia el número de la izquierda en `ports` de `compose.yaml` (si lo haces, cambia también las direcciones al inicio de `src/verificar_stack.py`).
- **El error nombra `dockerDesktopLinuxEngine` o `docker daemon`.** Docker no está en ejecución: ábrelo y repite el comando.
- **`/salud` dice `sin clave` y la definiste en `.env`.** Las variables se fijan al crear el contenedor: ejecuta `docker compose up -d` otra vez. Una variable `GEMINI_API_KEY` definida en la terminal tiene prioridad sobre el `.env`.
- **503 `configuracion_incompleta`.** Falta la clave. **503 `modelo_no_disponible`.** Gemini no responde o se agotó la cuota (reintenta más tarde), o definiste `MODELO=real` sin clave.
- **500 `error_interno` en consultas o extracciones.** Revisa que la clave sea válida y mira `docker compose logs api`.
- **La interfaz responde 502 `api_no_disponible`.** La API no está en marcha: mira `docker compose logs api`.
- **En Linux, la API no puede escribir el índice.** El contenedor corre con un usuario sin privilegios: da permiso con `chmod -R a+rwX indice_gate2`.
- **`git status` muestra cambios en `indice_gate2/` después de consultar.** Es esperado: el índice rearma cada día los ingresos de ejemplo.
- **Una clave real quedó en un commit, una imagen o un mensaje.** Primero revócala y genera otra; limpiar viene después.

## Limitaciones conocidas

Aplican al modo simulado (`MODELO=simulado` o respaldo). El detalle está en `docs/matriz_modelo.md`.

- **No responde sobre ingresos de camiones.** La recuperación simulada no incluye el registro de ingresos, así que «cuándo ingresó el camión BXKL45» devuelve `items` vacío. La búsqueda por patente (`GET /ingresos/{patente}`) sí funciona. Escenario MP-03.
- **La recuperación por palabras no distingue el tema.** Una pregunta como «¿A qué hora abre el casino?» contiene «hora» y recibe la respuesta sobre la hora de ingreso. Escenario MP-13.
- **El filtro de inyección lee palabras.** Una orden disfrazada («i-g-n-o-r-a») no se rechaza; la limpieza de la salida sigue ocultando instrucciones y claves. Ataque A-07 de `src/ataques.py`.
- **La red de fundamentación no lo ve todo.** Una afirmación agregada sin cifras o una cifra escrita con letras llegan al usuario; se revisan a mano (sondas H-04 y H-05). Riesgos y evidencias en `docs/matriz_riesgos.md`.

## Verificación cruzada

El registro de la revisión de un par, siguiendo solo este README, está en `docs/verificacion_cruzada.md`.

## Desarrollo sin Docker

El proyecto se desarrolla y se prueba con Python 3.13 (la versión de la imagen, `python:3.13-slim`).

| Paso | Windows (PowerShell) | macOS / Linux |
|---|---|---|
| Crear el entorno | `python -m venv venv` | `python3 -m venv venv` |
| Activarlo | `venv\Scripts\Activate.ps1` | `source venv/bin/activate` |
| Instalar librerías | `pip install -r requirements-dev.txt` | `pip install -r requirements-dev.txt` |

En PowerShell, si la ejecución de scripts está deshabilitada, escribe `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` y vuelve a activar. En cmd se activa con `venv\Scripts\activate.bat`.

Con el entorno activo:

- `uvicorn servicio.main:app --app-dir src --reload` levanta solo la API, en http://127.0.0.1:8000/docs, leyendo el `.env` de la raíz.
- `python -m pytest -q` ejecuta la tabla de casos; sin clave omite los que llaman a Gemini.
- `python src/consumir_gemini.py` envía una guía de ejemplo a Gemini y muestra el JSON extraído.
- `python src/prompts/test_consistencia.py` prueba cada prompt de `src/prompts/banco.py` tres veces (9 llamadas reales, gasta cuota).

## Estructura de carpetas

- `src/` : todo el código. La API está en `src/servicio/`, la interfaz en `src/interfaz/` (con su propio `Dockerfile`) y los verificadores sueltos en `src/`.
- `docs/` : documentación técnica (ficha de diseño, diagramas, decisiones, registros).
- `indice_gate2/` : índice Chroma, que se monta como volumen en la API.
- `compose.yaml` y `Dockerfile` : la composición y la imagen de la API.
- `requirements.txt` : lo que la API necesita al ejecutarse. `requirements-dev.txt` suma las librerías de pruebas y de los demás scripts.
- `.env.example` : plantilla de las variables, sin valores secretos.

## Reglas que se mantienen durante todo el programa

- Ningún secreto (contraseña, llave de API, token) va escrito directamente en el código ni en ningún archivo que se suba al repositorio.
- Cada proyecto nuevo tiene su propio entorno virtual: no se comparten dependencias entre proyectos distintos.
- Todo el trabajo que se entrega en este programa vive en un repositorio de GitHub, sin excepción.
