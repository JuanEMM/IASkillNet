# Componentes de respaldo

## Inventario de piezas

| Pieza | Estado | Respaldo |
|---|---|---|
| Interfaz y API | real | no necesita |
| Recuperación (índice Chroma con embeddings de Gemini) | real e integrada; no disponible sin clave | ModeloRespaldo (usa el manual en memoria) |
| Modelo de las consultas (Gemini) | real e integrado; no disponible sin clave | ModeloRespaldo |
| Registro de ingresos (src/datos_porteria.py) | simulado a propósito | no necesita |
| Extracción de guías (Gemini) | real; no disponible sin clave | no tiene: responde 503 |

## Respaldos

| Pieza incompleta | Respaldo | Mismo contrato | Cómo se activa | Cómo se ve | Condición de retiro |
|---|---|---|---|---|---|
| Modelo real (Gemini) y su recuperación, cuando falta la clave | ModeloRespaldo en src/servicio/respaldo.py | generar(prompt) devuelve un texto JSON con items; sin contexto, items vacío | PERMITIR_RESPALDO=1 con MODELO vacío o real y sin GEMINI_API_KEY | /salud muestra modelo_activo: respaldo, y cada consulta lo anota en el log | hay una GEMINI_API_KEY válida y las tres pruebas de contrato del modelo real pasan sin omitirse: PERMITIR_RESPALDO vuelve a 0 y el código queda solo para pruebas |

Reglas de este proyecto:

- El respaldo nunca se activa solo: sin PERMITIR_RESPALDO=1 no atiende.
- Con MODELO=real y sin clave ni permiso, `/salud` y las consultas responden 503.
- Con MODELO vacío y sin clave el servicio arranca igual (la búsqueda por patente funciona), `/salud` informa `modelo_activo: ninguno` y las consultas responden 503.
- No cubre una caída ni la falta de cuota de Gemini: eso sigue respondiendo 503.
- Toda ejecución que use el respaldo lo declara en su registro.

Para volver al modo normal, levanta la composición sin las variables:

```
docker compose up -d --wait
```
