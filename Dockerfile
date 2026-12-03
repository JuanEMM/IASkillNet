# Imagen del servicio de porteria (Bloques 37 y 38). Construir desde la raiz del repositorio:
#     docker build -t servicio-porteria:0.3 .
# Se construye sin secretos (ni ENV, ni ARG, ni COPY de .env): la clave entra al arrancar,
# y el indice Chroma se monta como volumen:
#     docker run -d --name porteria -p 8000:8000 --env-file .env \
#       --mount type=bind,src="$(pwd)/indice_gate2",dst=/app/indice_gate2 servicio-porteria:0.3
FROM python:3.13-slim

# TZ: la hora de ingreso la pone el reloj del sistema, y el de un contenedor viene en UTC
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TZ=America/Santiago

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN useradd --create-home --uid 10001 app

# Solo lo que carga el servicio, con la estructura src/: logica.py busca el indice en /app/indice_gate2
COPY src/servicio/ src/servicio/
COPY src/datos_porteria.py src/servicio_rag.py src/consumir_gemini.py src/cliente.py src/

USER app

EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request as u; \
u.urlopen('http://127.0.0.1:8000/salud')"

CMD ["uvicorn", "servicio.main:app", "--app-dir", "src", "--host", "0.0.0.0", "--port", "8000"]
