# Decisiones de arquitectura

Cada decisión dice qué se decidió, por qué, qué se descartó y qué cuesta. El README las resume; aquí está el detalle. Los identificadores no se reutilizan: si una decisión cambia, se marca como reemplazada y se crea otra.

## D-01 Índice real para las consultas y modo simulado por palabras

- **Estado:** vigente
- **Contexto:** El guardia pregunta con sus propias palabras, y las pruebas deben dar el mismo
  resultado sin red, clave ni cuota.
- **Decisión:** El modo real recupera del índice Chroma de indice_gate2/ y responde con Gemini.
  Con MODELO=simulado se recupera de un manual en memoria, por palabras completas.
- **Alternativas descartadas:** Solo el modo real: ninguna prueba correría sin clave. Solo
  palabras clave: no entiende una pregunta dicha de otra forma.
- **Costo:** Dos caminos de recuperación que mantener. El simulado no distingue el tema ni
  responde sobre ingresos de camiones: LIM-01 y LIM-02.

## D-02 Sin clave el servicio arranca, y el modelo real exigido falla a la vista

- **Estado:** vigente
- **Contexto:** La portería necesita buscar patentes aunque no haya modelo, y un servicio que
  contesta con otro modelo sin avisar induce a error.
- **Decisión:** MODELO vacío usa el real y arranca sin clave: las consultas responden 503.
  Con MODELO=real y sin clave, /salud responde 503. El respaldo solo actúa con
  PERMITIR_RESPALDO=1 y /salud dice que está atendiendo.
- **Alternativas descartadas:** No arrancar sin clave: se pierde la búsqueda por patente.
  Pasar al modo simulado en silencio: entrega respuestas que nadie pidió.
- **Costo:** /salud puede decir ok con modelo_activo ninguno, y hay que leer los dos campos.
  Una caída o falta de cuota de Gemini no activa el respaldo.

## D-03 Un contrato en cada borde y errores uniformes

- **Estado:** vigente
- **Contexto:** La entrada no es de fiar y los pasos de la cadena deben fallar de forma que se
  pueda diagnosticar.
- **Decisión:** pydantic valida la pregunta, la guía y la patente; la cadena valida lo que pasa
  entre componentes; todos los errores tienen codigo, mensaje y campos, sin repetir lo que
  envió quien consulta.
- **Alternativas descartadas:** Validar solo en la ruta: un componente defectuoso pasaría datos
  malos al siguiente. Mensajes libres: cada ruta fallaría distinto.
- **Costo:** Más código en cada paso, y mensajes de pydantic en inglés, como en el ejemplo E-05
  de docs/api.md: LIM-06.

## D-04 Defensa en capas, no solo un prompt

- **Estado:** vigente
- **Contexto:** Un filtro único se evade y una instrucción en el prompt no obliga al modelo.
- **Decisión:** Un filtro revisa la pregunta, otro los fragmentos recuperados y otro la salida;
  además se descarta la respuesta que los documentos no respaldan. Los registros guardan
  longitudes y conteos, nunca textos.
- **Alternativas descartadas:** Solo instrucciones en el prompt: el modelo puede ignorarlas.
  Solo un filtro de entrada: una orden escondida en un documento lo atraviesa.
- **Costo:** Las reglas leen palabras y no ven una orden disfrazada ni una afirmación sutil:
  LIM-03, LIM-04 y LIM-05, con revisión manual semanal.

## D-05 Dos contenedores: API e interfaz

- **Estado:** vigente
- **Contexto:** La interfaz es una página de prueba y no debe poder tocar el modelo ni la clave.
- **Decisión:** api e interfaz son dos servicios de compose.yaml. La interfaz solo llama a la
  API por la red interna.
- **Alternativas descartadas:** Una sola imagen: la interfaz heredaría el acceso a la clave.
  Una página estática servida por la API: no ejercita la red entre servicios.
- **Costo:** Dos imágenes que mantener y un arranque que espera a que la API esté sana.

## D-06 La documentación de la API se genera y se comprueba

- **Estado:** vigente
- **Contexto:** Un documento escrito a mano se desactualiza sin que nadie lo note.
- **Decisión:** docs/api.md se genera ejecutando ejemplos contra el servicio, y
  python src/generar_api_md.py --comprobar avisa si está viejo.
- **Alternativas descartadas:** Escribirlo a mano. Usar solo /docs de FastAPI: no muestra los
  casos, los errores ni los datos de ejemplo.
- **Costo:** Cada operación nueva exige un ejemplo, lo que el contrato no declara se escribe en
  el generador, y los ejemplos de extracción usan un doble en lugar de Gemini.

## D-07 El ingreso por patente se busca sin modelo

- **Estado:** vigente
- **Contexto:** En la barrera se necesita un dato exacto, también cuando Gemini no responde.
- **Decisión:** GET /ingresos/{patente} lee el registro directamente y devuelve su fuente.
- **Alternativas descartadas:** Preguntarlo al flujo de consultas: más lento, gasta cuota y el
  modelo puede equivocarse en un dato que ya está en el registro.
- **Costo:** Solo mira los ingresos de hoy de un registro simulado y exige la patente exacta.

## D-08 La patente y el RUT se validan por código y el guardia confirma

- **Estado:** vigente
- **Contexto:** Una patente o un RUT mal extraídos registran el camión equivocado.
- **Decisión:** Se comprueban el formato de la patente y el dígito verificador del RUT. Lo que
  no pasa, o tiene calidad menor a 4, trae requiere_confirmacion en true.
- **Alternativas descartadas:** Confiar en el modelo. Rechazar la guía completa: el camión ya
  está en la puerta.
- **Costo:** Un dato bien formado pero de otro camión pasa la validación (riesgo R-11).

## D-09 Gemini como modelo del servicio

- **Estado:** vigente
- **Contexto:** Había que elegir un proveedor para extraer guías y responder consultas.
- **Decisión:** Se usa gemini-3.5-flash-lite. La comparación está en docs/decision-arquitectura.md.
- **Alternativas descartadas:** OpenRouter con Grok 4.7: más lento y más caro en las pruebas.
  Gemini 3.8: presentó problemas al probarlo.
- **Costo:** Las respuestas fueron más genéricas que las de la alternativa, y el servicio
  depende de la disponibilidad y la cuota de un solo proveedor (riesgo R-13).
