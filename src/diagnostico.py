"""Ejecuta la cadena de consultas paso a paso y muestra que se entregan los componentes (Bloque 39).

Uso, desde la raiz del repositorio:
    python src/diagnostico.py
    python src/diagnostico.py quien registra la hora
Usa el buscador y el modelo simulados: no necesita red, clave ni Docker. Se detiene en el
primer componente que falla.
"""
import sys

from servicio import cadena

PREGUNTA = "Como se valida el RUT?"


def forma(valor):
    """Resume un valor sin volcarlo entero."""
    if isinstance(valor, list):
        claves = sorted({k for e in valor if isinstance(e, dict) for k in e})
        return f"lista de {len(valor)} elemento(s), claves {claves}"
    return f"{type(valor).__name__}: {str(valor)[:45]!r}"


def paso(nombre, funcion, *args):
    try:
        resultado = funcion(*args)
    except Exception as error:
        print(f"FALLA {nombre} -> {type(error).__name__}: {error}")
        raise SystemExit(1)
    print(f"ok    {nombre} -> {forma(resultado)}")
    return resultado


def main(pregunta):
    modelo = cadena.ModeloSimulado()
    fragmentos = paso("recuperar", cadena.recuperar, pregunta)
    limpios, _ = paso("filtrar", cadena.filtrar, fragmentos)
    prompt = paso("construir_prompt", cadena.construir_prompt, pregunta, limpios)
    texto = paso("generar", modelo.generar, prompt)
    paso("empaquetar", cadena.empaquetar, texto, limpios)


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or PREGUNTA)
