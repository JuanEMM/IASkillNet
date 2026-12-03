# Diagnósticos de integración

Una nota por cada fallo de integración.

## Fallo 1: 500 al consultar un ingreso

Defecto introducido a propósito el 2026-12-03 (Bloque 39), en una copia temporal del proyecto.

- Síntoma: la interfaz y la API responden 500 `error_interno` a "cuando ingreso el camion BXKL45", con `/salud` en ok en ambos servicios.
- Dónde se rompió: `recuperar` entregó `contenido` en lugar de `texto`. La excepción (`KeyError: 'texto'`) saltó un paso después, en `filtrar`.
- Causa: renombre de un campo sin actualizar el contrato.
- Arreglo: `recuperar` vuelve a devolver `texto`; se corrige el componente que se apartó del contrato, no los que lo leen.
- Qué lo evita: `exigir()` en la frontera (`src/servicio/cadena.py`) y `src/tests/parciales/test_contratos.py`.

Qué dijo cada nivel:

| Nivel | Comando | Qué mostró |
|---|---|---|
| Servicios | `curl localhost:8080/salud` y `curl localhost:8000/salud` | ambos ok: no es arranque ni red |
| Interfaz y API | la misma pregunta por los puertos 8080 y 8000 | 500 en los dos: el fallo está en la API |
| Registro | `docker compose logs --no-log-prefix api` | `KeyError: 'texto'` en `filtrar` |
| Paso a paso | `python src/diagnostico.py` | `recuperar` ok con claves `contenido` y `fuente`; `FALLA filtrar` |
| Pruebas parciales | `python -m pytest src/tests/parciales -q` | 6 fallan: 2 de `test_recuperar.py` y 4 de `test_cadena.py` |

Con la guardia activa y el mismo defecto, el registro de la API lo dice en una línea:

```
"tipo": "ContratoIncumplido", "detalle": "recuperar no cumple su contrato: 0.texto: Field required; 0.contenido: Extra inputs are not permitted; ..."
```
