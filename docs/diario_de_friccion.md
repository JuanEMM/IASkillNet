# Diario de fricción del caso modelo

Proyecto seguido: porteria-ajeno, un clon de este repositorio (commit 71f39a4) con un README de seis líneas que solo decía `docker compose up` y la dirección `/docs`.

Cómo se hizo: el 2026-12-09, en Windows 11, sin Docker ni clave, con un entorno virtual nuevo y las peticiones enviadas desde Python. El recorrido lo hizo un asistente de IA que ya conocía el código: una persona nueva puede detenerse en más lugares.

Cada fila es un momento en que el recorrido se detuvo o hubo que adivinar.

| Nº | Qué pasó | Qué faltaba | Sección |
|----|----------|-------------|---------|
| 1 | La raíz trae 18 entradas y src trae 86, sin ninguna guía de cuál es el servicio. | Qué hay en cada carpeta. | Estructura |
| 2 | En la raíz hay un api.py que es otra aplicación de FastAPI, con POST /consulta. Se podía arrancar esa por error. | Cuál es la aplicación del servicio. | Estructura |
| 3 | El README solo decía docker compose up. No se sabía si hacía falta Docker, qué Python ni qué puertos. | Lo que hay que tener antes de empezar. | Requisitos |
| 4 | Con el Python por omisión del equipo, 3.15, la instalación falló: no hay distribución de onnxruntime==1.31.1. | La versión de Python que sirve. | Requisitos |
| 5 | Con requirements.txt instalado, pytest respondió No module named pytest. | Los pasos de instalación. | Instalación |
| 6 | Con pytest instalado a mano las pruebas pasaron, pero hay dos archivos de requisitos y nada dice cuál usar. | Qué archivo instalar y para qué. | Instalación |
| 7 | La suite omitió 6 pruebas y nada decía por qué. | Qué se espera al ejecutar las pruebas sin clave. | Pruebas |
| 8 | Sin Docker no se sabía cómo arrancar. Salió de la última línea del Dockerfile, que necesita --app-dir src. | El comando para arrancar sin contenedor. | Cómo arrancar |
| 9 | /salud respondió estado ok, con modelo sin clave y modelo_activo ninguno. No se sabía si era un error. | Qué debe verse cuando todo va bien. | Cómo comprobar |
| 10 | POST /consultas respondió 503 configuracion_incompleta. Nada decía que hace falta una clave o MODELO=simulado. | Cómo consultar sin clave. | Configuración |
| 11 | El archivo .env.example no aparece al listar la carpeta y ninguna variable estaba explicada. | Cada variable, si es secreto y su valor por omisión. | Configuración |
| 12 | No se sabía qué enviar a /consultas: con el campo question respondió 422. | Las operaciones y el cuerpo de cada una. | Descripción |
| 13 | /ingresos/1234 respondió 422. El formato de la patente solo aparecía en el mensaje de error. | El formato de la patente. | Descripción |
| 14 | No había forma de saber que existe una interfaz web en src/interfaz. | Qué partes tiene el servicio. | Descripción |
| 15 | Con MODELO=simulado, preguntar a qué hora abre el casino respondió quién registra la hora de ingreso. | Lo que se sabe que no hace bien. | Limitaciones |
| 16 | Con MODELO=simulado, preguntar cuándo ingresó el camión BXKL45 devolvió items vacío, aunque /ingresos/BXKL45 sí lo tiene. | Lo que el modo simulado no responde. | Limitaciones |
| 17 | Con MODELO=simulado, /extracciones siguió respondiendo 503 por falta de clave. | Qué operaciones necesitan clave. | Limitaciones |
| 18 | Hay un modo simulado y otro real, y nada explica por qué. | Las razones de esa elección. | Decisiones |
| 19 | Con python -m http.server en el puerto 8000, uvicorn arrancó sin ningún aviso y los dos quedaron en el mismo puerto. | Cómo saber quién usa el puerto. | Problemas frecuentes |
| 20 | Un segundo uvicorn en el puerto 8000 dijo Application startup complete y después falló con el error 10048. | Qué hacer cuando el puerto está ocupado. | Problemas frecuentes |
