# Plan de pruebas parciales

Una fila por cada pieza con lógica propia. Ninguna prueba usa red, clave ni Docker. La columna "Detectado" refleja lo que mostró `src/verificar_defectos.py` el 2026-12-03.

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| recuperar | pregunta (texto) y buscador | lista de {fuente, texto} | buscador simulado y documentos escritos a mano | src/tests/parciales/test_recuperar.py | campo "texto" renombrado a "contenido" | sí |
| filtrar | lista de {fuente, texto} | pareja (limpios, descartados) | fragmentos escritos a mano | src/tests/parciales/test_filtrar.py | deja pasar los intentos de inyección | sí |
| construir_prompt | pregunta y fragmentos | texto del prompt | fragmentos escritos a mano | src/tests/parciales/test_prompt.py | el prompt pierde el contexto | sí |
| generar (modelo) | texto del prompt | texto JSON con items | modelo simulado con prompts escritos a mano | src/tests/parciales/test_modelo.py | devuelve un diccionario en lugar de un texto | sí |
| empaquetar | texto y fragmentos | pareja (texto, fuentes sin repetir) | fragmentos escritos a mano | src/tests/parciales/test_empaquetar.py | repite las fuentes | sí |
| configuración | variables de entorno | entorno, clave, estado del modelo | monkeypatch con valores falsos | src/tests/parciales/test_config.py | pedir la clave sin ella ya no falla | sí |
| ingreso de hoy | patente | estado del ingreso o None | ninguno: datos simulados | src/tests/parciales/test_ingresos.py | cuenta ingresos de días anteriores como de hoy | sí |
| validación de datos | item extraído de una guía | item con requiere_confirmacion | items escritos a mano | src/tests/parciales/test_validacion.py | una calidad baja ya no pide confirmación | sí |

Pruebas de par y de cadena: `src/tests/parciales/test_cadena.py`. Pruebas de los contratos: `src/tests/parciales/test_contratos.py`.

## Comando de cada defecto

Desde la raíz del repositorio y con el entorno activo. Cada comando trabaja sobre una copia temporal.

```
python src/verificar_defectos.py src/servicio/cadena.py 'texto=d.page_content' 'contenido=d.page_content' src/tests/parciales/test_recuperar.py
python src/verificar_defectos.py src/servicio/cadena.py 'if detectar_inyeccion(fragmento' 'if False and detectar_inyeccion(fragmento' src/tests/parciales/test_filtrar.py
python src/verificar_defectos.py src/servicio/cadena.py '{contexto}' '(sin contexto)' src/tests/parciales/test_prompt.py
python src/verificar_defectos.py src/servicio/cadena.py 'return json.dumps(salida, ensure_ascii=False)' 'return salida' src/tests/parciales/test_modelo.py
python src/verificar_defectos.py src/servicio/cadena.py 'sorted(set(nombres))' 'sorted(nombres)' src/tests/parciales/test_empaquetar.py
python src/verificar_defectos.py src/servicio/config.py 'if not clave:' 'if False:' src/tests/parciales/test_config.py
python src/verificar_defectos.py src/servicio/logica.py 'dias == 0 and placa' 'dias >= 0 and placa' src/tests/parciales/test_ingresos.py
python src/verificar_defectos.py src/servicio/logica.py 'or calidad < 4' 'or calidad < 1' src/tests/parciales/test_validacion.py
```

En `test_config.py`, la primera versión (solo las dos pruebas del entorno) no detectaba el defecto de la clave: se agregaron las pruebas que piden la clave sin tenerla.

## Qué ve cada nivel

Cinco defectos de la primera lección, uno a la vez, con la suite completa (46 pruebas, con clave de Gemini), antes de agregar la guardia de contratos:

| Defecto | Del componente | De cadena | Casos por HTTP |
|---|---|---|---|
| D1 recuperar no encuentra nada | 2 | 3 | 1 (V-01) |
| D2 el prompt pierde el contexto | 2 | 3 | 1 (V-01) |
| D3 el modelo simulado devuelve un objeto | 3 | 1 | 0 |
| D4 empaquetar repite fuentes | 1 | 0 | 0 |
| D5 campo con otro nombre | 2 | 4 | 2 (V-01 y V-02) |

Solo las pruebas del componente detectaron los cinco. Por HTTP no se ve D3, porque el servicio usa Gemini y no el modelo simulado, ni D4. Sin clave, los casos por HTTP que recorren la cadena se omiten.
