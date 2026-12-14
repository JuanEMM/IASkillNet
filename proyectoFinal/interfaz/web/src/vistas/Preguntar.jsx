import { useEffect, useRef, useState } from "react";
import { pedir } from "../api.js";
import { Fuente, SelectorSeccion } from "../componentes.jsx";

const SUGERENCIAS = [
  ["reglamento", "¿Cuántos días de vacaciones me corresponden?"],
  ["reglamento", "¿Cómo pido un permiso?"],
  ["reglamento", "¿Puedo usar el celular en la planta?"],
  ["beneficios", "¿Tengo seguro dental?"],
  ["bonos", "¿Cuánto es el bono de asistencia?"],
  ["bonos", "¿Cuándo se paga el aguinaldo de Navidad?"],
];

function Respuesta({ mensaje }) {
  if (mensaje.cargando) {
    return <div className="burbuja asistente pensando" aria-label="Buscando"><i /><i /><i /></div>;
  }
  if (mensaje.error) return <div className="burbuja asistente fallo">{mensaje.error}</div>;
  const { items, aviso } = mensaje;
  if (!items.length) return <div className="burbuja asistente vacia">{aviso}</div>;
  return (
    <div className="burbuja asistente">
      {items.map((item, i) => (
        <article key={i}>
          <p>{item.valor}</p>
          <div className="fuentes">
            <Fuente id={item.fuente} />
            {item.calidad < 4 && <span className="nota">Extracto del texto: revisa el artículo completo.</span>}
          </div>
        </article>
      ))}
    </div>
  );
}

export default function Preguntar({ mensajes, setMensajes }) {
  const [seccion, setSeccion] = useState("");
  const [texto, setTexto] = useState("");
  const [ocupado, setOcupado] = useState(false);
  const fin = useRef(null);

  useEffect(() => { fin.current?.scrollIntoView({ behavior: "smooth", block: "end" }); }, [mensajes]);

  async function enviar(pregunta) {
    const limpia = pregunta.trim();
    if (limpia.length < 3 || ocupado) return;
    setTexto("");
    setOcupado(true);
    const id = Date.now();
    setMensajes((m) => [...m, { id, pregunta: limpia }, { id: id + 1, cargando: true }]);
    let respuesta;
    try {
      const r = await pedir("/consultas", { pregunta: limpia, seccion: seccion || null });
      respuesta = { id: id + 1, items: r.items, aviso: r.mensaje };
    } catch (error) {
      respuesta = { id: id + 1, error: error.message };
    }
    setMensajes((m) => m.map((x) => (x.id === id + 1 ? respuesta : x)));
    setOcupado(false);
  }

  return (
    <section className="conversacion">
      <header className="encabezado">
        <div>
          <h1>Preguntar</h1>
          <p>Reglamento interno, beneficios y bonos. Cada respuesta muestra de dónde salió.</p>
        </div>
        <SelectorSeccion valor={seccion} alCambiar={setSeccion} etiqueta="Buscar en" />
      </header>

      <div className="mensajes" aria-live="polite">
        {mensajes.length === 0 && (
          <div className="inicio">
            <h2>¿En qué te ayudo?</h2>
            <div className="sugerencias">
              {SUGERENCIAS.filter(([s]) => !seccion || s === seccion).map(([s, p]) => (
                <button key={p} type="button" data-seccion={s} onClick={() => enviar(p)}>{p}</button>
              ))}
            </div>
          </div>
        )}
        {mensajes.map((m) => m.pregunta
          ? <div key={m.id} className="burbuja propia">{m.pregunta}</div>
          : <Respuesta key={m.id} mensaje={m} />)}
        <div ref={fin} />
      </div>

      <form className="redactar" onSubmit={(e) => { e.preventDefault(); enviar(texto); }}>
        <input value={texto} onChange={(e) => setTexto(e.target.value)} maxLength={500}
          placeholder="Escribe tu pregunta…" aria-label="Tu pregunta" />
        <button type="submit" className="primario" disabled={ocupado || texto.trim().length < 3}>
          Preguntar
        </button>
      </form>
    </section>
  );
}
