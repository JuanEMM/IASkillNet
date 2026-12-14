import { useEffect, useState } from "react";
import { pedir } from "../api.js";
import { Error_, Fuente, NOMBRES } from "../componentes.jsx";

export default function Resumen() {
  const [datos, setDatos] = useState(null);
  const [fallo, setFallo] = useState("");
  useEffect(() => {
    pedir("/induccion/resumen").then(setDatos).catch((e) => setFallo(e.message));
  }, []);

  return (
    <section className="pagina">
      <header className="encabezado">
        <div>
          <h1>Resultados</h1>
          <p>Qué se está entendiendo y qué no. No se guarda quién respondió.</p>
        </div>
      </header>
      <Error_ mensaje={fallo} />

      <div className="cifras">
        {datos?.secciones.map((s) => {
          const porcentaje = s.respuestas ? Math.round((100 * s.aciertos) / s.respuestas) : null;
          return (
            <div key={s.seccion} className="tarjeta cifra" data-seccion={s.seccion}>
              <p className="sobretitulo" data-seccion={s.seccion}>{NOMBRES[s.seccion]}</p>
              <p className="puntaje">{porcentaje === null ? "—" : porcentaje + "%"}</p>
              <progress max="100" value={porcentaje || 0} aria-label={"Aciertos en " + NOMBRES[s.seccion]} />
              <p className="tenue">
                {s.respuestas ? `${s.aciertos} de ${s.respuestas} respuestas correctas` : "Sin respuestas todavía"}
              </p>
            </div>
          );
        })}
      </div>

      <h2 className="subtitulo">Las que más se fallan</h2>
      {datos && datos.mas_falladas.length === 0 && <p className="tenue">Todavía no hay fallos registrados.</p>}
      {datos?.mas_falladas.map((f) => (
        <article key={f.pregunta} className="tarjeta fallada">
          <div>
            <h3>{f.pregunta}</h3>
            <p className="tenue">{f.fallos} de {f.respuestas} la fallaron</p>
          </div>
          <Fuente id={f.fuente} />
        </article>
      ))}
    </section>
  );
}
