"""Fabrica el short completo a partir de un guion, en Mac, Windows o Linux.

Uso (con el Python del kit):
  Mac:      .venv/bin/python herramientas/hacer_short.py proyecto/guion.json
  Windows:  .venv/Scripts/python.exe herramientas/hacer_short.py proyecto/guion.json

Pasos: voz, música, animación, montaje y 5 fotogramas para revisar. Cada paso dice cuánto tardó.
"""
import os
import subprocess
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from comun import duracion  # noqa: E402

guion = sys.argv[1] if len(sys.argv) > 1 else os.path.join("proyecto", "guion.json")
entorno = dict(os.environ, PYTHONIOENCODING="utf-8")
inicio = time.time()

pasos = [("1 de 4: voz", "voz.py"), ("2 de 4: música", "musica.py"),
         ("3 de 4: animación", "render.py"), ("4 de 4: montaje", "montaje.py")]
for nombre, script in pasos:
    t0 = time.time()
    print(f"== {nombre}", flush=True)
    r = subprocess.run([sys.executable, os.path.join(AQUI, script), guion], env=entorno)
    if r.returncode != 0:
        sys.exit(f"Se detuvo en el paso {nombre}. Lee el mensaje de arriba.")
    print(f"   ({time.time() - t0:.0f} s)", flush=True)

video = os.path.join(os.path.dirname(os.path.abspath(guion)), "salida", "short.mp4")
dur = duracion(video)
tiempos = ",".join(f"{t:.1f}" for t in (0.5, dur * 0.25, dur * 0.5, dur * 0.75, dur - 0.8))
print("== Fotogramas para revisar:", flush=True)
subprocess.run([sys.executable, os.path.join(AQUI, "fotogramas.py"), video, tiempos], env=entorno, check=True)
print(f"Total: {time.time() - inicio:.0f} s")
