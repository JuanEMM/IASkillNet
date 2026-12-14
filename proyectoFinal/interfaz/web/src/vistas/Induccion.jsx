import { useEffect, useState } from "react";
import { pedir } from "../api.js";
import { Error_, Fuente, SelectorSeccion } from "../componentes.jsx";

const LETRAS = ["A", "B", "C"];

export default function Induccion() {
  const [seccion, setSeccion] = useState("reglamento");
  const [preguntas, setPreguntas] = useState(null);
  const [indice, setIndice] = useState(0);
  const [elegida, setElegida] = useState(null);
  const [correccion, setCorreccion] = useState(null);
  const [aciertos, setAciertos] = useState(0);
  const [fallo, setFallo] = useState("");

  function empezar() {
    setPreguntas(null);
    setIndice(0);
    setElegida(null);
    setCorreccion(null);
    setAciertos(0);
    setFallo("");
    pedir("/induccion/practica?seccion=" + seccion).then(setPreguntas).catch((e) => setFallo(e.message));
  }
  useEffect(empezar, [seccion]);

  async function responder(opcion) {
    if (elegida !== null) return;
    setElegida(opcion);
    setFallo("");
    try {
      const r = await pedir("/induccion/respuestas", { pregunta_id: preguntas[indice].id, opcion });
      setCorreccion(r);
      if (r.acierto) setAciertos((n) => n + 1);
    } catch (error) {
      setElegida(null);
      setFallo(error.message);
    }
  }

  function siguiente() {
    setIndice((i) => i + 1);
    setElegida(null);
    setCorreccion(null);
  }

  const total = preguntas?.length || 0;
  const actual = preguntas?.[indice];

  return (
    <section className="pagina">
      <header className="encabezado">
        <div>
          <h1>Inducción</h1>
          <p>Situaciones reales de trabajo. Si fallas, ves de inmediato lo que dice el texto.</p>
        </div>
        <SelectorSeccion valor={seccion} alCambiar={setSeccion} conTodas={false} etiqueta="Tema" />
      </header>
      <Error_ mensaje={fallo} />

      {preguntas && total === 0 && (
        <div className="tarjeta vacio">
          <h2>Todavía no hay preguntas de este tema</h2>
          <p>Propón y aprueba algunas en <a href="#/revision">Revisión</a>.</p>
        </div>
      )}

      {actual && (
        <div className="tarjeta pregunta">
          <div className="avance">
            <span>Pregunta {indice + 1} de {total}</span>
            <progress max={total} value={indice + (correccion ? 1 : 0)} />
          </div>
          <h2>{actual.pregunta}</h2>
          <div className="alternativas">
            {actual.opciones.map((opcion, i) => {
              const estado = !correccion ? (elegida === i ? "elegida" : "")
                : i === correccion.correcta ? "correcta" : i === elegida ? "errada" : "apagada";
              return (
                <button key={i} type="button" className={estado} onClick={() => responder(i)}
                  disabled={elegida !== null}>
                  <b>{LETRAS[i]}</b><span>{opcion}</span>
                </button>
              );
            })}
          </div>
          {correccion && (
            <div className={"correccion " + (correccion.acierto ? "bien" : "mal")} role="status">
              <strong>{correccion.acierto ? "¡Correcto!" : "No es esa."}</strong>
              <p>{correccion.explicacion}</p>
              <div className="fila">
                <Fuente id={correccion.fuente} />
                <button type="button" className="primario" onClick={siguiente}>
                  {indice + 1 < total ? "Siguiente" : "Ver mi resultado"}
                </button>
              </div>
            </div>
          )}
        </div>
      )}

      {total > 0 && indice >= total && (
        <div className="tarjeta vacio">
          <p className="puntaje">{aciertos} / {total}</p>
          <h2>{aciertos === total ? "Todo correcto" : "Buen avance: repasa las que fallaste"}</h2>
          <button type="button" className="primario" onClick={empezar}>Repetir</button>
        </div>
      )}
    </section>
  );
}
