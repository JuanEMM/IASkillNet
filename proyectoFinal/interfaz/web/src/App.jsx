import { useEffect, useState } from "react";
import { pedir } from "./api.js";
import { AbrirArticulo, PanelArticulo } from "./componentes.jsx";
import Consola from "./vistas/Consola.jsx";
import Induccion from "./vistas/Induccion.jsx";
import Preguntar from "./vistas/Preguntar.jsx";
import Resumen from "./vistas/Resumen.jsx";
import Revision from "./vistas/Revision.jsx";

const VISTAS = [
  ["preguntar", "Preguntar", "?"],
  ["induccion", "Inducción", "✓"],
  ["revision", "Revisión", "✎"],
  ["resumen", "Resultados", "▤"],
];
const MODOS = { simulado: "Modo simulado", respaldo: "Modo de respaldo", real: "Gemini", ninguno: "Sin modelo" };

function useRuta() {
  const leer = () => window.location.hash.replace(/^#\/?/, "") || "preguntar";
  const [ruta, setRuta] = useState(leer);
  useEffect(() => {
    const cambiar = () => setRuta(leer());
    window.addEventListener("hashchange", cambiar);
    return () => window.removeEventListener("hashchange", cambiar);
  }, []);
  return ruta;
}

export default function App() {
  const ruta = useRuta();
  const [abierto, setAbierto] = useState(null);
  const [modo, setModo] = useState("");
  // la conversacion se guarda aqui para no perderla al cambiar de vista
  const [mensajes, setMensajes] = useState([]);

  useEffect(() => {
    pedir("/salud").then((s) => setModo(s.modelo_activo)).catch(() => setModo("sin-conexion"));
  }, []);

  useEffect(() => setAbierto(null), [ruta]);

  if (ruta === "consola") return <Consola />;

  return (
    <AbrirArticulo.Provider value={setAbierto}>
      <div className="marco">
        <nav className="lateral" aria-label="Secciones">
          <div className="marca"><span aria-hidden="true">PT</span><strong>Portal del trabajador</strong></div>
          <ul>
            {VISTAS.map(([id, nombre, icono]) => (
              <li key={id}>
                <a href={"#/" + id} aria-current={ruta === id ? "page" : undefined}>
                  <i aria-hidden="true">{icono}</i>{nombre}
                </a>
              </li>
            ))}
          </ul>
          <div className="pie">
            <a href="#/consola" target="consola" className="enlace-consola">Abrir consola en vivo ↗</a>
            {modo && <span className="modo" data-modo={modo}>{MODOS[modo] || "Sin conexión"}</span>}
          </div>
        </nav>
        <main>
          {ruta === "induccion" ? <Induccion />
            : ruta === "revision" ? <Revision />
            : ruta === "resumen" ? <Resumen />
            : <Preguntar mensajes={mensajes} setMensajes={setMensajes} />}
        </main>
      </div>
      {abierto && <PanelArticulo id={abierto} alCerrar={() => setAbierto(null)} />}
    </AbrirArticulo.Provider>
  );
}
