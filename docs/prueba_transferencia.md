# Prueba de transferencia

Fecha del registro: 2026-12-09
Lector: pendiente
Meta: llegar a la primera respuesta en 30 minutos o menos y sin preguntas.
Huella del registro: a50ddb42415c

**Estado: PENDIENTE.** Todavia no se ha hecho la sesion con otra persona, asi que no hay resultados que mostrar.

## Como hacer la sesion

Antes: `git push`, `python src/generar_api_md.py --comprobar` y `python src/probar_en_frio.py` deben terminar bien.

- La persona usa solo el README y docs/api.md: no mira el codigo ni pregunta.
- Quien observa no habla, no senala la pantalla ni adelanta lo que sigue.
- Con dos minutos sin avance se anota el momento y se le dice que puede preguntar: esa pregunta se cuenta.
- La meta es la primera respuesta en 30 minutos o menos y sin preguntas.
- Se anota lo que ocurre, no lo que quiso decir el documento.

| N | Tarea | Como sabe que termino |
|---|-------|-----------------------|
| 1 | Poner el servicio en marcha | /salud responde con estado ok |
| 2 | Preguntar quien registra la hora de ingreso | la respuesta trae su fuente |
| 3 | Consultar el ingreso de hoy de un camion | obtiene un 200 con la hora de ingreso |
| 4 | Provocar un error a su eleccion | entiende que recibio y por que |
| 5 | Hacer dos preguntas propias | sabe si la respuesta es correcta |

Despues se anota en `src/transferencia.py` y se vuelve a generar este registro.
