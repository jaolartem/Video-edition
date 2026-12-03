/**
 * Las rutas de `rutas.json`, resueltas para ESTA máquina. Versión JS de `raices.py`.
 *
 * La misma configuración sirve en Windows y en Linux: las rutas se escriben
 * **relativas a unas raíces** (`"origen": "{datos}/brutos"`) y sólo las raíces
 * cambian de un sistema a otro (`raices.datos.nt` / `raices.datos.posix`).
 * `VIDEO_RAIZ_<NOMBRE>` gana sobre el fichero. Lo que no lleva llaves se queda
 * como está (`work`, `public`, relativas a `mi-video/`).
 *
 * Sin efectos al importar. Las reglas son las de `raices.py`; si cambia una,
 * cambian las dos.
 */
import fs from "fs";
import os from "os";
import path from "path";

export const SISTEMA = process.platform === "win32" ? "nt" : "posix";
const LLAVE = /\{([A-Za-z0-9_]+)\}/g;

const raiz = (raices, nombre) => {
  const env = process.env[`VIDEO_RAIZ_${nombre.toUpperCase()}`];
  if (env) return env.replace(/\\/g, "/").replace(/\/+$/, "");
  const v = raices?.[nombre]?.[SISTEMA];
  if (!v)
    throw new Error(
      `rutas.json usa {${nombre}} y no declara \`raices.${nombre}.${SISTEMA}\`` +
        ` (ni hay VIDEO_RAIZ_${nombre.toUpperCase()}): hay que decir dónde está` +
        " esa raíz en esta máquina.",
    );
  const casa = v.startsWith("~") ? os.homedir() + v.slice(1) : v;
  return casa.replace(/\\/g, "/").replace(/\/+$/, "");
};

/** Cambia cada `{nombre}` de las cadenas por su raíz, en todo el árbol. */
export function expandir(valor, raices) {
  if (typeof valor === "string") return valor.replace(LLAVE, (_, n) => raiz(raices, n));
  if (Array.isArray(valor)) return valor.map((v) => expandir(v, raices));
  if (valor && typeof valor === "object")
    return Object.fromEntries(
      Object.entries(valor).map(([k, v]) => [
        k,
        k.startsWith("_") || k === "raices" ? v : expandir(v, raices),
      ]),
    );
  return valor;
}

/** `rutas.json` con las raíces ya puestas para este sistema. */
export function cargar(ruta = "rutas.json") {
  const cfg = JSON.parse(fs.readFileSync(ruta, "utf8"));
  return expandir(cfg, cfg.raices ?? {});
}

/**
 * Si `ruta` cae en el disco de arranque. En Windows lo dice la letra; en Linux
 * todo empieza por `/`, así que lo dice el dispositivo de la carpeta existente
 * más cercana, comparado con el de `/`.
 */
export function enDiscoDelSistema(ruta) {
  if (SISTEMA === "nt") return /^[Cc]:|^\/c\//.test(ruta.replace(/\\/g, "/"));
  let p = path.resolve(ruta);
  while (!fs.existsSync(p) && path.dirname(p) !== p) p = path.dirname(p);
  return fs.statSync(p).dev === fs.statSync("/").dev;
}
