"""Paso 4: junta animación + voz + música (baja, y aún más baja cuando habla la voz).

Uso: python herramientas/montaje.py proyecto/guion.json
Deja proyecto/salida/short.mp4 y muestra duración y resolución medidas con ffprobe.
"""
import json
import os
import subprocess
import sys

from comun import carpeta_salida, duracion, ffmpeg

salida = carpeta_salida(sys.argv[1])
FF, PROBE = ffmpeg()
final = os.path.join(salida, "short.mp4")
largo = duracion(os.path.join(salida, "video_mudo.mp4"))

filtro = (
    "[1:a]aformat=sample_rates=44100:channel_layouts=stereo,apad,asplit=2[voz][guia];"
    "[2:a]volume=0.15[mus];"
    "[mus][guia]sidechaincompress=threshold=0.03:ratio=8:attack=15:release=350[musbaja];"
    "[voz][musbaja]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]"
)
subprocess.run([FF, "-y", "-v", "error",
                "-i", os.path.join(salida, "video_mudo.mp4"),
                "-i", os.path.join(salida, "voz.mp3"),
                "-i", os.path.join(salida, "musica.wav"),
                "-filter_complex", filtro, "-map", "0:v", "-map", "[a]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{largo:.3f}",
                "-movflags", "+faststart", final], check=True)

info = json.loads(subprocess.run([PROBE, "-v", "error", "-show_entries",
                                  "format=duration:stream=codec_type,width,height",
                                  "-of", "json", final], capture_output=True, text=True).stdout)
v = next(s for s in info["streams"] if s["codec_type"] == "video")
hay_audio = any(s["codec_type"] == "audio" for s in info["streams"])
print(f"Short listo: {final}")
print(f"  {float(info['format']['duration']):.1f} s, {v['width']}x{v['height']}, audio: {'sí' if hay_audio else 'NO'}")
