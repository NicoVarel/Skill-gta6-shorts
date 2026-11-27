"""Instalador del kit. Se corre una sola vez desde la carpeta del kit:

  Mac:      python3 instalar.py
  Windows:  py instalar.py

Crea el entorno .venv, instala lo necesario (Playwright, numpy, ffmpeg y el navegador
Chromium) y te pide la clave de ElevenLabs para guardarla en el archivo .env del kit.
Se puede repetir sin miedo: lo que ya está hecho no se rompe.
"""
import getpass
import os
import shutil
import subprocess
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
os.chdir(RAIZ)
WINDOWS = os.name == "nt"
VENV = os.path.join(RAIZ, ".venv")
PY = os.path.join(VENV, "Scripts", "python.exe") if WINDOWS else os.path.join(VENV, "bin", "python")


def paso(texto):
    print(f"\n== {texto}", flush=True)


def correr(cmd):
    r = subprocess.run(cmd)
    if r.returncode != 0:
        sys.exit(f"\nAlgo falló en: {' '.join(cmd)}\nMira el mensaje de arriba y la sección de problemas del LEEME.")


if sys.version_info < (3, 10):
    sys.exit(f"Necesitas Python 3.10 o más nuevo (tienes {sys.version.split()[0]}). Mira el LEEME.")
if " " in RAIZ and WINDOWS:
    print("Aviso: la ruta de la carpeta tiene espacios. Suele funcionar, pero si algo falla, muévela a una ruta sin espacios.")

paso("1 de 5: entorno de Python (.venv)")
if not os.path.exists(PY):
    correr([sys.executable, "-m", "venv", VENV])
print("listo")

paso("2 de 5: paquetes (Playwright, numpy, ffmpeg)")
correr([PY, "-m", "pip", "install", "--disable-pip-version-check", "-q", "--upgrade", "pip"])
correr([PY, "-m", "pip", "install", "--disable-pip-version-check", "-q", "-r", "requirements.txt"])
print("listo")

paso("3 de 5: navegador Chromium para grabar la animación (tarda un poco la primera vez)")
correr([PY, "-m", "playwright", "install", "chromium"])
print("listo")

paso("4 de 5: ffmpeg")
correr([PY, "-c", "import sys; sys.path.insert(0, 'herramientas'); from comun import ffmpeg; "
                  "print('ffmpeg en', ffmpeg()[0])"])

paso("5 de 5: clave de ElevenLabs")
env = os.path.join(RAIZ, ".env")
tiene = False
if os.path.exists(env):
    with open(env, encoding="utf-8-sig") as f:
        tiene = any(l.strip().startswith("ELEVENLABS_API_KEY=") and "pega_aqui" not in l and
                    len(l.split("=", 1)[1].strip()) > 10 for l in f)
if os.environ.get("ELEVENLABS_API_KEY"):
    print("Uso la variable de entorno ELEVENLABS_API_KEY.")
elif tiene:
    print("Ya hay una clave en el archivo .env.")
elif sys.stdin.isatty():
    clave = getpass.getpass("Pega tu clave de ElevenLabs y pulsa Enter (no se verá al pegar; Enter vacío para hacerlo luego): ").strip()
    if clave:
        with open(env, "w", encoding="utf-8") as f:
            f.write(f"ELEVENLABS_API_KEY={clave}\n")
        print("Clave guardada en .env (solo en tu ordenador).")
    else:
        if not os.path.exists(env):
            shutil.copy(os.path.join(RAIZ, ".env.ejemplo"), env)
        print("Sin clave por ahora. Abre el archivo .env del kit y pégala después de ELEVENLABS_API_KEY=")
else:
    print("Sin clave todavía: copia .env.ejemplo como .env y pega tu clave (mira el LEEME).")

print("\nTodo instalado. Ahora abre Claude Code en esta carpeta (escribe: claude) y pega el contenido de PROMPT.txt.")
