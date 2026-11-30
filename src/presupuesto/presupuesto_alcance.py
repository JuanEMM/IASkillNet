# Tareas con tecnologia que nunca usaste cuestan mas de lo que parece
FACTOR_NOVEDAD = 1.5
# Horas de laboratorio y evidencia que quedan en el modulo
HORAS_DISPONIBLES = 20
# Parte reservada para pruebas, documentacion y ensayo de la defensa
RESERVA_PRUEBAS_DOCS = 0.30
# Parte reservada para imprevistos
MARGEN_IMPREVISTOS = 0.20
CAPAS_OBLIGATORIAS = {"api", "rag", "contenedor"}

# Funcionalidades del servicio de porteria (docs/ficha_diseno_funcional.md, seccion 2).
# "novedad": tecnologia que todavia no se usa en el proyecto (FastAPI, Docker, PEFT, web).
# Las imprescindibles corresponden a los hitos H1 a H4 de la seccion 5.
funcionalidades = [
    {"id": "RF-03", "horas": 2, "capa": "api",
     "nombre": "Endpoint de consulta con trace_id (FastAPI sobre servicio_rag.py)",
     "tipo": "imprescindible", "novedad": True, "sistema_real": False},
    {"id": "RNF-07", "horas": 2, "capa": "contenedor",
     "nombre": "Contenedor que levanta el servicio con el indice como volumen",
     "tipo": "imprescindible", "novedad": True, "sistema_real": False},
    {"id": "RF-04", "horas": 1, "capa": "rag",
     "nombre": "Fuente citada desde indice_gate2/, reconstruible con un comando",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-01", "horas": 1, "capa": "api",
     "nombre": "Endpoint de extraccion de guias (prompt de consumir_gemini.py, cliente de servicio_rag.py)",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-02", "horas": 2, "capa": "otra",
     "nombre": "Validacion de patente y digito verificador del RUT",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-05", "horas": 2, "capa": "otra",
     "nombre": "Agregar ingresos confirmados al registro simulado",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-06", "horas": 2, "capa": "otra",
     "nombre": "Registro de salida y tiempo en planta",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-07", "horas": 1, "capa": "otra",
     "nombre": "Aprobacion humana de nuevas versiones del prompt (ya existe del Gate 2)",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-08", "horas": 6, "capa": "otra",
     "nombre": "Lectura de la guia desde una foto (requiere guias reales)",
     "tipo": "deseable", "novedad": True, "sistema_real": True},
    {"id": "RF-09", "horas": 8, "capa": "otra",
     "nombre": "Integracion con la barrera o el control de acceso real",
     "tipo": "deseable", "novedad": True, "sistema_real": True},
    {"id": "RF-10", "horas": 12, "capa": "otra",
     "nombre": "Interfaz web con historial de ingresos del turno",
     "tipo": "deseable", "novedad": True, "sistema_real": False},
    {"id": "RF-11", "horas": 20, "capa": "otra",
     "nombre": "Extraccion con PEFT (faltan 200 ejemplos etiquetados)",
     "tipo": "deseable", "novedad": True, "sistema_real": False},
]


def horas_reales(f):
    return f["horas"] * (FACTOR_NOVEDAD if f["novedad"] else 1)


def presupuesto():
    neto = 1 - RESERVA_PRUEBAS_DOCS - MARGEN_IMPREVISTOS
    return round(HORAS_DISPONIBLES * neto, 2)


def recortar(lista):
    limite = presupuesto()
    usado = 0.0
    dentro, fuera = [], []
    orden = sorted(
        lista,
        key=lambda f: (f["tipo"] != "imprescindible", horas_reales(f)),
    )
    for f in orden:
        h = horas_reales(f)
        if f["sistema_real"]:
            fuera.append((f, "requiere datos o sistemas reales"))
        elif usado + h <= limite:
            dentro.append(f)
            usado += h
        else:
            fuera.append((f, "no cabe en el presupuesto"))
    return dentro, fuera, usado

def informe(lista):
    pedido = sum(horas_reales(f) for f in lista)
    dentro, fuera, usado = recortar(lista)
    print(
        f"Pedido: {pedido:.1f} h | Presupuesto: {presupuesto():.1f} h "
        f"({pedido / presupuesto():.1f} veces lo disponible)"
    )
    print(f"\nDENTRO DEL MVP ({usado:.1f} h):")
    for f in dentro:
        print(
            f"  {f['id']} {f['nombre']} [{f['capa']}, {horas_reales(f):.1f} h]"
        )
    print("\nFUERA DE ALCANCE:")
    for f, motivo in fuera:
        print(f"  {f['id']} {f['nombre']} -> {motivo}")
    faltantes = CAPAS_OBLIGATORIAS - {f["capa"] for f in dentro}
    if faltantes:
        print(
            "\nATENCION: capas obligatorias sin cubrir:",
            ", ".join(sorted(faltantes)),
        )
    else:
        print("\nLas tres capas obligatorias estan cubiertas.")


if __name__ == "__main__":
    informe(funcionalidades)