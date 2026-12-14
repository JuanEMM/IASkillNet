# Servicio de portería

> **Proyecto final (Gate 3): [Portal del trabajador](proyectoFinal/README.md)**, sobre el reglamento
> interno, con su documentación en [proyectoFinal/docs/](proyectoFinal/docs/README.md). Lo que
> sigue describe el servicio de portería, un ejercicio anterior del curso.

Servicio para la portería de una planta que recibe camiones de transporte: extrae los datos de las guías de transporte, responde consultas sobre ingresos y procedimientos citando la fuente de cada dato, y busca el ingreso de hoy de un camión por su patente. Incluye una interfaz web mínima para probarlo. Los datos son simulados.

La API tiene cuatro operaciones, todas documentadas en http://127.0.0.1:8000/docs cuando está arriba:

- `GET /salud`: dice si el servicio está listo y qué modelo atiende.
- `POST /consultas`: recibe `{"pregunta": "..."}` (de 3 a 500 caracteres) y devuelve los datos encontrados, cada uno con su fuente.
- `POST /extracciones`: recibe `{"texto": "..."}` con el texto de una guía (de 20 a 2000 caracteres) y devuelve sus datos.
- `GET /ingresos/{patente}`: el ingreso de hoy de un camión. La patente son cuatro letras y dos dígitos (BXKL45) o dos letras y cuatro dígitos (AB1234).

Los cuerpos van en JSON, con la cabecera `Content-Type: application/json`. Cada operación, con sus reglas, sus errores y ejemplos para copiar, está en `docs/api.md`.

Son dos servicios de Docker Compose: `api` (FastAPI) e `interfaz` (la página web de prueba, en `src/interfaz/`, que llama a la API).

## Requisitos

Siempre hace falta Git, para clonar el repositorio:

```
git clone https://github.com/JuanEMM/IASkillNet
cd IASkillNet
```

Hay dos formas de usar el proyecto.

**Con Docker** (completo: la API y la página web):

- Docker con Compose, en ejecución (en Windows y macOS, Docker Desktop abierto). Comprueba con `docker compose version`.
- Los puertos 8000 y 8080 libres en tu equipo. `docker ps --filter publish=8000` muestra si lo usa otro contenedor; `netstat -ano | findstr :8000` (Windows) o `lsof -i :8000` (macOS y Linux), si lo usa otro programa.
- Conexión a internet, para construir las imágenes y para llamar a Gemini.

**Sin Docker necesitas** (solo la API, sin página web):

- Python 3.13, la versión de la imagen. Con Python 3.15 la instalación falla (`onnxruntime==1.31.1` no se distribuye para esa versión). Comprueba con `py -0` (Windows) o `python3.13 --version` (macOS y Linux).
- El puerto 8000 libre.
- Conexión a internet, para instalar las librerías.

Todos los comandos se ejecutan desde la raíz del repositorio.

## Instalación para desarrollo

Solo hace falta para ejecutar las pruebas, los verificadores o la API sin Docker.

Windows (PowerShell):

```
py -3.13 -m venv venv
venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

macOS y Linux:

```
python3.13 -m venv venv
source venv/bin/activate
python -m pip install -r requirements-dev.txt
```

Instala siempre `requirements-dev.txt`: incluye `requirements.txt` (lo único que entra en la imagen) y suma pytest y las librerías de los demás scripts. Si PowerShell no deja ejecutar scripts, escribe `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` y vuelve a activar. En cmd se activa con `venv\Scripts\activate.bat`.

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

**Para probar las consultas sin clave,** en `.env` cambia la línea `MODELO=` por `MODELO=simulado`. Las extracciones de guías necesitan la clave siempre.

El archivo `.env` no se sube a git ni entra en las imágenes. La dirección con que la interfaz llega a la API (`API_URL`) ya está en `compose.yaml` y no hay que cambiarla.

Para revisar la composición usa siempre `docker compose config --quiet`, que no imprime nada si está bien. Sin `--quiet`, ese comando muestra la clave en la pantalla.

## Cómo arrancar

```
docker compose up -d --build
```

La primera construcción tarda unos minutos. La interfaz arranca cuando la API ya está sana. Cuando el comando termina, la solución queda en:

- API y su documentación: http://127.0.0.1:8000/docs
- Interfaz web: http://127.0.0.1:8080

**Sin Docker, solo la API,** con el entorno activo y desde la raíz:

```
python -m uvicorn servicio.main:app --app-dir src --port 8000
```

Lee el `.env` de la raíz. Sin clave, pon en él `MODELO=simulado` para que las consultas respondan. Se detiene con Ctrl+C. Agrega `--reload` si quieres que se reinicie al guardar cambios.

## Cómo comprobar que funciona

En las dos formas, http://127.0.0.1:8000/salud debe responder `"estado":"ok"`, con `"modelo":"configurado"` si definiste la clave o `"modelo":"sin clave"` si no. `modelo_activo` dice quién atiende las consultas: `real`, `simulado`, `respaldo` o `ninguno`. Con `ninguno` el servicio está en marcha, pero las consultas responderán 503.

**Con Docker:**

1. `docker compose ps` debe mostrar `api` e `interfaz` con estado `healthy` (puede tardar unos segundos).
2. En http://127.0.0.1:8080, escribe `BXKL45` en "Ingreso de hoy por patente" y pulsa Buscar: debe aparecer `"hora_ingreso": "07:40"` y `"fuente": "ingreso-0007"`. Funciona sin clave.
3. En el mismo lugar, pregunta `cuando ingreso el camion BXKL45` y pulsa Preguntar. Con clave, aparece un item con la fuente `ingreso-0007`. Sin clave, el error `configuracion_incompleta`; si además pusiste `MODELO=simulado`, `items` vacío (LIM-02).
4. Opcional, con el entorno de Python activo:

| Comando | Resultado esperado |
|---|---|
| `python src/verificar_stack.py` | 7 de 7 comprobaciones. Levanta la composición, la prueba y **la apaga** al terminar. Sin clave omite los 3 casos que llaman a Gemini. |
| `python src/verificar_dockerfile.py` | 7 de 7 reglas (imagen de la API). |
| `python src/verificar_dockerfile.py src/interfaz/Dockerfile` | 7 de 7 reglas (imagen de la interfaz). |
| `python src/buscar_secretos.py servicio-porteria:0.4` | 5 de 5 comprobaciones. |
| `python src/verificar_entrega.py` | 7 de 7 comprobaciones, cuando la verificación cruzada ya está registrada. |

**Sin Docker:** No hay web en el puerto 8080. Con la API arrancada, desde otra terminal con el entorno activo:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/salud'); print(r.status_code, r.json())"
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/ingresos/BXKL45'); print(r.status_code, r.json())"
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consultas', json={'pregunta': 'Quien registra la hora de ingreso?'}); print(r.status_code, r.text)"
```

La primera responde 200 con `'estado': 'ok'`. La segunda, 200 con la hora de ingreso `07:40`. La tercera, con `MODELO=simulado`, responde 200 con la fuente procedimiento_ingreso.md. En PowerShell, `curl` es otra orden: escribe `curl.exe`.

## Pruebas

Con el entorno activo, desde la raíz:

```
python -m pytest -q
```

No hace falta levantar el servicio. Sin clave, los casos que llaman a Gemini se omiten (aparecen como `s`) y el resto debe pasar. Si hay una clave en `.env`, algunos casos sí llaman a Gemini y gastan cuota.

## Cómo detener

```
docker compose down
```

Detiene y elimina los contenedores y la red. Las imágenes quedan para la próxima vez; `docker compose down --rmi all` las elimina también.

## Problemas frecuentes

- **`No matching distribution found for onnxruntime`.** El entorno se creó con otra versión de Python: borra la carpeta del entorno y créalo con 3.13.
- **`No module named pytest`.** Instalaste `requirements.txt`; instala `requirements-dev.txt`.
- **`ModuleNotFoundError: No module named 'servicio'`.** Falta `--app-dir src`, o no estás en la raíz del repositorio.
- **`[winerror 10048]` al arrancar sin Docker, o respuestas que no son las esperadas.** Otro programa usa el puerto 8000. En Windows, uvicorn puede incluso arrancar sin aviso si el otro escucha en otra dirección: compruébalo con `netstat -ano | findstr :8000` y detenlo, o cambia el número de `--port`.
- **`port is already allocated` o `address already in use`.** Otro contenedor o programa usa el puerto. Detenlo, o cambia el número de la izquierda en `ports` de `compose.yaml` (si lo haces, cambia también las direcciones al inicio de `src/verificar_stack.py`).
- **El error nombra `dockerDesktopLinuxEngine` o `docker daemon`.** Docker no está en ejecución: ábrelo y repite el comando.
- **`/salud` dice `sin clave` y la definiste en `.env`.** Las variables se fijan al crear el contenedor: ejecuta `docker compose up -d` otra vez. Una variable `GEMINI_API_KEY` definida en la terminal tiene prioridad sobre el `.env`.
- **503 `configuracion_incompleta`.** Falta la clave. **503 `modelo_no_disponible`.** Gemini no responde o se agotó la cuota (reintenta más tarde), o definiste `MODELO=real` sin clave.
- **500 `error_interno` en consultas o extracciones.** Revisa que la clave sea válida y mira `docker compose logs api`.
- **La interfaz responde 502 `api_no_disponible`.** La API no está en marcha: mira `docker compose logs api`.
- **En Linux, la API no puede escribir el índice.** El contenedor corre con un usuario sin privilegios: da permiso con `chmod -R a+rwX indice_gate2`.
- **`git status` muestra cambios en `indice_gate2/` después de consultar.** Es esperado: el índice rearma cada día los ingresos de ejemplo.
- **Una clave real quedó en un commit, una imagen o un mensaje.** Primero revócala y genera otra; limpiar viene después.

## Decisiones técnicas

El detalle de cada una, con las alternativas descartadas y lo que cuesta, está en `docs/decisiones.md`.

- **Índice real y modo simulado (D-01).** Las consultas usan Chroma y Gemini; el modo simulado recupera por palabras clave, sin red ni clave. El costo: no distingue el tema.
- **Sin clave, el servicio arranca igual (D-02).** `MODELO` vacío usa el real y las consultas dan 503 hasta tener clave; `MODELO=real` escrito y sin clave declara la API no sana. El respaldo solo actúa si se permite con `PERMITIR_RESPALDO=1`.
- **Un contrato en cada borde (D-03).** La entrada se valida con pydantic y los errores tienen siempre la misma forma, sin repetir lo que envió quien consulta.
- **Defensa en capas, no solo un prompt (D-04).** Un filtro revisa la pregunta, otro los fragmentos recuperados y otro la salida; además se descarta la respuesta que los documentos no respaldan. Los registros guardan longitudes y conteos, nunca textos.
- **Dos contenedores (D-05).** La interfaz solo llama a la API y no tiene acceso al modelo ni a la clave.
- **Documentación generada (D-06).** `docs/api.md` sale de ejecutar ejemplos contra el servicio, y un comando avisa si está viejo.
- **Búsqueda por patente sin modelo (D-07).** Es un dato exacto: se lee del registro y sigue disponible si Gemini cae. El costo es que solo mira los ingresos de hoy.
- **La patente y el RUT se validan por código (D-08).** Si no pasan, o la calidad es menor a 4, el guardia los confirma a mano.
- **Gemini como modelo (D-09).** La comparación con la alternativa está en `docs/decision-arquitectura.md`.

## Limitaciones conocidas

Cada una está en `docs/limitaciones.md`, con su origen, su efecto y lo que se decidió. LIM-01 y LIM-02 aplican al modo simulado (`MODELO=simulado` o respaldo); las demás, a ambos modos.

- **LIM-01. Busca por palabras, no por significado.** «¿A qué hora abre el casino?» contiene «hora» y recibe la respuesta sobre la hora de ingreso; «se cayó el sistema» no trae el texto de contingencia.
- **LIM-02. No responde sobre ingresos de camiones** en modo simulado: devuelve `items` vacío. La búsqueda por patente (`GET /ingresos/{patente}`) sí funciona.
- **LIM-03. Una orden disfrazada con guiones evade el filtro de entrada** («i-g-n-o-r-a»); la limpieza de la salida sigue ocultando instrucciones y claves.
- **LIM-04. No detecta una afirmación agregada** sin cifras a una respuesta correcta.
- **LIM-05. No detecta cifras escritas con letras.**
- **LIM-06. Los errores de validación salen en inglés** y, en la patente, como una expresión regular. El campo que falla sí se nombra.

Además, está pendiente de implementar el registro de la hora de salida de los camiones: solo se muestra la que ya está en los datos simulados. La prueba de transferencia con otra persona sigue pendiente: lo registrado en `docs/prueba_transferencia.md` es una simulación con un subagente de IA.

## Verificación cruzada

El registro de la revisión de un par, siguiendo solo este README, está en `docs/verificacion_cruzada.md`.

## Otros comandos de desarrollo

Con el entorno activo:

- `python src/consumir_gemini.py` envía una guía de ejemplo a Gemini y muestra el JSON extraído.
- `python src/prompts/test_consistencia.py` prueba cada prompt de `src/prompts/banco.py` tres veces (9 llamadas reales, gasta cuota).
- `python src/generar_api_md.py` vuelve a escribir `docs/api.md`; con `--comprobar` solo avisa si está desactualizado. No usa la clave.
- `python src/verificar_decisiones.py` cruza las decisiones y las limitaciones documentadas con el código.
- `python src/verificar_readme.py` comprueba que este README no mienta y `python src/probar_en_frio.py` sigue sus comandos sobre un clon limpio.

## Estructura de carpetas

La aplicación del servicio es `src/servicio/main.py`. Otros archivos con FastAPI que puedas encontrar (el api.py antiguo de la raíz o `src/primeros_endpoints/`) son ejercicios anteriores.

- `src/` : todo el código. La API está en `src/servicio/`, la interfaz en `src/interfaz/` (con su propio `Dockerfile`), las pruebas de la API en `src/tests/` y los verificadores sueltos en `src/`.
- `orden/`, `bloques/`, `vectorstore/`, `vectorstore_ejemplo/` y los `.json` y `.db` de la raíz: trabajo de módulos anteriores. El servicio no los usa.
- `docs/` : documentación técnica (ficha de diseño, diagramas, decisiones, registros).
- `indice_gate2/` : índice Chroma, que se monta como volumen en la API.
- `compose.yaml` y `Dockerfile` : la composición y la imagen de la API.
- `requirements.txt` : lo que la API necesita al ejecutarse. `requirements-dev.txt` suma las librerías de pruebas y de los demás scripts.
- `.env.example` : plantilla de las variables, sin valores secretos.

## Reglas que se mantienen durante todo el programa

- Ningún secreto (contraseña, llave de API, token) va escrito directamente en el código ni en ningún archivo que se suba al repositorio.
- Cada proyecto nuevo tiene su propio entorno virtual: no se comparten dependencias entre proyectos distintos.
- Todo el trabajo que se entrega en este programa vive en un repositorio de GitHub, sin excepción.
