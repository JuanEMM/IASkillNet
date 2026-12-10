# Prueba de transferencia

Fecha del registro: 2026-12-10
Lector: SIMULADO: subagente de IA sin el contexto del proyecto (no es una persona)
Meta: llegar a la primera respuesta en 30 minutos o menos y sin preguntas.
Huella del registro: 4e1460bf4f9c

**SIMULACION.** La hizo un subagente de IA, no una persona. La sesion con un companero sigue pendiente.

- Cada pasada la hizo un subagente de IA nuevo, con la instruccion de leer solo README.md y docs/api.md y sin usar Docker. Es una instruccion, no un bloqueo.
- No fue del todo a ciegas: al arrancar, el entorno le adjunto el estado de git, titulos de commits y notas de memoria del repositorio. Declaro no haberlos usado.
- Los minutos son de un modelo ejecutando comandos, no de una persona leyendo.
- La causa de T-07 la cambio quien observa: el subagente propuso expectativa, pero docs/api.md decia algo que no se cumple en modo simulado.
- En la pasada 2 el entorno le adjunto el titulo del commit que menciona la primera pasada, y abrio fuera de su carpeta la salida de sus propios comandos.
- La pasada 3 tuvo las mismas instrucciones que la 2. El entorno tambien le adjunto contexto del repositorio y abrio fuera de su carpeta la salida de sus propios comandos.
- La pasada 3 leyo el README y la referencia ya corregidos. No ejecuto el git clone porque ya tenia la copia.
- Los minutos de la pasada 3 incluyen unos 99 segundos de instalacion sin la cache de pip, que ese subagente redirigio.
- Los arreglos de la pasada 3 no los ha probado ningun lector nuevo.

## Pasadas

| Pasada | Minutos | Preguntas al autor | Resultado |
|--------|---------|--------------------|-----------|
| 1 | 1.5 | 1 | no cumple |
| 2 | 1.6 | 2 | no cumple |
| 3 | 2.5 | 0 | cumple |

## Observaciones

| ID | Pasada | Momento | Que paso | Causa | Arreglo | Estado |
|----|--------|---------|----------|-------|---------|--------|
| T-01 | 1 | leer los requisitos | Docker figuraba como requisito y Python como opcional: dudo si se podia usar sin Docker. | documentacion | Requisitos separados: con Docker y sin Docker. | resuelta |
| T-02 | 1 | configurar .env | El README decia escribir la linea MODELO=simulado, pero la plantilla ya trae MODELO= y hubo que adivinar si editarla o agregar otra. | documentacion | El README dice que linea cambiar. | resuelta |
| T-03 | 1 | comprobar que funciona | Sin Docker solo servia el paso de /salud. Y el paso 4 prometia configuracion_incompleta sin clave, aunque con MODELO=simulado sale items vacio (lo vio al leer). | documentacion | Comprobacion separada con y sin Docker, y corregido lo que se obtiene en cada modo. | resuelta |
| T-04 | 1 | consultar el ingreso | docs/api.md muestra null y true, y su comando de PowerShell imprime None y True. | documentacion | La referencia explica la diferencia. | resuelta |
| T-05 | 1 | provocar un error | Una patente con guiones dio 422 con una expresion regular en ingles; solo se entiende leyendo docs/api.md. | producto | Se declara como limitacion. | declarada |
| T-06 | 1 | hacer preguntas | Pregunto que hacer si un camion llega sin guia de despacho y recibio items vacio. No sabia que temas cubren los procedimientos. | documentacion | La referencia dice los tres temas que cubre el modo simulado. | resuelta |
| T-07 | 1 | hacer preguntas | Pregunto si CPRT72 seguia en planta y recibio items vacio, aunque /ingresos/CPRT72 dice en_planta true. docs/api.md decia que /consultas busca en los registros de ingreso. | documentacion | La referencia dice que en modo simulado no busca en los ingresos (LIM-02). | resuelta |
| T-08 | 2 | comprobar /salud | Sin Docker el README decia que debe responder /salud, pero no daba el comando. | documentacion | El README trae el comando. | resuelta |
| T-09 | 2 | provocar un error | El 422 de la patente BXKL-45 es una expresion regular en ingles; sola no se entiende. | producto | Ya declarada como limitacion. | declarada |
| T-10 | 2 | hacer preguntas | Pregunto si un camion sin guia puede entrar y recibio items vacio, sin saber si existe un procedimiento para ese caso. | expectativa | La referencia explica que significa una respuesta vacia. | resuelta |
| T-11 | 2 | hacer preguntas | Pregunto que hacer si la patente no coincide con la guia y recibio como respuesta, con fuente y calidad 5, algo que no contesta. | producto | Ya declarada como limitacion. | declarada |
| T-12 | 2 | leer una respuesta | Ningun documento decia que mide calidad en una consulta; el 5 de T-11 le confundio. | documentacion | La referencia explica calidad, tambien en modo simulado. | resuelta |
| T-13 | 2 | clonar el repositorio | El README pedia Git para clonar y no daba la direccion ni el comando. | documentacion | El README trae el comando de clonado. | resuelta |
| T-14 | 3 | hacer preguntas | Pregunto como registrar un camion con el sistema caido y recibio items vacio; con las palabras de la referencia (si la API no responde) si responde. | producto | Se amplia LIM-01 y la referencia deja de decir que ningun documento la responde. | declarada |
| T-15 | 3 | hacer preguntas | Dudo si el vacio ante un camion sin guia era correcto o una falta. | expectativa | Sin cambio: la referencia ya dice que temas cubre el modo simulado. | resuelta |
| T-16 | 3 | leer una respuesta | No pudo contrastar las respuestas: ni el README ni docs/api.md decian donde estan los textos que se citan como fuente. | documentacion | La referencia explica que la fuente es una etiqueta y no un archivo. | resuelta |

## Como hacer la sesion con una persona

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
