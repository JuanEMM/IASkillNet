# Imagen de la interfaz. Se construye solo con lo que hay en interfaz/; lo normal es hacerlo
# con Compose, desde proyectoFinal/:
#     docker compose build interfaz

# Etapa 1: las librerias de Python, antes que cualquier codigo
FROM python:3.13-slim AS base
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Etapa 2: construir la pagina de React
FROM node:24-alpine AS pagina
WORKDIR /web
COPY web/package.json web/package-lock.json ./
RUN npm ci
COPY web/ .
RUN npm run build

# Etapa 3: la interfaz que la entrega, ya sin Node
FROM base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN useradd --create-home --uid 10001 app

COPY main.py interfaz/main.py
COPY --from=pagina /web/dist interfaz/web/dist

USER app

EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request as u; \
u.urlopen('http://127.0.0.1:8000/salud')"

CMD ["uvicorn", "interfaz.main:app", "--host", "0.0.0.0", "--port", "8000"]
