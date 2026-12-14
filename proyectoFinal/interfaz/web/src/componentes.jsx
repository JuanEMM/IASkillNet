import { createContext, useContext, useEffect, useRef, useState } from "react";
import { articulo } from "./api.js";

export const NOMBRES = { reglamento: "Reglamento", beneficios: "Beneficios", bonos: "Bonos" };

// Abrir un articulo desde cualquier vista
export const AbrirArticulo = createContext(() => {});

export function SelectorSeccion({ valor, alCambiar, conTodas = true, etiqueta }) {
  const opciones = [...(conTodas ? [["", "Todo"]] : []), ...Object.entries(NOMBRES)];
  return (
    <div className="selector" role="group" aria-label={etiqueta}>
      {opciones.map(([id, nombre]) => (
        <button key={id} type="button" data-seccion={id || "todas"}
          aria-pressed={valor === id} onClick={() => alCambiar(id)}>
          {nombre}
        </button>
      ))}
    </div>
  );
}

export function Fuente({ id }) {
  const abrir = useContext(AbrirArticulo);
  const [datos, setDatos] = useState(null);
  useEffect(() => {
    let vigente = true;
    articulo(id).then((a) => vigente && setDatos(a)).catch(() => {});
    return () => { vigente = false; };
  }, [id]);
  return (
    <button type="button" className="fuente" data-seccion={datos?.seccion} onClick={() => abrir(id)}>
      <span>{datos ? datos.referencia : id}</span>
      {datos && <small>{NOMBRES[datos.seccion]}</small>}
    </button>
  );
}

export function PanelArticulo({ id, alCerrar }) {
  const [datos, setDatos] = useState(null);
  const [fallo, setFallo] = useState("");
  const cerrar = useRef(null);
  useEffect(() => {
    setDatos(null);
    setFallo("");
    articulo(id).then(setDatos).catch((e) => setFallo(e.message));
    const antes = document.activeElement;
    cerrar.current?.focus();
    const tecla = (e) => e.key === "Escape" && alCerrar();
    window.addEventListener("keydown", tecla);
    return () => { window.removeEventListener("keydown", tecla); antes?.focus?.(); };
  }, [id]);
  return (
    <div className="velo" onClick={alCerrar}>
      <aside className="panel" role="dialog" aria-modal="true" aria-label="Texto original"
        onClick={(e) => e.stopPropagation()}>
        <header>
          <div>
            <p className="sobretitulo" data-seccion={datos?.seccion}>
              {datos ? NOMBRES[datos.seccion] : "Texto original"}
            </p>
            <h2>{datos?.referencia || (fallo ? "No disponible" : "Cargando…")}</h2>
          </div>
          <button ref={cerrar} type="button" className="icono" onClick={alCerrar} aria-label="Cerrar">✕</button>
        </header>
        {datos && datos.titulo !== datos.referencia && <p className="capitulo">{datos.titulo}</p>}
        <div className="texto">
          {fallo || datos?.texto.split(/\n+/).map((parrafo, i) => <p key={i}>{parrafo}</p>)}
        </div>
      </aside>
    </div>
  );
}

export function Error_({ mensaje }) {
  return mensaje ? <p className="error" role="alert">{mensaje}</p> : null;
}
