# Documentación del Portal del trabajador

| Documento | Qué contiene | Estado |
|---|---|---|
| [Ficha de diseño funcional](ficha_diseno_funcional.md) | Problema, requerimientos, arquitectura, criterios e hitos | Completa |
| [Diagrama de arquitectura](diagrama_arquitectura.png) | Contenedores, datos y servicios externos | Completo |
| [Flujo de una consulta](diagrama_flujo_consulta.png) | Los nueve pasos y sus salidas de rechazo | Completo |
| [Aprobación por una persona](diagrama_aprobacion.png) | La pausa del grafo y la decisión | Completo |
| [Matriz de pruebas](matriz_pruebas.md) | 26 escenarios ejecutados y 2 pendientes de Gemini | 26 pasan; la primera pasada dio 22 |
| [Matriz de riesgos](matriz_riesgos.md) | 14 riesgos con mitigación y evidencia | Completa |
| [Decisiones](decisiones.md) | 10 decisiones, con alternativas descartadas y costo | Completo |
| [Limitaciones](limitaciones.md) | 9 limitaciones, con origen, riesgo y qué se decidió | Completo |
| [Referencia de la API](api.md) | 13 ejemplos con respuestas reales | Completa |
| [Costo y tiempo de respuesta](costos_y_latencia.md) | Medición en modo simulado | Falta Gemini |
| [Registro de ejecución](registro_ejecucion.md) | Qué se ejecutó y qué dio | Completo |
| [Video de demostración](../video/portal_trabajador_demo.mp4) | Recorrido por las pantallas, con subtítulos, usando el reglamento de ejemplo | Completo |
| [Revisión del alcance](revision_alcance.md) | Revisión de la ficha: 6 hallazgos, todos aceptados | Hecha por un agente de IA |
| [Verificación cruzada](verificacion_cruzada.md) | Alguien sigue solo el README: 6 criterios, todos PASAN, y 6 hallazgos | Hecha por un agente de IA |
| [Prueba de transferencia](prueba_transferencia.md) | Alguien nuevo usa el proyecto con solo el README | Hecha por un agente de IA |

Los diagramas tienen su fuente editable en los `.html` del mismo nombre. La matriz de pruebas,
la referencia de la API y la medición se regeneran con, desde `proyectoFinal/`:

```powershell
venv\Scripts\python docs/generar_evidencia.py
```

## Lo que falta para cerrar

1. Ejecutar el modo real con Gemini y anotar tiempos y tokens (R-12, LIM-05).
2. Las tres revisiones las hicieron agentes de IA, no personas. Si hace falta una revisión humana, las plantillas se pueden repetir con otra persona.
