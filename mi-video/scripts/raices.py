"""Las rutas de `rutas.json`, resueltas para ESTA maquina. Version Python de `raices.mjs`.

**Por que existe.** `rutas.json` se escribia con rutas absolutas de un solo
sistema (`F:/linea`, `I:/My Drive/...`), y la misma configuracion tiene que
servir en Windows y en Linux. Asi que las rutas se escriben **relativas a unas
raices**, y solo las raices cambian de una maquina a otra:

    "raices": {
      "datos":        {"nt": "E:/video",   "posix": "/datos/video"},
      "drive":        {"nt": "I:/My Drive", "posix": "/home/<usuario>/Drive/<cuenta>"}
    },
    "origen":   "{datos}/brutos",
    "temporal": "{datos}/tmp"

`{nombre}` se cambia por la raiz de ese nombre en este sistema (`os.name`:
`nt` en Windows, `posix` en Linux). La variable de entorno
`VIDEO_RAIZ_<NOMBRE>` (`VIDEO_RAIZ_DATOS`, ...) gana sobre el fichero, para
mover una raiz sin tocarlo. Lo que no lleva llaves se queda como esta: `work`
y `public` siguen siendo relativas a `mi-video/`, como siempre.

Sin efectos al importar —no crea carpetas ni lee nada mas—, para que lo puedan
usar tambien `desplegar.py` y `db.py`, que no deben arrastrar `rutas.py`.
"""
import json
import os
import re

SISTEMA = "nt" if os.name == "nt" else "posix"
_LLAVE = re.compile(r"\{([A-Za-z0-9_]+)\}")


def _raiz(raices, nombre):
    env = os.environ.get(f"VIDEO_RAIZ_{nombre.upper()}")
    if env:
        return env.replace("\\", "/").rstrip("/")
    por_sistema = raices.get(nombre)
    if not isinstance(por_sistema, dict) or not por_sistema.get(SISTEMA):
        raise SystemExit(
            f"rutas.json usa {{{nombre}}} y no declara `raices.{nombre}.{SISTEMA}`"
            f" (ni hay VIDEO_RAIZ_{nombre.upper()}): hay que decir donde esta"
            " esa raiz en esta maquina.")
    return os.path.expanduser(por_sistema[SISTEMA]).replace("\\", "/").rstrip("/")


def expandir(valor, raices):
    """Cambia cada `{nombre}` de las cadenas por su raiz, en todo el arbol."""
    if isinstance(valor, str):
        return _LLAVE.sub(lambda m: _raiz(raices, m.group(1)), valor)
    if isinstance(valor, dict):
        return {k: (v if k.startswith("_") or k == "raices" else expandir(v, raices))
                for k, v in valor.items()}
    if isinstance(valor, list):
        return [expandir(v, raices) for v in valor]
    return valor


def cargar(ruta="rutas.json"):
    """`rutas.json` con las raices ya puestas para este sistema."""
    cfg = json.load(open(ruta, encoding="utf-8"))
    return expandir(cfg, cfg.get("raices") or {})


def en_disco_del_sistema(ruta):
    """Si `ruta` cae en el disco de arranque, donde aqui no se produce.

    En Windows lo dice la letra (`C:`). En Linux todas las rutas empiezan por
    `/`, asi que la letra no dice nada: lo dice el dispositivo. Se compara el
    de la carpeta existente mas cercana con el de `/`.
    """
    if SISTEMA == "nt":
        return bool(re.match(r"^[Cc]:|^/c/", ruta.replace("\\", "/")))
    p = os.path.abspath(os.path.expanduser(ruta))
    while not os.path.exists(p) and os.path.dirname(p) != p:
        p = os.path.dirname(p)
    return os.stat(p).st_dev == os.stat("/").st_dev
