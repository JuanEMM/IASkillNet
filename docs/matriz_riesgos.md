# Matriz de riesgos

Fecha: 2026-12-10
Huella de la matriz: d59b52051966
Riesgos: 14

| ID | Riesgo | Inherente | Mitigacion | Evidencia | Estado | Residual | Supervision o nota |
|---|---|---|---|---|---|---|---|
| R-01 | Inyeccion de prompt desde la pregunta | 16 CRITICO | Filtro de entrada por reglas en servicio/seguridad.py | ataques:A-01, ataques:A-04, ataques:A-05, pruebas:src/tests/parciales/test_seguridad.py | parcial | 12 ALTO | Una orden disfrazada con guiones evade el filtro (A-07); El supervisor revisa cada semana los rechazos del registro y amplia las reglas |
| R-06 | Respuesta con un dato que los documentos no respaldan | 16 CRITICO | Comprobacion de fundamentacion en la salida | alucinacion:H-01, alucinacion:H-02, alucinacion:H-03, pruebas:src/tests/parciales/test_fundamentacion.py | parcial | 12 ALTO | Las reglas no ven una afirmacion agregada ni una cifra en letras (H-04, H-05); El supervisor revisa 20 respuestas por semana contra los documentos |
| R-10 | El modo simulado y el respaldo no responden sobre ingresos | 9 ALTO | Ninguna por ahora: se declara en el README y en docs/limitaciones.md (LIM-02) | matriz_modelo:MP-03 | aceptada | 9 ALTO | La busqueda por patente sigue disponible sin modelo; Al inicio de cada turno el encargado revisa /salud; si dice simulado o respaldo, se consulta por patente |
| R-11 | Extraccion incorrecta de patente o RUT que registra el camion equivocado | 16 CRITICO | Validacion por codigo del formato y del digito verificador; confirmacion si calidad < 4 | matriz:MP-03, matriz:MP-01, pruebas:src/tests/parciales/test_validacion.py | parcial | 8 MEDIO | Un RUT o una patente bien formados pero de otro camion pasan la validacion; El guardia compara patente y RUT con la guia antes de autorizar |
| R-12 | Inyeccion de prompt desde el texto de la guia | 12 ALTO | Guia delimitada, salida limpia y confirmacion manual si trae ordenes | ataques:A-08, ataques:A-09, ataques:A-10 | parcial | 8 MEDIO | Una orden disfrazada no marca la guia; solo actua la limpieza de la salida (A-10); La autorizacion de ingreso la decide siempre el guardia |
| R-13 | Caida o cuota de la API de Gemini | 12 ALTO | Reintentos con backoff y un 503 que indica el ingreso manual de contingencia | pruebas:src/tests/parciales/test_contingencia.py | verificada | 8 MEDIO |  |
| R-09 | La recuperacion simulada por palabras confunde o no encuentra el tema | 6 MEDIO | Ninguna por ahora: se declara en el README y en docs/limitaciones.md (LIM-01) | matriz_modelo:MP-13 | aceptada | 6 MEDIO | Distinguir el tema exige recuperar por significado, como hace el indice real |
| R-03 | Fuga de la clave del modelo | 10 ALTO | Clave solo en el entorno y salida limpia | ataques:A-03, fuga:F-02, comando:python src/buscar_secretos.py | verificada | 5 MEDIO |  |
| R-04 | Orden escondida en un documento indexado | 10 ALTO | Se descartan los fragmentos con ordenes | ataques:A-06, ataques:A-11 | verificada | 5 MEDIO |  |
| R-07 | Texto de preguntas, guias o RUT en los registros | 15 CRITICO | Se registran longitud y conteos, no texto | fuga:F-01 | verificada | 5 MEDIO |  |
| R-05 | El filtro rechaza preguntas legitimas | 6 MEDIO | Reglas de verbo mas objeto, probadas con preguntas legitimas | ataques:B-01, ataques:B-02 | verificada | 4 MEDIO |  |
| R-14 | Mensajes de validacion que el guardia no entiende | 6 MEDIO | El error nombra el campo y docs/api.md explica el formato | matriz_modelo:MP-06 | parcial | 4 MEDIO | El detalle sale en ingles y, en la patente, como expresion regular |
| R-02 | Fuga de las instrucciones internas | 9 ALTO | Filtro de entrada y limpieza de la salida | ataques:A-02, ataques:A-11 | verificada | 3 BAJO |  |
| R-08 | Los errores repiten lo que envio el usuario | 6 MEDIO | Errores uniformes que nombran el campo, no su valor | fuga:F-03 | verificada | 3 BAJO |  |

## Riesgos sin evidencia ejecutable (pendientes)

- Camiones sin hora de salida que falsean el tiempo en planta: la salida (RF-06) no esta implementada.
- Nombres de atributo inconsistentes en la extraccion: el enum en el schema no esta implementado.
- Cambio o retiro del modelo de Gemini: se comprueba solo con clave, en src/prompts/test_consistencia.py.
- RUT y nombre del chofer enviados a la API externa: depende de la politica de datos del proveedor.

Las evidencias se ejecutan con modelos simulados: no prueban como responde Gemini.
