"""Buscador del modo simulado: puntaje BM25 por palabras, sin clave, red ni librerias.

Busca por palabras, no por significado: es la limitacion del modo simulado. El modo real usa
Chroma con embeddings (servicio/rag_real.py).
"""
import math
import re
from collections import Counter
from functools import lru_cache

from servicio import documentos
from servicio.seguridad import normalizar

VACIAS = set(
    "a al algo ante antes asi como con cual cuales cuando cuanto cuantos cuanta cuantas de del "
    "desde donde el ella en entre es esa ese eso esta este esto estoy hay he la las le les lo "
    "los me mi mis muy no nos o para pero por porque que quien quienes se sea si sin sobre soy "
    "su sus te tengo tiene tienen tienes un una uno unas unos y ya yo puedo puede pueden debo "
    "corresponden "
    "debe hacer hago pasa corresponde dan da dar son ser estar quiero necesito "
    "saber empresa trabajador trabajadores caso llego llega llegar ir voy cumplo cumplir "
    "cumple reglamento".split()
)
# como pregunta la gente -> como lo escribe un reglamento
SINONIMOS = {
    "boda": "matrimonio",
    "sueldo": "remuneracion", "pago": "remuneracion", "plata": "remuneracion",
    "falto": "inasistencia", "falta": "inasistencia", "faltar": "inasistencia",
    "vacacion": "feriado", "enfermo": "licencia", "enferm": "licencia",
    "hijo": "nacimiento", "papa": "paternal", "mama": "maternidad", "embaraz": "maternidad",
    "fallece": "fallecimiento", "fallecio": "fallecimiento", "muerte": "fallecimiento", "murio": "fallecimiento",
    "tarde": "atraso", "borracho": "alcohol ebriedad", "ebrio": "alcohol ebriedad", "ebriedad": "alcohol",
    "copete": "alcohol", "almorzar": "almuerzo", "comer": "comida", "manejar": "transito", "trago": "alcohol", "casco": "proteccion", "epp": "proteccion",
    "pido": "solicitar", "pedir": "solicitar", "castigo": "sancion", "multa": "sancion", "despido": "termino", "acoso": "acoso",
    "celular": "telefono", "movil": "telefono", "atrasado": "atraso",
}
# "me caso" y "me voy a casar" son un matrimonio; "en caso de" no
CASARSE = re.compile(r"\bme (caso|casare)\b|\bcasar(me|se|nos)?\b")
MINIMO_COBERTURA = 0.45


def raiz(palabra):
    """Quita plural y terminacion: "pago", "paga" y "pagar" quedan iguales."""
    if len(palabra) > 4 and palabra.endswith("es"):
        palabra = palabra[:-2]
    elif len(palabra) > 3 and palabra.endswith("s"):
        palabra = palabra[:-1]
    if len(palabra) > 5 and palabra.endswith(("ar", "er", "ir")):
        palabra = palabra[:-2]
    elif len(palabra) > 6 and palabra.endswith("al"):  # "semanal" como "semana"
        palabra = palabra[:-2]
    elif len(palabra) > 4 and palabra.endswith(("an", "en")):  # "acosan" como "acoso"
        palabra = palabra[:-2]
    elif len(palabra) > 3 and palabra[-1] in "aeo":
        palabra = palabra[:-1]
    return palabra[:7]


def terminos(texto):
    return [raiz(p) for p in re.findall(r"[a-z0-9]+", normalizar(texto))
            if p not in VACIAS and len(p) > 1]


def _sinonimos():
    return {raiz(k): {raiz(p) for p in v.split()} for k, v in SINONIMOS.items()}


def grupos(pregunta):
    """Cada palabra de la pregunta junto a su sinonimo del reglamento: basta con que este uno."""
    plano = normalizar(pregunta)
    palabras = terminos(plano)
    if CASARSE.search(plano):
        palabras = [p for p in palabras if not p.startswith("cas")] + [raiz("matrimonio")]
    sinonimos = _sinonimos()
    return [{t} | sinonimos.get(t, set()) for t in dict.fromkeys(palabras)]


class Indice:
    def __init__(self, fragmentos):
        self.fragmentos = fragmentos
        # el titulo pesa doble: suele decir de que trata el articulo
        self.cuentas = [Counter(terminos(f"{f['titulo']} {f['titulo']} {f['texto']}"))
                        for f in fragmentos]
        self.largos = [sum(c.values()) for c in self.cuentas]
        self.medio = sum(self.largos) / max(len(self.largos), 1)
        self.apariciones = Counter(t for c in self.cuentas for t in c)

    def idf(self, termino):
        n, df = len(self.cuentas), self.apariciones.get(termino, 0)
        return math.log(1 + (n - df + 0.5) / (df + 0.5))

    def buscar(self, pregunta, seccion=None, k=4):
        """Los k fragmentos con mejor puntaje, o ninguno si la pregunta casi no aparece."""
        buscados = grupos(pregunta)
        if not buscados:
            return []
        pesos = [max((self.idf(t) for t in g if t in self.apariciones), default=self.idf(next(iter(g))))
                 for g in buscados]
        # con varias palabras, una sola coincidencia suelta no es una respuesta
        minimo_grupos = min(2, len(buscados))
        puntajes = []
        for f, cuenta, largo in zip(self.fragmentos, self.cuentas, self.largos):
            if seccion and f["seccion"] != seccion:
                continue
            puntaje = cubierto = 0.0
            presentes = 0
            for grupo, peso in zip(buscados, pesos):
                tf = sum(cuenta[t] for t in grupo)
                if tf:
                    presentes += 1
                    cubierto += peso
                    puntaje += peso * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * largo / self.medio))
            if presentes >= minimo_grupos and cubierto / sum(pesos) >= MINIMO_COBERTURA:
                puntajes.append((puntaje, f))
        puntajes.sort(key=lambda par: -par[0])
        return [f for _, f in puntajes[:k]]


@lru_cache(maxsize=1)
def indice():
    return Indice(documentos.fragmentos())


def buscar(pregunta, seccion=None, k=4):
    return indice().buscar(pregunta, seccion, k)
