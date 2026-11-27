"""Piezas compartidas por todas las herramientas: rutas, clave de voz y ffmpeg."""
import json
import os
import shutil
import subprocess
import sys

# Que los acentos se vean bien también en la consola de Windows.
for _flujo in (sys.stdout, sys.stderr):
    try:
        _flujo.reconfigure(encoding="utf-8")
    except Exception:
        pass

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERRAMIENTAS = os.path.join(RAIZ, "herramientas")
MATERIAL = os.path.join(RAIZ, "material")
ARCHIVO_ENV = os.path.join(RAIZ, ".env")

# Voz de ElevenLabs ("Alejandro", español) y modelo multilingüe.
# Puedes cambiarla poniendo ELEVENLABS_VOICE_ID=... en el archivo .env.
VOZ_ID_POR_DEFECTO = "YKUjKbMlejgvkOZlnnvt"
# Voz de reserva incluida en todas las cuentas, por si la cuenta no deja usar la de arriba.
VOZ_RESERVA = "JBFqnCBsd6RMkjVDRZzb"
MODELO_VOZ = "eleven_multilingual_v2"


def _leer_env():
    """Lee el archivo .env del kit (si existe) sin imprimir nada de su contenido."""
    datos = {}
    if not os.path.exists(ARCHIVO_ENV):
        return datos
    with open(ARCHIVO_ENV, encoding="utf-8-sig") as f:
        for linea in f:
            linea = linea.strip()
            if not linea or linea.startswith("#") or "=" not in linea:
                continue
            k, v = linea.split("=", 1)
            k = k.strip()
            if k.startswith("export "):
                k = k[7:].strip()
            datos[k] = v.strip().strip("\"'")
    return datos


def ajuste(nombre, por_defecto=None):
    """Busca un ajuste primero en las variables de entorno y luego en el .env del kit."""
    if os.environ.get(nombre):
        return os.environ[nombre]
    return _leer_env().get(nombre) or por_defecto


def voz_id():
    return ajuste("ELEVENLABS_VOICE_ID", VOZ_ID_POR_DEFECTO)


def clave_elevenlabs():
    """Devuelve la clave sin imprimirla jamás."""
    clave = ajuste("ELEVENLABS_API_KEY")
    if not clave or "pega_aqui" in clave:
        sys.exit(
            "Falta la clave de ElevenLabs.\n"
            "Ábrela en elevenlabs.io (Developers, API Keys), copia el archivo .env.ejemplo como .env\n"
            "en la carpeta del kit y pega la clave después de ELEVENLABS_API_KEY=\n"
            "(o vuelve a correr el instalador, que te la pide)."
        )
    return clave


_FF = None


def ffmpeg():
    """Rutas de ffmpeg y ffprobe: las del sistema si están instaladas y, si no,
    las que trae el paquete static-ffmpeg (se descargan solas la primera vez)."""
    global _FF
    if _FF:
        return _FF
    ff, fp = shutil.which("ffmpeg"), shutil.which("ffprobe")
    if ff and fp:
        _FF = (ff, fp)
        return _FF
    try:
        import static_ffmpeg.run as r
        _FF = tuple(r.get_or_fetch_platform_executables_else_raise())
        return _FF
    except Exception as e:  # sin internet la primera vez, o plataforma rara
        sys.exit(
            "No encuentro ffmpeg. Vuelve a correr el instalador con internet o instala ffmpeg\n"
            "(Mac: brew install ffmpeg. Windows: winget install Gyan.FFmpeg). Detalle: " + str(e)
        )


def duracion(ruta):
    _, probe = ffmpeg()
    out = subprocess.run(
        [probe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ruta],
        capture_output=True, text=True, check=True,
    ).stdout
    return float(out.strip())


def leer_guion(ruta):
    if not os.path.exists(ruta):
        sys.exit(f"No existe el guion {ruta}. Escríbelo primero siguiendo herramientas/guion-ejemplo.json.")
    with open(ruta, encoding="utf-8") as f:
        g = json.load(f)
    if not g.get("texto_voz"):
        sys.exit("El guion no tiene 'texto_voz'.")
    if not g.get("escenas"):
        sys.exit("El guion no tiene 'escenas'.")
    return g


def carpeta_salida(ruta_guion):
    d = os.path.join(os.path.dirname(os.path.abspath(ruta_guion)), "salida")
    os.makedirs(d, exist_ok=True)
    return d
