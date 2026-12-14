# Referencia de la API

Generada el 2026-12-14 por `docs/generar_evidencia.py` a partir de respuestas reales en modo simulado. La versión interactiva está en `http://127.0.0.1:8000/docs`.

Los cuerpos van en JSON. Los errores tienen siempre `codigo`, `mensaje` y, si aplica, `campos`: 422 `entrada_invalida`, 404 `no_encontrado`, 409 `conflicto`, 503 `configuracion_incompleta` o `modelo_no_disponible`, 500 `error_interno`. No hay autenticación.

## Estado

`GET /salud`

Responde **200**:

```json
{
  "estado": "ok",
  "entorno": "desarrollo",
  "modelo": "sin clave",
  "modelo_activo": "simulado"
}
```

## Secciones cargadas

`GET /secciones`

Responde **200**:

```json
[
  {
    "id": "reglamento",
    "nombre": "Reglamento interno",
    "articulos": 10,
    "ficticio": true
  },
  {
    "id": "beneficios",
    "nombre": "Beneficios",
    "articulos": 9,
    "ficticio": true
  },
  {
    "id": "bonos",
    "nombre": "Bonos",
    "articulos": 9,
    "ficticio": true
  }
]
```

## Texto de un artículo

`GET /documentos/reg-5`

Responde **200**:

```json
{
  "id": "reg-5",
  "seccion": "reglamento",
  "capitulo": "Capítulo I · Ingreso y jornada",
  "referencia": "Artículo 5",
  "titulo": "Feriado anual",
  "texto": "Con más de un año de servicio, el trabajador tiene derecho a 15 días hábiles de vacaciones pagadas. El sábado se conside…",
  "ficticio": true
}
```

## Preguntar

`POST /consultas`

Envía:

```json
{"pregunta": "cuanto es el bono de asistencia", "seccion": "bonos"}
```

Responde **200**:

```json
{
  "trace_id": "trace-6f917013",
  "items": [
    {
      "atributo": "extracto",
      "valor": "El bono de asistencia es de $40.000 al mes. Se paga si en el mes no hay inasistencias injustificadas y hay como máximo 2 atrasos.",
      "calidad": 3,
      "fuente": "bon-1"
    }
  ],
  "fuentes": [
    "bon-1"
  ]
}
```

## Preguntar algo que no está

`POST /consultas`

Envía:

```json
{"pregunta": "quien gano el mundial"}
```

Responde **200**:

```json
{
  "trace_id": "trace-e8ade98d",
  "items": [],
  "fuentes": [],
  "mensaje": "No encontré eso en los documentos. Prueba preguntarlo con otras palabras o consulta a tu jefatura o a Recursos Humanos."
}
```

## Entrada inválida

`POST /consultas`

Envía:

```json
{"pregunta": "x"}
```

Responde **422**:

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La petición no cumple el formato esperado.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "es muy corto"
    }
  ]
}
```

## Proponer una pregunta

`POST /induccion/preguntas`

Envía:

```json
{"seccion": "beneficios"}
```

Responde **201**:

```json
{
  "id": "preg-03c160ee",
  "seccion": "beneficios",
  "articulo_id": "ben-2",
  "estado": "pendiente",
  "origen": "simulado",
  "pregunta": "Según el seguro dental (Seguro dental), ¿cuál de estas afirmaciones corresponde?",
  "opciones": [
    "El trabajador tiene 1 día de permiso pagado al año para cambiarse de casa.",
    "Los trabajadores tienen un 30% de descuento en el gimnasio en convenio, presentando su credencial.",
    "El seguro dental reembolsa el 50% de las atenciones dentales, con un tope de 10 UF al año."
  ],
  "correcta": 2,
  "explicacion": "El seguro dental reembolsa el 50% de las atenciones dentales, con un tope de 10 UF al año."
}
```

## Preguntas por aprobar

`GET /induccion/pendientes`

Responde **200** (se muestra solo el primer elemento):

```json
[
  {
    "id": "preg-e5472d28",
    "seccion": "reglamento",
    "articulo_id": "reg-5",
    "estado": "pendiente",
    "origen": "simulado",
    "pregunta": "Según el artículo 5 (Feriado anual), ¿cuál de estas afirmaciones corresponde?",
    "opciones": [
      "La empresa los entrega sin costo y deben reponerse cuando estén dañados.",
      "Con más de un año de servicio, el trabajador tiene derecho a 15 días hábiles de vacaciones pagadas.",
      "Para ingresar, el trabajador debe presentar su cédula de identidad, los certificados de previsión y salud, y los exámenes preocupacionales."
    ],
    "correcta": 1,
    "explicacion": "Con más de un año de servicio, el trabajador tiene derecho a 15 días hábiles de vacaciones pagadas."
  }
]
```

## Aprobar o rechazar

`POST /induccion/preguntas/preg-e5472d28/decision`

Envía:

```json
{"aprobar": false}
```

Responde **200**:

```json
{
  "id": "preg-e5472d28",
  "seccion": "reglamento",
  "articulo_id": "reg-5",
  "estado": "descartada",
  "origen": "simulado",
  "pregunta": "Según el artículo 5 (Feriado anual), ¿cuál de estas afirmaciones corresponde?",
  "opciones": [
    "La empresa los entrega sin costo y deben reponerse cuando estén dañados.",
    "Con más de un año de servicio, el trabajador tiene derecho a 15 días hábiles de vacaciones pagadas.",
    "Para ingresar, el trabajador debe presentar su cédula de identidad, los certificados de previsión y salud, y los exámenes preocupacionales."
  ],
  "correcta": 1,
  "explicacion": "Con más de un año de servicio, el trabajador tiene derecho a 15 días hábiles de vacaciones pagadas."
}
```

## Preguntas para practicar

`GET /induccion/practica?seccion=bonos`

Responde **200** (se muestra solo el primer elemento):

```json
[
  {
    "id": "bon-p1",
    "seccion": "bonos",
    "pregunta": "Este mes llegaste atrasado dos veces y no faltaste. ¿Recibes el bono de asistencia?",
    "opciones": [
      "Sí, se permiten hasta 2 atrasos",
      "No, un solo atraso lo hace perder",
      "Solo la mitad"
    ]
  }
]
```

## Responder

`POST /induccion/respuestas`

Envía:

```json
{"pregunta_id": "bon-p1", "opcion": 0}
```

Responde **200**:

```json
{
  "acierto": true,
  "correcta": 0,
  "explicacion": "El bono se paga si no hay inasistencias injustificadas y hay como máximo 2 atrasos.",
  "fuente": "bon-1"
}
```

## Resultados

`GET /induccion/resumen`

Responde **200**:

```json
{
  "secciones": [
    {
      "seccion": "reglamento",
      "respuestas": 0,
      "aciertos": 0
    },
    {
      "seccion": "beneficios",
      "respuestas": 0,
      "aciertos": 0
    },
    {
      "seccion": "bonos",
      "respuestas": 3,
      "aciertos": 2
    }
  ],
  "mas_falladas": [
    {
      "pregunta": "Este mes llegaste atrasado dos veces y no faltaste. ¿Recibes el bono de asistencia?",
      "fuente": "bon-1",
      "respuestas": 3,
      "fallos": 1
    }
  ]
}
```

## Eventos de la consola

`GET /trazas?desde=0`

Responde **200**:

```json
{
  "ultimo": 138,
  "eventos": [
    {
      "n": 1,
      "hora": "14:35:15",
      "trace_id": "trace-d044635a",
      "paso": "pregunta_recibida",
      "detalle": {
        "caracteres": 32,
        "seccion": "todas"
      },
      "texto": "cuantos dias de vacaciones tengo"
    },
    {
      "n": 2,
      "hora": "14:35:15",
      "trace_id": "trace-d044635a",
      "paso": "filtro_de_seguridad",
      "detalle": {
        "resultado": "pasa"
      }
    }
  ]
}
```
