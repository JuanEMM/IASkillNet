"""Registro de ingresos de EJEMPLO de la porteria (datos inventados, RUT enmascarado).

Es la unica fuente de estos datos: servicio_rag.py los indexa en Chroma y el servicio
(src/servicio/logica.py) los consulta directo por patente, sin modelo. Las fechas son
relativas al dia actual: dias_atras = 0 es hoy.
"""
# (dias_atras, hora, patente, guia, chofer, carga, kg, bultos, origen, destino, hora_salida, calidad)
INGRESOS_EJEMPLO = [
    (2, "08:40", "HJKL93", "100170", "Ana S.", "electrodomesticos", 3400, 85, "San Antonio", "Santiago", "13:05", 5),
    (2, "14:20", "LMNB64", "100171", "Luis T.", "maderas", 15000, 60, "Concepcion", "Santiago", "17:30", 5),
    (1, "08:00", "BXKL45", "100198", "Juan P.", "fruta fresca", 1100, 38, "Rancagua", "Santiago", "10:20", 5),
    (1, "09:30", "TVWX81", "100199", "Rosa C.", "insumos agricolas", 9800, 150, "Talca", "Santiago", "12:45", 4),
    (1, "13:45", "CPRT72", "100200", "Maria L.", "cajas de vino", 8200, 310, "Curico", "Santiago", "16:10", 5),
    (1, "15:10", "DFGH18", "100201", "Pedro R.", "cemento en sacos", 21500, 430, "Melipilla", "Santiago", "17:55", 5),
    (0, "07:40", "BXKL45", "100231", "Juan P.", "fruta fresca", 1200, 40, "Rancagua", "Santiago", None, 5),
    (0, "08:15", "CPRT72", "100232", "Maria L.", "cajas de vino", 8500, 320, "Curico", "Santiago", None, 5),
    (0, "09:05", "DFGH18", "100233", "Pedro R.", "cemento en sacos", 22000, 440, "Melipilla", "Santiago", "11:50", 4),
    (0, "10:30", "HJKL93", "100234", "Ana S.", "electrodomesticos", 3400, 85, "San Antonio", "Santiago", None, 5),
    (0, "11:20", "LMNB64", "100235", "Luis T.", "maderas", 15000, 60, "Concepcion", "Santiago", None, 3),
    (0, "12:10", "RSTV27", "100236", "Carla M.", "productos lacteos", 6200, 210, "Osorno", "Santiago", None, 5),
]


def fuente_de(n):
    """Nombre de la fuente del ingreso n (desde 1), el mismo que usa el indice: ingreso-0007."""
    return f"ingreso-{n:04d}"
