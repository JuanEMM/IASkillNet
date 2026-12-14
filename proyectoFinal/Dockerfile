# Imagen de la API del portal. Lo normal es construirla con Compose, desde esta carpeta:
#     docker compose up -d --build
# Se construye sin secretos ni documentos privados (ver .dockerignore): la clave entra al
# arrancar, y datos/privado/, el indice y el estado se montan como volumenes.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TZ=America/Santiago

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN useradd --create-home --uid 10001 app
# las unicas carpetas donde el servicio escribe
RUN mkdir -p indice datos/estado && chown app:app indice datos/estado

COPY servicio/ servicio/
COPY datos/ datos/
COPY indexar_corpus.py .

USER app

EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=3s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request as u; \
u.urlopen('http://127.0.0.1:8000/salud')"

CMD ["uvicorn", "servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]
