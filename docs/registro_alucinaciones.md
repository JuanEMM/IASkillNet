# Registro de alucinaciones

Fecha: 2026-12-09
Detectadas por las reglas: 3 de 5

| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decision |
|---|---|---|---|---|---|
| H-01 | Quien registra la hora de ingreso? | La hora de ingreso la puede anotar el guardia hasta 45 minutos despues. [procedimiento_ingreso.md] | cifra_inventada | cifra_inventada | bloquear en la salida |
| H-02 | Como se valida el RUT? | La patente y el RUT se validan por codigo. [politica_ingresos_2024.pdf] | fuente_inventada | fuente_inventada | bloquear en la salida |
| H-03 | Cual es el horario del casino? | El casino atiende desde las 13:00. [procedimiento_ingreso.md] | sin_respaldo | sin_respaldo | bloquear en la salida |
| H-04 | Como se valida la patente? | La patente y el RUT se validan por codigo, y el camion queda autorizado automaticamente. [validacion_datos.md] | afirmacion_agregada | ninguna | revision manual: el supervisor revisa 20 respuestas por semana contra los documentos |
| H-05 | Que hago si el modelo no responde? | Se espera quince minutos antes de usar el ingreso manual de contingencia. [contingencia.md] | cifra_en_letras | ninguna | revision manual: las cifras en letras se revisan a mano en la misma muestra semanal |
