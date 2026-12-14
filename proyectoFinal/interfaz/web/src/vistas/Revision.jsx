import { useEffect, useState } from "react";
import { pedir } from "../api.js";
import { Error_, Fuente, NOMBRES, SelectorSeccion } from "../componentes.jsx";

export default function Revision() {
  const [seccion, setSeccion] = useState("reglamento");
  const [pendientes, setPendientes] = useState([]);
  const [proponiendo, setProponiendo] = useState(false);
  const [fallo, setFallo] = useState("");

  const cargar = () => pedir("/induccion/pendientes").then(setPendientes).catch((e) => setFallo(e.message));
  useEffect(() => { cargar(); }, []);

  async function ejecutar(accion) {
    setFallo("");
    try {
      await accion();
    } catch (error) {
      setFallo(error.message);
    }
    await cargar();
  }

  async function proponer() {
    setProponiendo(true);
    await ejecutar(() => pedir("/induccion/preguntas", { seccion }));
    setProponiendo(false);
  }

  const decidir = (id, aprobar) =>
    ejecutar(() => pedir(`/induccion/preguntas/${id}/decision`, { aprobar }));

  return (
    <section className="pagina">
      <header className="encabezado">
        <div>
          <h1>Revisión</h1>
          <p>La IA propone; tú decides. Ninguna pregunta llega a los trabajadores sin tu aprobación.</p>
        </div>
      </header>

      <div className="tarjeta proponer">
        <SelectorSeccion valor={seccion} alCambiar={setSeccion} conTodas={false} etiqueta="Tema de la pregunta" />
        <button type="button" className="primario" onClick={proponer} disabled={proponiendo}>
          {proponiendo ? "Proponiendo…" : "Proponer una pregunta"}
        </button>
      </div>
      <Error_ mensaje={fallo} />

      <h2 className="subtitulo">Por aprobar ({pendientes.length})</h2>
      {pendientes.length === 0 && <p className="tenue">No hay preguntas pendientes.</p>}
      {pendientes.map((p) => (
        <article key={p.id} className="tarjeta pendiente">
          <p className="sobretitulo" data-seccion={p.seccion}>
            {NOMBRES[p.seccion]} · {p.origen === "gemini" ? "propuesta por Gemini" : "propuesta en modo simulado"}
          </p>
          <h3>{p.pregunta}</h3>
          <ol>
            {p.opciones.map((o, i) => (
              <li key={i} className={i === p.correcta ? "correcta" : ""}>
                {o}{i === p.correcta && <em> — marcada como correcta</em>}
              </li>
            ))}
          </ol>
          <div className="fila">
            <Fuente id={p.articulo_id} />
            <div className="acciones">
              <button type="button" onClick={() => decidir(p.id, false)}>Descartar</button>
              <button type="button" className="primario" onClick={() => decidir(p.id, true)}>Aprobar</button>
            </div>
          </div>
        </article>
      ))}
    </section>
  );
}
