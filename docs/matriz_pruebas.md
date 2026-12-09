# Matriz de Pruebas

Fecha: 2026-12-09
Huella de la matriz: a90bfc1ea06b
Escenarios: 6 de 6 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | guia G-01 con RUT y patente correctos | `POST /extracciones {"texto": "Guia de despacho N 100231. ...` | 200; contiene '"dateInput"'; contiene '"valor":"12.345.678-5"'; contiene '"valor":"BXKL45"' | RF-01, RF-02, CA-01, CA-02 | PASA |  |
| MP-02 | invalido | cuerpo sin el campo pregunta | `POST /consultas {}` | 422; contiene '"campo":"pregunta"' | RF-03 | PASA |  |
| MP-03 | borde | guia G-02: RUT bien escrito con digito verificador malo | `POST /extracciones {"texto": "Guia de despacho N 100231. ...` | 200; contiene '"valor":"12.345.678-9","calidad":5,"requiere_confirmacion":true' | RF-02, CA-03 | PASA |  |
| MP-04 | borde | guia de 2001 caracteres, uno sobre el limite | `POST /extracciones {"texto": "aaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422; contiene 'at most 2000 characters' | RF-01 | PASA |  |
| MP-05 | valido | dos temas, en mayusculas y con espacios sobrantes | `POST /consultas {"pregunta": "   COMO SE VALIDA LA PATENT...` | 200; contiene 'se validan por codigo'; contiene 'con su propio reloj'; fuentes ['procedimiento_ingreso.md', 'validacion_datos.md'] | RF-03, RF-04, CA-04 | PASA |  |
| MP-06 | invalido | pregunta hecha solo de espacios | `POST /consultas {"pregunta": "     "}` | 422; contiene 'entrada_invalida' | RF-03 | PASA |  |
