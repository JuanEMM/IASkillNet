# Matriz de riesgos

Fecha: 2026-12-14
Riesgos: 14

Puntaje = probabilidad (1 a 4) × impacto (1 a 4): 16 crítico, 9 a 12 alto, 4 a 8 medio, menos
de 4 bajo. Los valores son un juicio, no una medición.

| ID | Riesgo | Inherente | Mitigación | Evidencia | Estado | Residual | Nota o supervisión |
|---|---|---|---|---|---|---|---|
| R-01 | Orden para la IA escrita en la pregunta | 16 CRITICO | Filtro de entrada por reglas (`servicio/seguridad.py`) | MP-09 a MP-11, `tests/test_correcciones.py` | parcial | 9 ALTO | Frena las frases de la matriz; otras formulaciones aún pasan (LIM-02) |
| R-02 | Orden para la IA escondida en un documento | 8 MEDIO | Se descartan los fragmentos sospechosos y el prompt declara el contexto como información | MP-25, `test_ningun_documento_se_descarta_como_ataque` | parcial | 6 MEDIO | Son reglas por palabras; revisar el texto al cargar un reglamento |
| R-03 | Respuesta con una cifra o un artículo inventado | 12 ALTO | Verificación de respaldo y fuente visible | MP-19, MP-26, `test_una_cifra_inventada_no_pasa_la_revision` | parcial | 8 MEDIO | No ve una afirmación agregada sin cifras ni una cifra escrita con letras |
| R-04 | Responder con el artículo equivocado o no encontrarlo | 9 ALTO | Fuente visible con el texto original; sinónimos en la búsqueda; modo real | MP-23, MP-24 | aceptada | 9 ALTO | En modo simulado, las palabras fuera de la lista de sinónimos siguen fallando (LIM-01) |
| R-05 | Alguien sin permiso aprueba o descarta preguntas | 9 ALTO | Puertos publicados solo en `127.0.0.1` | `compose.yaml` | aceptada | 6 MEDIO | No hay inicio de sesión; no publicar el portal en una red |
| R-06 | Se publica una pregunta errónea | 9 ALTO | Comprobación automática y aprobación humana | MP-13 a MP-15, MP-19 | verificada | 6 MEDIO | Quien aprueba puede equivocarse: revisar la alternativa correcta contra la fuente |
| R-07 | El texto de las preguntas queda en los registros | 6 MEDIO | Los registros guardan solo cantidades y tiempos | MP-21, `test_la_consola_ve_los_pasos_y_los_registros_no_ven_el_texto` | verificada | 3 BAJO | |
| R-08 | Otra persona lee las preguntas en la consola | 6 MEDIO | El texto va solo en memoria y se apaga con `CONSOLA_MUESTRA_TEXTO=0` | MP-22 | parcial | 4 MEDIO | `.env.example` lo trae en 1, también si se pone producción |
| R-09 | El texto del reglamento sale hacia Google | 12 ALTO | Indexar exige `--enviar`; sin clave no envía | `test_sin_enviar_no_toca_la_api`, `test_sin_clave_no_envia` | parcial | 8 MEDIO | Autorizado el envío, viaja el texto completo; confirmarlo antes con la empresa |
| R-10 | Datos de personas o la clave terminan en git o en la imagen | 8 MEDIO | La copia publicada lleva datos ficticios; `.gitignore` y `.dockerignore` dejan fuera `datos/privado/` y `.env` | `tests/test_reglamento_publicado.py`, `verificar_dockerfile.py` DF-5 | verificada | 4 MEDIO | Revisar cada reglamento nuevo antes de publicarlo |
| R-11 | Gemini caído o sin cuota | 9 ALTO | Reintentos y error 503; respaldo opcional | `test_un_429_envuelto_se_reintenta`, `test_un_429_que_no_pasa_termina_en_timeout` | parcial | 6 MEDIO | Probado con dobles, no contra Gemini |
| R-12 | El camino real con Gemini falla al usarlo por primera vez | 12 ALTO | Pruebas con embeddings y modelo falsos | `test_la_cadena_con_el_modelo_real_doblado` | **sin verificar** | 12 ALTO | **Ejecutar con clave antes de la defensa** |
| R-13 | Se pierden preguntas y resultados | 4 MEDIO | Escritura atómica y carpeta montada como volumen | `servicio/almacen.py`, `compose.yaml` | aceptada | 4 MEDIO | No hay copia de respaldo |
| R-14 | El texto publicado permite reconocer a la empresa de origen | 6 MEDIO | Se reemplazaron nombre, dirección, sitios, personas y contactos | `tests/test_reglamento_publicado.py` | aceptada | 6 MEDIO | El resto es el texto original: publicarlo requiere permiso de su dueño |

Los `MP-` están en `matriz_pruebas.md`; los `test_`, en `tests/`.
