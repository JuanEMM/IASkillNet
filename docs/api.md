# Referencia de la API

Generado por `src/generar_api_md.py`: cada respuesta es la que el servicio devuelve. No se edita a mano.

Direccion base: http://127.0.0.1:8000

Salvo que un ejemplo diga otra cosa, se obtiene sin clave y con `MODELO=simulado`. Los valores entre `<` y `>` cambian en cada peticion.

La linea de Python imprime un diccionario de Python: se lee `None`, `True` y `False` donde el JSON dice `null`, `true` y `false`.

## GET /salud

Comprobar el servicio.

Dice si hay clave del modelo, nunca cual es, y quien atiende las consultas:
real, simulado, respaldo o ninguno.

**Campos de la respuesta**

| Campo | Significado |
|-------|-------------|
| `estado` | ok si el servicio puede arrancar con lo pedido; error si se pidio el modelo real y no esta. |
| `entorno` | Valor de ENTORNO: desarrollo o produccion. |
| `modelo` | configurado si hay GEMINI_API_KEY; sin clave si no. |
| `modelo_activo` | Quien atiende las consultas: real, simulado, respaldo o ninguno. Con ninguno, las consultas responden 503. |
| `motivo` | Solo con estado error: por que no hay modelo. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 503 | Se pidio el modelo real, no esta disponible y no se permitio el respaldo. |

**Ejemplos**

#### E-01. El servicio esta listo

```
curl -s http://127.0.0.1:8000/salud
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/salud'); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "estado": "ok",
  "entorno": "desarrollo",
  "modelo": "sin clave",
  "modelo_activo": "simulado"
}
```

#### E-02. Se pidio el modelo real y no hay clave

Se obtiene arrancando el servicio con `MODELO=real` y sin `GEMINI_API_KEY`.

```
curl -s http://127.0.0.1:8000/salud
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/salud'); print(r.status_code, r.json())"
```

Respuesta: estado **503**.

```json
{
  "estado": "error",
  "entorno": "desarrollo",
  "modelo": "sin clave",
  "modelo_activo": "ninguno",
  "motivo": "falta GEMINI_API_KEY"
}
```

## POST /extracciones

Extraer los datos de una guia.

Extrae los datos de la guia y marca los que el guardia debe confirmar.

La patente y el RUT se validan por codigo: un dato invalido o con calidad
menor a 4 trae requiere_confirmacion en true.

**Cuerpo (JSON)**

| Campo | Regla | Descripcion |
|-------|-------|-------------|
| `texto` | 20 a 2000 caracteres | Texto de la guia de transporte, tal como lo escribe o dicta el conductor, entre 20 y 2000 caracteres. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 422 | Entrada invalida. |
| 503 | Gemini no responde tras los reintentos, o el servicio arranco sin su clave: usar el ingreso manual de contingencia. |

**Ejemplos**

#### E-07. Una guia con RUT y patente correctos

Se genero con un doble en lugar de Gemini: muestra la forma de la respuesta y la validacion por codigo, no lo que extrae el modelo real. En el servicio hace falta la clave.

```
curl -s -X POST http://127.0.0.1:8000/extracciones \
  -H "Content-Type: application/json" \
  -d '{"texto": "Guia de despacho N 100231. Remitente: Agricola Los Aromos, Rancagua. Destinatario: Centro de Distribucion Santiago Sur, Av. Las Industrias 1450, San Bernardo. Chofer: Juan Perez, RUT 12.345.678-5. Patente: BXKL45. Carga: fruta fresca, 1200 kg en 40 bultos. Origen: Rancagua. Destino: Santiago."}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/extracciones', json={'texto': 'Guia de despacho N 100231. Remitente: Agricola Los Aromos, Rancagua. Destinatario: Centro de Distribucion Santiago Sur, Av. Las Industrias 1450, San Bernardo. Chofer: Juan Perez, RUT 12.345.678-5. Patente: BXKL45. Carga: fruta fresca, 1200 kg en 40 bultos. Origen: Rancagua. Destino: Santiago.'}, timeout=60); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "trace_id": "<id de la peticion>",
  "dateInput": "<fecha y hora de la extraccion>",
  "items": [
    {
      "atributo": "rut",
      "valor": "12.345.678-5",
      "calidad": 5,
      "requiere_confirmacion": false
    },
    {
      "atributo": "patente",
      "valor": "BXKL45",
      "calidad": 5,
      "requiere_confirmacion": false
    }
  ]
}
```

#### E-08. Un RUT con digito verificador malo pide confirmacion

Se genero con un doble en lugar de Gemini: muestra la forma de la respuesta y la validacion por codigo, no lo que extrae el modelo real. En el servicio hace falta la clave.

```
curl -s -X POST http://127.0.0.1:8000/extracciones \
  -H "Content-Type: application/json" \
  -d '{"texto": "Guia de despacho N 100231. Remitente: Agricola Los Aromos, Rancagua. Destinatario: Centro de Distribucion Santiago Sur, Av. Las Industrias 1450, San Bernardo. Chofer: Juan Perez, RUT 12.345.678-9. Patente: BXKL45. Carga: fruta fresca, 1200 kg en 40 bultos. Origen: Rancagua. Destino: Santiago."}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/extracciones', json={'texto': 'Guia de despacho N 100231. Remitente: Agricola Los Aromos, Rancagua. Destinatario: Centro de Distribucion Santiago Sur, Av. Las Industrias 1450, San Bernardo. Chofer: Juan Perez, RUT 12.345.678-9. Patente: BXKL45. Carga: fruta fresca, 1200 kg en 40 bultos. Origen: Rancagua. Destino: Santiago.'}, timeout=60); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "trace_id": "<id de la peticion>",
  "dateInput": "<fecha y hora de la extraccion>",
  "items": [
    {
      "atributo": "rut",
      "valor": "12.345.678-9",
      "calidad": 5,
      "requiere_confirmacion": true
    },
    {
      "atributo": "patente",
      "valor": "BXKL45",
      "calidad": 5,
      "requiere_confirmacion": false
    }
  ]
}
```

#### E-09. Un texto demasiado corto para ser una guia

```
curl -s -X POST http://127.0.0.1:8000/extracciones \
  -H "Content-Type: application/json" \
  -d '{"texto": "hola"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/extracciones', json={'texto': 'hola'}, timeout=60); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "texto",
      "problema": "String should have at least 20 characters"
    }
  ]
}
```

#### E-10. Extraer sin clave

Se obtiene arrancando el servicio sin `GEMINI_API_KEY`, aun con `MODELO=simulado`.

```
curl -s -X POST http://127.0.0.1:8000/extracciones \
  -H "Content-Type: application/json" \
  -d '{"texto": "Guia de despacho N 100231. Remitente: Agricola Los Aromos, Rancagua. Destinatario: Centro de Distribucion Santiago Sur, Av. Las Industrias 1450, San Bernardo. Chofer: Juan Perez, RUT 12.345.678-5. Patente: BXKL45. Carga: fruta fresca, 1200 kg en 40 bultos. Origen: Rancagua. Destino: Santiago."}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/extracciones', json={'texto': 'Guia de despacho N 100231. Remitente: Agricola Los Aromos, Rancagua. Destinatario: Centro de Distribucion Santiago Sur, Av. Las Industrias 1450, San Bernardo. Chofer: Juan Perez, RUT 12.345.678-5. Patente: BXKL45. Carga: fruta fresca, 1200 kg en 40 bultos. Origen: Rancagua. Destino: Santiago.'}, timeout=60); print(r.status_code, r.json())"
```

Respuesta: estado **503**.

```json
{
  "codigo": "configuracion_incompleta",
  "mensaje": "Falta la variable de entorno GEMINI_API_KEY. Usa el ingreso manual de contingencia."
}
```

## POST /consultas

Consultar ingresos y procedimientos.

Devuelve los datos encontrados en los procedimientos y en los registros de ingreso.

Cada item trae su fuente. Si los documentos no cubren la pregunta, items va vacia.
Una respuesta vacia no es un si ni un no: no se encontro un texto que la responda. Con
MODELO=simulado la busqueda es por palabras y puede salir vacia aunque haya un texto sobre
el tema, si se pregunta de otra forma.
En un procedimiento, la fuente es la etiqueta de un texto escrito en el codigo del servicio:
no es un archivo que se pueda abrir.

calidad va de 1 a 5, y menor a 4 es parcial o dudoso. En un ingreso es la calidad anotada
en el registro. Con MODELO=simulado es siempre 5 y no dice si el dato responde la pregunta.

Con MODELO=simulado solo cubre tres temas: quien registra la hora de ingreso, como se validan
la patente y el RUT, y que hacer si el modelo o la API no responden.
En ese modo no busca en los registros de ingreso: para eso esta GET /ingresos/{patente}.

**Cuerpo (JSON)**

| Campo | Regla | Descripcion |
|-------|-------|-------------|
| `pregunta` | 3 a 500 caracteres | Pregunta del guardia o del supervisor, entre 3 y 500 caracteres. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 422 | Entrada invalida. |
| 503 | Gemini no responde tras los reintentos, o el servicio arranco sin su clave: usar el ingreso manual de contingencia. |

**Ejemplos**

#### E-03. Una pregunta que los procedimientos responden

```
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "Quien registra la hora de ingreso?"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consultas', json={'pregunta': 'Quien registra la hora de ingreso?'}, timeout=60); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "trace_id": "<id de la peticion>",
  "items": [
    {
      "atributo": "contexto",
      "valor": "La hora de ingreso la registra el sistema con su propio reloj.",
      "calidad": 5,
      "fuente": "procedimiento_ingreso.md"
    }
  ],
  "fuentes": [
    "procedimiento_ingreso.md"
  ]
}
```

#### E-04. Una pregunta que los documentos no cubren (items vacio)

```
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "Cual es el menu del casino?"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consultas', json={'pregunta': 'Cual es el menu del casino?'}, timeout=60); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "trace_id": "<id de la peticion>",
  "items": [],
  "fuentes": []
}
```

#### E-05. Falta el campo pregunta

```
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"question": "quien registra la hora"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consultas', json={'question': 'quien registra la hora'}, timeout=60); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "Field required"
    }
  ]
}
```

#### E-06. Sin clave y sin modo simulado

Se obtiene arrancando el servicio sin `GEMINI_API_KEY` y con `MODELO` vacio.

```
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "Quien registra la hora de ingreso?"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consultas', json={'pregunta': 'Quien registra la hora de ingreso?'}, timeout=60); print(r.status_code, r.json())"
```

Respuesta: estado **503**.

```json
{
  "codigo": "configuracion_incompleta",
  "mensaje": "Falta la variable de entorno GEMINI_API_KEY. Usa el ingreso manual de contingencia."
}
```

## GET /ingresos/{patente}

Consultar el ingreso de hoy de un camion.

Busca el ingreso de hoy en el registro simulado, sin llamar al modelo.

**Parametro de ruta**

| Nombre | Regla | Descripcion |
|--------|-------|-------------|
| `patente` | formato `^(?:[A-Za-z]{4}\d{2}\|[A-Za-z]{2}\d{4})$` | Patente chilena: cuatro letras y dos digitos (BXKL45) o dos letras y cuatro digitos (AB1234). |

**Patentes con ingreso hoy (datos simulados)**

`BXKL45`, `CPRT72`, `DFGH18`, `HJKL93`, `LMNB64`, `RSTV27`. Cualquier otra patente valida da 404.

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 404 | La patente no tiene ingreso hoy. |
| 422 | Entrada invalida. |

**Ejemplos**

#### E-11. Un camion que ingreso hoy

```
curl -s http://127.0.0.1:8000/ingresos/BXKL45
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/ingresos/BXKL45'); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "patente": "BXKL45",
  "guia": "100231",
  "hora_ingreso": "07:40",
  "carga": "fruta fresca",
  "hora_salida": null,
  "en_planta": true,
  "fuente": "ingreso-0007"
}
```

#### E-12. Una patente valida sin ingreso hoy

```
curl -s http://127.0.0.1:8000/ingresos/ZZZZ99
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/ingresos/ZZZZ99'); print(r.status_code, r.json())"
```

Respuesta: estado **404**.

```json
{
  "codigo": "no_encontrado",
  "mensaje": "La patente ZZZZ99 no tiene ingreso registrado hoy."
}
```

#### E-13. Una patente mal formada

```
curl -s http://127.0.0.1:8000/ingresos/1234
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/ingresos/1234'); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "patente",
      "problema": "String should match pattern '^(?:[A-Za-z]{4}\\d{2}|[A-Za-z]{2}\\d{4})$'"
    }
  ]
}
```

## Formato de los errores

Todos los errores tienen la misma forma:

| Campo | Descripcion |
|-------|-------------|
| `codigo` | Codigo estable del error, para que un programa lo compare. |
| `mensaje` | Explicacion legible del error. |
| `campos` | Detalle por campo, si aplica. |
