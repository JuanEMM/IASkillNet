# Imagen de la interfaz de porteria (Bloque 38). Se construye solo con lo que hay en
# src/interfaz/; lo normal es construirla con Compose, desde la raiz:
#     docker compose build interfaz
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN useradd --create-home --uid 10001 app

COPY main.py interfaz/main.py

USER app

EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request as u; \
u.urlopen('http://127.0.0.1:8000/salud')"

CMD ["uvicorn", "interfaz.main:app", "--host", "0.0.0.0", "--port", "8000"]
