"""Paso 5: saca fotogramas PNG del MP4 final para revisarlos (o para la miniatura).

Uso: python herramientas/fotogramas.py proyecto/salida/short.mp4 0.5,6,14,22,30 [carpeta_destino]
"""
import os
import subprocess
import sys

from comun import ffmpeg

video = sys.argv[1]
tiempos = [float(t) for t in sys.argv[2].split(",")]
destino = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(video)), "fotogramas")
os.makedirs(destino, exist_ok=True)
FF, _ = ffmpeg()
for t in tiempos:
    ruta = os.path.join(destino, f"fotograma_{t:05.1f}s.png")
    subprocess.run([FF, "-y", "-v", "error", "-ss", str(t), "-i", video, "-frames:v", "1", ruta], check=True)
    print(ruta)
