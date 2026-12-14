# Guía de operación

Los comandos se ejecutan desde `proyectoFinal/` y se probaron en Windows con PowerShell. La
instalación paso a paso está en [el README](../README.md).

## Requisitos

| Forma de uso | Necesitas |
|---|---|
| Con Docker (recomendada) | Docker Desktop abierto, internet la primera vez, puertos 8000 y 8080 libres |
| Sin Docker | Python 3.13 (no 3.15), Node.js 24, puertos 8000 y 8080 libres |
| Cargar un reglamento propio | Python y `pdftotext` (viene con Git para Windows) |
| Modo real | Además, una clave de Google AI Studio |

## Configuración

Las variables van en `.env` (se copia de `.env.example`) y no se suben a git.

| Variable | Valores | Para qué | La recibe con Docker |
|---|---|---|---|
| `GEMINI_API_KEY` | vacía o tu clave | Clave de Gemini, solo para el modo real. Es secreta | Sí |
| `ENTORNO` | `desarrollo` (por omisión) o `produccion` | Lo informa `/salud`. En producción la consola oculta el texto, salvo que `CONSOLA_MUESTRA_TEXTO` diga otra cosa | Sí |
| `MODELO` | `simulado`, `real` o vacío | Quién responde. Vacío equivale a `real` sin exigirlo. En `.env.example` y en Compose viene `simulado` | Sí |
| `PERMITIR_RESPALDO` | `0` o `1` | Con 1, si falta la clave atiende el modo simulado | Sí |
| `CONSOLA_MUESTRA_TEXTO` | `0` o `1` | Si la consola muestra preguntas y fragmentos. `.env.example` trae 1 | Sí |
| `SOLO_EJEMPLO` | `0` o `1` | Con 1 usa el reglamento corto de ejemplo, no el completo ni `datos/privado/` | Sí |
| `ESTADO_DIR` | una carpeta | Dónde se guardan preguntas y aciertos (por omisión `datos/estado/`) | No |
| `API_URL` | dirección de la API | La usa la interfaz. Compose ya la define | La fija Compose |

## Cómo arrancar

Con Docker:

```powershell
docker compose up -d --build
```

Sin Docker, después de instalar (ver el README), en dos terminales:

```powershell
venv\Scripts\python -m uvicorn servicio.main:app --port 8000
```

```powershell
venv\Scripts\python -m uvicorn interfaz.main:app --port 8080
```

## Cómo comprobar que funciona

| Qué hacer | Resultado esperado |
|---|---|
| Abrir <http://127.0.0.1:8000/salud> | `"estado":"ok"` y `"modelo_activo":"simulado"` |
| Abrir <http://127.0.0.1:8080> | La página, con «Modo simulado» abajo a la izquierda |
| Preguntar `¿Tengo seguro dental?` | 50% con tope de 10 UF, con su fuente |
| Revisión → Proponer → Aprobar → Inducción | La pregunta aprobada aparece en la práctica |
| `venv\Scripts\python -m pytest` | Todas las pruebas pasan: 49 al 2026-12-14 (requiere la instalación sin Docker) |

## Cómo detener

Con Docker: `docker compose down`. Las preguntas y los resultados quedan en `datos/estado/`.
Sin Docker: `Ctrl+C` en cada terminal.

## Problemas frecuentes

| Síntoma | Causa y solución |
|---|---|
| `dockerDesktopLinuxEngine ... cannot find the file` | Docker Desktop está cerrado |
| `port is already allocated` | Otro programa usa el 8000 o el 8080 |
| `No matching distribution found for onnxruntime` | El entorno no es de Python 3.13: bórralo y usa `py -3.13 -m venv venv` |
| La consulta responde 503 `configuracion_incompleta` | Se pidió el modo real sin clave: pon `MODELO=simulado` |
| 503 `modelo_no_disponible` con «el indice no esta construido» | Falta indexar: `indexar_corpus.py --enviar` |
| La página dice «Sin conexión» | La API no está encendida |
| Cambié `.env` y no pasa nada | Con Docker: `docker compose up -d` (no basta `restart`). Sin Docker: reinicia la API |
