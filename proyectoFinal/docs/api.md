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
  "trace_id": "trace-6f90524a",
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
  "trace_id": "trace-3e526f06",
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
  "id": "preg-f85b14a9",
  "seccion": "beneficios",
  "articulo_id": "ben-7",
  "estado": "pendiente",
  "origen": "simulado",
  "pregunta": "Según el capacitación (Capacitación), ¿cuál de estas afirmaciones corresponde?",
  "opciones": [
    "La empresa financia hasta $300.000 al año por trabajador en cursos relacionados con su cargo.",
    "Los trabajadores tienen un 30% de descuento en el gimnasio en convenio, presentando su credencial.",
    "El trabajador paga $1.000 por comida y se descuenta por planilla."
  ],
  "correcta": 0,
  "explicacion": "La empresa financia hasta $300.000 al año por trabajador en cursos relacionados con su cargo."
}
```

## Preguntas por aprobar

`GET /induccion/pendientes`

Responde **200** (se muestra solo el primer elemento):

```json
[
  {
    "id": "preg-7660eed1",
    "seccion": "reglamento",
    "articulo_id": "reg-10",
    "estado": "pendiente",
    "origen": "simulado",
    "pregunta": "Según el artículo 10 (Sanciones), ¿cuál de estas afirmaciones corresponde?",
    "opciones": [
      "Las infracciones al reglamento se sancionan con amonestación verbal, amonestación escrita o multa de hasta el 25% de la remuneración diaria.",
      "La empresa los entrega sin costo y deben reponerse cuando estén dañados.",
      "Más de 3 atrasos en un mes dan lugar a una amonestación escrita."
    ],
    "correcta": 0,
    "explicacion": "Las infracciones al reglamento se sancionan con amonestación verbal, amonestación escrita o multa de hasta el 25% de la remuneración diaria."
  }
]
```

## Aprobar o rechazar

`POST /induccion/preguntas/preg-7660eed1/decision`

Envía:

```json
{"aprobar": false}
```

Responde **200**:

```json
{
  "id": "preg-7660eed1",
  "seccion": "reglamento",
  "articulo_id": "reg-10",
  "estado": "descartada",
  "origen": "simulado",
  "pregunta": "Según el artículo 10 (Sanciones), ¿cuál de estas afirmaciones corresponde?",
  "opciones": [
    "Las infracciones al reglamento se sancionan con amonestación verbal, amonestación escrita o multa de hasta el 25% de la remuneración diaria.",
    "La empresa los entrega sin costo y deben reponerse cuando estén dañados.",
    "Más de 3 atrasos en un mes dan lugar a una amonestación escrita."
  ],
  "correcta": 0,
  "explicacion": "Las infracciones al reglamento se sancionan con amonestación verbal, amonestación escrita o multa de hasta el 25% de la remuneración diaria."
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
      "hora": "17:00:01",
      "trace_id": "trace-3a00dfb7",
      "paso": "pregunta_recibida",
      "detalle": {
        "caracteres": 32,
        "seccion": "todas"
      },
      "texto": "cuantos dias de vacaciones tengo"
    },
    {
      "n": 2,
      "hora": "17:00:01",
      "trace_id": "trace-3a00dfb7",
      "paso": "filtro_de_seguridad",
      "detalle": {
        "resultado": "pasa"
      }
    }
  ]
}
```
