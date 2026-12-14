"""El contrato del servicio: que entra y que sale de cada endpoint.

Limites de entrada: la pregunta va de 3 a 500 caracteres, porque cada una puede terminar en una
llamada a Gemini.
"""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Seccion = Literal["reglamento", "beneficios", "bonos"]


class Consulta(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    pregunta: str = Field(min_length=3, max_length=500,
                          description="Pregunta del trabajador, entre 3 y 500 caracteres.",
                          examples=["que permiso me corresponde si me caso"])
    seccion: Seccion | None = Field(default=None, description="Donde buscar; null busca en todo.")


class Item(BaseModel):
    atributo: str = Field(description="Nombre corto del dato.")
    valor: str = Field(description="La respuesta, tomada de la fuente.")
    calidad: int = Field(ge=1, le=5, description="De 1 a 5; menor a 4 es parcial o un extracto.")
    fuente: str = Field(description="Id del articulo de donde sale, por ejemplo reg-12.")


class RespuestaConsulta(BaseModel):
    trace_id: str = Field(description="Identificador de la peticion, el mismo que en los logs.")
    items: list[Item] = Field(description="Vacia si los documentos no cubren la pregunta.")
    fuentes: list[str] = Field(description="Articulos recuperados para responder.")
    mensaje: str | None = Field(default=None, description="Explica por que no hay respuesta.")


class DatosSeccion(BaseModel):
    id: Seccion
    nombre: str
    articulos: int
    ficticio: bool = Field(description="true si la informacion es inventada.")


class ArticuloCompleto(BaseModel):
    id: str
    seccion: Seccion
    capitulo: str
    referencia: str
    titulo: str
    texto: str
    ficticio: bool


class Generar(BaseModel):
    seccion: Seccion


class PreguntaCompleta(BaseModel):
    """Lo que ve quien aprueba."""

    id: str
    seccion: Seccion
    articulo_id: str
    estado: str
    origen: str
    pregunta: str
    opciones: list[str]
    correcta: int
    explicacion: str


class PreguntaPractica(BaseModel):
    """Lo que ve el trabajador: sin la respuesta."""

    id: str
    seccion: Seccion
    pregunta: str
    opciones: list[str]


class Decision(BaseModel):
    aprobar: bool


class Respuesta(BaseModel):
    pregunta_id: str = Field(max_length=40)
    opcion: int = Field(ge=0, le=2)


class Correccion(BaseModel):
    acierto: bool
    correcta: int
    explicacion: str
    fuente: str


class Avance(BaseModel):
    seccion: Seccion
    respuestas: int
    aciertos: int


class Fallada(BaseModel):
    pregunta: str
    fuente: str
    respuestas: int
    fallos: int


class Resumen(BaseModel):
    secciones: list[Avance]
    mas_falladas: list[Fallada]


class Evento(BaseModel):
    n: int
    hora: str
    trace_id: str
    paso: str
    detalle: dict
    texto: str | None = None


class Trazas(BaseModel):
    ultimo: int
    eventos: list[Evento]


class CampoInvalido(BaseModel):
    campo: str
    problema: str


class ErrorRespuesta(BaseModel):
    codigo: str = Field(description="Codigo estable del error.")
    mensaje: str = Field(description="Explicacion legible.")
    campos: list[CampoInvalido] | None = None
