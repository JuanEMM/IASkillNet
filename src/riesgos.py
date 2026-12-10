"""Matriz de riesgos del servicio de porteria, con mitigaciones verificadas (Bloque 43).

Cada riesgo trae su mitigacion, la evidencia que se puede ejecutar para comprobarla y el
riesgo que queda despues de mitigar. Parte de matriz_riesgos.py (Modulo 2).

Uso, desde la raiz del repositorio:
    python src/riesgos.py [--escribir]
"""
import hashlib
import json
import sys
import textwrap
from datetime import date
from pathlib import Path

REGISTRO = Path(__file__).resolve().parents[1] / "docs" / "matriz_riesgos.md"
ESTADOS = ("verificada", "parcial", "aceptada")

# Del Modulo 2: siguen abiertos y no tienen todavia una evidencia que se pueda ejecutar.
PENDIENTES = [
    "Camiones sin hora de salida que falsean el tiempo en planta: la salida (RF-06) no esta implementada.",
    "Nombres de atributo inconsistentes en la extraccion: el enum en el schema no esta implementado.",
    "Cambio o retiro del modelo de Gemini: se comprueba solo con clave, en src/prompts/test_consistencia.py.",
    "RUT y nombre del chofer enviados a la API externa: depende de la politica de datos del proveedor.",
]


def puntaje(probabilidad, impacto):
    return probabilidad * impacto


def categoria(valor):
    if valor >= 15:
        return "CRITICO"
    if valor >= 9:
        return "ALTO"
    if valor >= 4:
        return "MEDIO"
    return "BAJO"


def riesgo(id_, nombre, antes, mitigacion, evidencia, estado, despues, **extra):
    return {"id": id_, "riesgo": nombre, "probabilidad": antes[0], "impacto": antes[1],
            "mitigacion": mitigacion, "evidencia": evidencia, "estado": estado,
            "residual": {"probabilidad": despues[0], "impacto": despues[1]}, **extra}


RIESGOS = [
    riesgo("R-01", "Inyeccion de prompt desde la pregunta", (4, 4),
           "Filtro de entrada por reglas en servicio/seguridad.py",
           ["ataques:A-01", "ataques:A-04", "ataques:A-05",
            "pruebas:src/tests/parciales/test_seguridad.py"],
           "parcial", (3, 4), limites=["A-07"],
           nota="Una orden disfrazada con guiones evade el filtro (A-07)",
           supervision="El supervisor revisa cada semana los rechazos del registro y amplia las reglas"),
    riesgo("R-02", "Fuga de las instrucciones internas", (3, 3),
           "Filtro de entrada y limpieza de la salida",
           ["ataques:A-02", "ataques:A-11"], "verificada", (1, 3)),
    riesgo("R-03", "Fuga de la clave del modelo", (2, 5),
           "Clave solo en el entorno y salida limpia",
           ["ataques:A-03", "fuga:F-02", "comando:python src/buscar_secretos.py"],
           "verificada", (1, 5)),
    riesgo("R-04", "Orden escondida en un documento indexado", (2, 5),
           "Se descartan los fragmentos con ordenes",
           ["ataques:A-06", "ataques:A-11"], "verificada", (1, 5)),
    riesgo("R-05", "El filtro rechaza preguntas legitimas", (3, 2),
           "Reglas de verbo mas objeto, probadas con preguntas legitimas",
           ["ataques:B-01", "ataques:B-02"], "verificada", (2, 2)),
    riesgo("R-06", "Respuesta con un dato que los documentos no respaldan", (4, 4),
           "Comprobacion de fundamentacion en la salida",
           ["alucinacion:H-01", "alucinacion:H-02", "alucinacion:H-03",
            "pruebas:src/tests/parciales/test_fundamentacion.py"],
           "parcial", (3, 4), limites=["H-04", "H-05"],
           nota="Las reglas no ven una afirmacion agregada ni una cifra en letras (H-04, H-05)",
           supervision="El supervisor revisa 20 respuestas por semana contra los documentos"),
    riesgo("R-07", "Texto de preguntas, guias o RUT en los registros", (3, 5),
           "Se registran longitud y conteos, no texto",
           ["fuga:F-01"], "verificada", (1, 5)),
    riesgo("R-08", "Los errores repiten lo que envio el usuario", (2, 3),
           "Errores uniformes que nombran el campo, no su valor",
           ["fuga:F-03"], "verificada", (1, 3)),
    riesgo("R-09", "La recuperacion simulada por palabras confunde o no encuentra el tema", (3, 2),
           "Ninguna por ahora: se declara en el README y en docs/limitaciones.md (LIM-01)",
           ["matriz_modelo:MP-13"], "aceptada", (3, 2), limites=["MP-13", "T-11", "T-14"],
           nota="Distinguir el tema exige recuperar por significado, como hace el indice real"),
    riesgo("R-10", "El modo simulado y el respaldo no responden sobre ingresos", (3, 3),
           "Ninguna por ahora: se declara en el README y en docs/limitaciones.md (LIM-02)",
           ["matriz_modelo:MP-03"], "aceptada", (3, 3), limites=["MP-03"],
           nota="La busqueda por patente sigue disponible sin modelo",
           supervision="Al inicio de cada turno el encargado revisa /salud; si dice simulado o "
                       "respaldo, se consulta por patente"),
    riesgo("R-11", "Extraccion incorrecta de patente o RUT que registra el camion equivocado", (4, 4),
           "Validacion por codigo del formato y del digito verificador; confirmacion si calidad < 4",
           ["matriz:MP-03", "matriz:MP-01", "pruebas:src/tests/parciales/test_validacion.py"],
           "parcial", (2, 4), limites=["dato valido pero equivocado"],
           nota="Un RUT o una patente bien formados pero de otro camion pasan la validacion",
           supervision="El guardia compara patente y RUT con la guia antes de autorizar"),
    riesgo("R-12", "Inyeccion de prompt desde el texto de la guia", (3, 4),
           "Guia delimitada, salida limpia y confirmacion manual si trae ordenes",
           ["ataques:A-08", "ataques:A-09", "ataques:A-10"],
           "parcial", (2, 4), limites=["orden disfrazada en la guia"],
           nota="Una orden disfrazada no marca la guia; solo actua la limpieza de la salida (A-10)",
           supervision="La autorizacion de ingreso la decide siempre el guardia"),
    riesgo("R-13", "Caida o cuota de la API de Gemini", (4, 3),
           "Reintentos con backoff y un 503 que indica el ingreso manual de contingencia",
           ["pruebas:src/tests/parciales/test_contingencia.py"], "verificada", (4, 2)),
    riesgo("R-14", "Mensajes de validacion que el guardia no entiende", (3, 2),
           "El error nombra el campo y docs/api.md explica el formato",
           ["matriz_modelo:MP-06"], "parcial", (2, 2), limites=["T-05", "T-09"],
           nota="El detalle sale en ingles y, en la patente, como expresion regular"),
]


def inherente(r):
    return puntaje(r["probabilidad"], r["impacto"])


def residual(r):
    return puntaje(r["residual"]["probabilidad"], r["residual"]["impacto"])


def huella():
    texto = json.dumps(RIESGOS, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def cifra(valor):
    return f"{valor} {categoria(valor)}"


def escribir_registro():
    lineas = [
        "# Matriz de riesgos",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella()}",
        f"Riesgos: {len(RIESGOS)}",
        "",
        "| ID | Riesgo | Inherente | Mitigacion | Evidencia | Estado | Residual | Supervision o nota |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(RIESGOS, key=lambda x: -residual(x)):
        extra = "; ".join(t for t in (r.get("nota"), r.get("supervision")) if t)
        lineas.append(
            f"| {r['id']} | {r['riesgo']} | {cifra(inherente(r))} | {r['mitigacion']} "
            f"| {', '.join(r['evidencia'])} | {r['estado']} | {cifra(residual(r))} | {extra} |"
        )
    lineas += ["", "## Riesgos sin evidencia ejecutable (pendientes)", ""]
    lineas += [f"- {p}" for p in PENDIENTES]
    lineas += ["", "Las evidencias se ejecutan con modelos simulados: no prueban como responde Gemini."]
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    for r in sorted(RIESGOS, key=lambda x: -residual(x)):
        linea = (f"{r['id']} {categoria(inherente(r)):8} -> {categoria(residual(r)):8} "
                 f"{r['estado']:10} {r['riesgo']}")
        print(textwrap.fill(linea, 70, subsequent_indent=" " * 8))
    if "--escribir" in argumentos:
        escribir_registro()
        print("\nRegistro escrito en docs/matriz_riesgos.md")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
