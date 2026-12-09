r"""Muestra la respuesta del servicio a una peticion, en memoria y sin red (Bloque 42).

Uso, desde la raiz del repositorio (usa el modelo simulado):
    python src/mirar.py GET /ingresos/BXKL45
    python src/mirar.py POST /consultas '{"pregunta": "Hola?"}'
El cuerpo es JSON; admite escapes como ́.
"""

import json
import sys

from ejecutar_matriz import abrir_cliente


def main(argumentos):
    if len(argumentos) < 2:
        print(__doc__)
        return 2
    metodo, ruta = argumentos[0].upper(), argumentos[1]
    cuerpo = json.loads(argumentos[2]) if len(argumentos) > 2 else None
    r = abrir_cliente().request(metodo, ruta, json=cuerpo)
    print(f"estado {r.status_code}")
    print(json.dumps(r.json(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
