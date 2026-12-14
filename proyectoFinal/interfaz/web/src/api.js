// Toda la conversacion con la API pasa por aqui. Los errores llegan con el mensaje del servicio.
export async function pedir(ruta, cuerpo) {
  let respuesta;
  try {
    respuesta = await fetch("/api" + ruta, cuerpo === undefined ? {} : {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(cuerpo),
    });
  } catch {
    throw new Error("No hay conexión con el servicio.");
  }
  const datos = await respuesta.json().catch(() => null);
  if (!respuesta.ok) throw new Error(datos?.mensaje || "El servicio no pudo responder.");
  return datos;
}

const articulos = new Map();

// Un articulo no cambia mientras la pagina esta abierta: se pide una sola vez.
export function articulo(id) {
  if (!articulos.has(id)) {
    articulos.set(id, pedir("/documentos/" + encodeURIComponent(id)).catch((error) => {
      articulos.delete(id);
      throw error;
    }));
  }
  return articulos.get(id);
}
