import { useEffect, useRef, useState } from "react";
import { pedir } from "../api.js";

const PASOS = {
  pregunta_recibida: "Pregunta recibida",
  filtro_de_seguridad: "Filtro de seguridad",
  fragmentos_recuperados: "Fragmentos recuperados",
  prompt_armado: "Prompt armado",
  modelo: "Modelo",
  verificacion_de_respaldo: "Verificación de respaldo",
  respuesta_enviada: "Respuesta enviada",
  sin_respuesta: "Sin respuesta",
  articulo_elegido: "Artículo elegido",
  pregunta_propuesta: "Pregunta propuesta",
  esperando_aprobacion: "Esperando aprobación de una persona",
  decision_de_la_persona: "Decisión de la persona",
  respuesta_de_induccion: "Respuesta de inducción",
};
const ETIQUETAS = { ms: "tiempo", nombre: "motor", seccion: "sección", codigos: "problemas" };

function tono(evento) {
  const { resultado } = evento.detalle;
  if (["rechazada", "bloqueada", "descartada", "fallo"].includes(resultado)) return "malo";
  if (evento.paso === "sin_respuesta" || evento.paso === "esperando_aprobacion") return "espera";
  return "bueno";
}

function valor(clave, v) {
  if (Array.isArray(v)) return v.length ? v.join(", ") : "ninguno";
  return clave === "ms" ? v + " ms" : String(v);
}

export default function Consola() {
  const [eventos, setEventos] = useState([]);
  const [pausa, setPausa] = useState(false);
  const [conectado, setConectado] = useState(true);
  const ultimo = useRef(0);
  const fin = useRef(null);

  useEffect(() => { document.title = "Consola en vivo"; }, []);

  useEffect(() => {
    if (pausa) return undefined;
    let vigente = true;
    let reloj;
    // una consulta detras de otra: nunca dos a la vez
    async function consultar() {
      try {
        const r = await pedir("/trazas?desde=" + ultimo.current);
        if (!vigente) return;
        setConectado(true);
        const reiniciado = r.ultimo < ultimo.current;
        ultimo.current = r.ultimo;
        if (r.eventos.length) setEventos((e) => [...(reiniciado ? [] : e), ...r.eventos].slice(-300));
      } catch {
        if (vigente) setConectado(false);
      }
      if (vigente) reloj = setTimeout(consultar, 1000);
    }
    consultar();
    return () => { vigente = false; clearTimeout(reloj); };
  }, [pausa]);

  useEffect(() => { fin.current?.scrollIntoView({ block: "end" }); }, [eventos]);

  const grupos = [];
  for (const e of eventos) {
    let grupo = grupos.find((g) => g.id === e.trace_id);
    if (!grupo) grupos.push((grupo = { id: e.trace_id, hora: e.hora, pasos: [] }));
    grupo.pasos.push(e);
  }

  const estado = pausa ? "En pausa" : conectado ? "En vivo" : "Sin conexión";
  return (
    <div className="consola">
      <header>
        <h1>Consola del asistente</h1>
        <span className="estado" data-estado={estado}>{estado}</span>
        <button type="button" onClick={() => setPausa(!pausa)}>{pausa ? "Reanudar" : "Pausar"}</button>
        <button type="button" onClick={() => setEventos([])}>Limpiar</button>
      </header>
      {grupos.length === 0 && <p className="espera">Esperando actividad… haz una pregunta en la otra ventana.</p>}
      {grupos.map((g) => (
        <section key={g.id} className="peticion">
          <h2><time>{g.hora}</time> <code>{g.id}</code></h2>
          <ol>
            {g.pasos.map((e) => (
              <li key={e.n} className={tono(e)}>
                <div className="paso">
                  <strong>{PASOS[e.paso] || e.paso}</strong>
                  {Object.entries(e.detalle).map(([k, v]) => (
                    <span key={k} className="dato">
                      <em>{ETIQUETAS[k] || k}</em> {valor(k, v)}
                    </span>
                  ))}
                </div>
                {e.texto && <pre>{e.texto}</pre>}
              </li>
            ))}
          </ol>
        </section>
      ))}
      <div ref={fin} />
    </div>
  );
}
