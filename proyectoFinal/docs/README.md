# Documentación del Portal del trabajador

Aquí está todo lo que acompaña al código: qué se quiso hacer, cómo se probó y qué quedó pendiente. Si vienes a levantar el proyecto, empieza por el [README de la raíz](../README.md).

## Para entender el proyecto

- [Ficha de diseño funcional](ficha_diseno_funcional.md): el problema, los requerimientos, la arquitectura, los criterios de aceptación y los hitos.
- Los diagramas: la [arquitectura](diagrama_arquitectura.png) (contenedores, datos y servicios externos), el [flujo de una consulta](diagrama_flujo_consulta.png) (los nueve pasos y dónde se rechaza) y la [aprobación por una persona](diagrama_aprobacion.png) (la pausa del grafo y la decisión). Cada uno tiene su fuente editable en el `.html` del mismo nombre.
- [Decisiones](decisiones.md): las 10 decisiones, con lo que se descartó y lo que cuestan.
- [Limitaciones](limitaciones.md): las 9 cosas que el portal no hace, con su origen y el riesgo que les corresponde.
- [Video de demostración](../video/portal_trabajador_demo.mp4): un recorrido por las pantallas, con subtítulos, usando el reglamento de ejemplo.

## Para ver cómo se probó

- [Matriz de pruebas](matriz_pruebas.md): 26 escenarios ejecutados y 2 pendientes de Gemini. La primera pasada dio 22 de 26, y después de corregir el código pasan los 26.
- [Matriz de riesgos](matriz_riesgos.md): 14 riesgos, cada uno con su mitigación y su evidencia.
- [Referencia de la API](api.md): 13 ejemplos con respuestas reales.
- [Costo y tiempo de respuesta](costos_y_latencia.md): lo medido en modo simulado. Con Gemini todavía no se ha medido nada.
- [Registro de ejecución](registro_ejecucion.md): qué se ejecutó, qué falló y cómo se arregló.

## Revisiones pendientes

Las tres necesitan a otra persona y todavía no se han hecho. Los documentos son plantillas listas para completar.

- [Revisión del alcance](revision_alcance.md): alguien que no haya escrito la ficha la lee y anota al menos dos hallazgos.
- [Verificación cruzada](verificacion_cruzada.md): alguien levanta el proyecto siguiendo solo el README y marca cada criterio.
- [Prueba de transferencia](prueba_transferencia.md): alguien nuevo usa el proyecto con solo el README, y se anotan sus tropiezos.

## Regenerar la evidencia

La matriz de pruebas, la referencia de la API y la medición de tiempos se generan ejecutando el portal de verdad. Desde `proyectoFinal/`:

```powershell
venv\Scripts\python docs/generar_evidencia.py
```

## Lo que falta

1. Ejecutar el modo real con Gemini y anotar tiempos y tokens (R-12, LIM-05).
2. Que otra persona haga las tres revisiones de arriba.
