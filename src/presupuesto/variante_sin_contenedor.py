from presupuesto_alcance import funcionalidades, informe

sin_contenedor = [f for f in funcionalidades if f["capa"] != "contenedor"]
informe(sin_contenedor)