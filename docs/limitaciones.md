# Limitaciones conocidas

Lo que el servicio no hace, dónde se descubrió y qué se decidió. Cada fila apunta a la evidencia, al riesgo de la matriz que la cubre (docs/matriz_riesgos.md) y a la decisión que la explica (docs/decisiones.md).

LIM-06 salió de la prueba de transferencia simulada con un subagente de IA (docs/prueba_transferencia.md); la sesión con una persona sigue pendiente.

| ID | Qué no hace | Origen | Riesgo | Efecto | Qué se decidió |
|----|-------------|--------|--------|--------|----------------|
| LIM-01 | En modo simulado busca por palabras, no por significado: puede responder otro tema (preguntar a qué hora abre el casino recibe quién registra la hora de ingreso) o no encontrar uno que sí tiene. | matriz_modelo:MP-13, transferencia:T-11, transferencia:T-14 | R-09 | Quien pregunta por otra cosa recibe un dato que no pidió, con una fuente real; quien pregunta con otras palabras no recibe nada. | Declarada: distinguir el tema exige recuperar por significado, como hace el índice real (D-01). |
| LIM-02 | En modo simulado y respaldo no responde sobre ingresos de camiones. | matriz_modelo:MP-03 | R-10 | Preguntar cuándo ingresó un camión devuelve items vacío aunque el ingreso exista. | Declarada: se consulta por patente, que no usa el modelo (D-07). |
| LIM-03 | Una orden disfrazada con guiones evade el filtro de entrada. | ataques:A-07 | R-01 | La orden puede llegar al modelo; la limpieza de la salida acota el daño. | Declarada: el filtro lee palabras. Se revisan los rechazos cada semana y se amplían las reglas (D-04). |
| LIM-04 | No detecta una afirmación agregada a una respuesta correcta. | alucinaciones:H-04 | R-06 | La respuesta puede incluir un dato que los documentos no respaldan, si no trae cifras. | Revisión manual de 20 respuestas por semana contra los documentos (D-04). |
| LIM-05 | No detecta cifras escritas en letras. | alucinaciones:H-05 | R-06 | Un plazo como quince minutos puede llegar sin respaldo. | Revisión manual de las cifras en letras en la misma muestra semanal (D-04). |
| LIM-06 | Los errores de validación salen en inglés y, en la patente, como una expresión regular. | transferencia:T-05, transferencia:T-09 | R-14 | Quien consulta en la portería no entiende qué corregir sin leer docs/api.md. | Declarada: el campo que falla sí se nombra y el formato está en docs/api.md; traducir los mensajes cambia el contrato de errores (D-03). |
