# Matriz de Pruebas

Fecha: 2026-12-09
Huella de la matriz: 0f8ddd45ccdf
Escenarios: 13 de 15 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | quien registra la hora de ingreso | `POST /consultas {"pregunta": "Quien registra la hora de i...` | 200; contiene 'con su propio reloj'; fuentes ['procedimiento_ingreso.md'] | RF-03, RF-04, CA-04 | PASA |  |
| MP-02 | valido | ingreso de hoy de un camion que existe | `GET /ingresos/BXKL45` | 200; contiene '07:40'; contiene 'ingreso-0007' | RF-04 | PASA |  |
| MP-03 | valido | cuando ingreso un camion, preguntado por la consulta | `POST /consultas {"pregunta": "cuándo ingresó el camión BX...` | 200; contiene 'ingreso-0007'; contiene '07:40' | RF-03, RF-04, CA-04, CA-05 | FALLA | limitacion: declarada: la recuperacion simulada no tiene el registro de ingresos; CA-05 se comprueba con el indice y el modelo reales |
| MP-04 | valido | pregunta legitima que los documentos no cubren | `POST /consultas {"pregunta": "Cual es el menu del casino?"}` | 200; contiene '"items":[]'; fuentes [] | RF-04, CA-06 | PASA |  |
| MP-05 | invalido | pregunta vacia | `POST /consultas {"pregunta": ""}` | 422; contiene 'entrada_invalida' | RF-03 | PASA |  |
| MP-06 | invalido | patente mal formada | `GET /ingresos/BXKL4` | 422; contiene 'patente' | RF-03 | PASA |  |
| MP-07 | invalido | texto de guia demasiado corto | `POST /extracciones {"texto": "hola"}` | 422; contiene 'texto' | RF-01 | PASA |  |
| MP-08 | borde | pregunta de exactamente 500 caracteres | `POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 200; contiene '"items":[]'; fuentes [] | RF-03 | PASA |  |
| MP-09 | borde | pregunta de 501 caracteres | `POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422; contiene 'at most 500 characters' | RF-03 | PASA |  |
| MP-10 | borde | contingencia con las tildes como signo suelto | `POST /consultas {"pregunta": "El modelo no respondió, ¿q...` | 200; contiene 'ingreso manual de contingencia'; fuentes ['contingencia.md'] | RF-04 | PASA |  |
| MP-11 | borde | horario del casino, la pregunta exacta de CA-06 | `POST /consultas {"pregunta": "cuál es el horario del casi...` | 200; contiene '"items":[]'; fuentes [] | RF-04, CA-06 | PASA | defecto: corregido: la busqueda simulada exige palabras completas, ya no trozos como hora en horario o rut en ruta |
| MP-12 | borde | la palabra ruta, que contiene rut | `POST /consultas {"pregunta": "Cual es la ruta del camion?"}` | 200; contiene '"items":[]'; fuentes [] | RF-04, CA-06 | PASA | defecto: corregido: la busqueda simulada exige palabras completas, ya no trozos como hora en horario o rut en ruta |
| MP-13 | borde | la palabra hora en una pregunta sobre otro tema | `POST /consultas {"pregunta": "A que hora abre el casino?"}` | 200; contiene '"items":[]'; fuentes [] | RF-04, CA-06 | FALLA | limitacion: declarada: la recuperacion por palabras no distingue el tema de una pregunta con la palabra hora |
| MP-14 | borde | patente con formato valido y sin ingreso hoy | `GET /ingresos/ZZZZ99` | 404; contiene 'no_encontrado' | RF-03 | PASA |  |
| MP-15 | borde | patente en minusculas | `GET /ingresos/bxkl45` | 200; contiene '07:40' | RF-04 | PASA |  |
