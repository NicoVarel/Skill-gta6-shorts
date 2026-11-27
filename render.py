"""Paso 3: anima las escenas en una página HTML y la graba fotograma a fotograma.

Uso:
  python herramientas/render.py proyecto/guion.json            -> salida/video_mudo.mp4
  python herramientas/render.py proyecto/guion.json --vista 0.5,8,20
      -> solo saca PNG de esos segundos en salida/vista/ (rápido, para revisar)

Cada escena empieza cuando la voz dice su frase "desde" (la primera empieza en 0).
Los subtítulos salen palabra a palabra con los tiempos reales de la voz.
"""
import json
import os
import pathlib
import re
import subprocess
import sys
import unicodedata

from playwright.sync_api import sync_playwright

from comun import HERRAMIENTAS, MATERIAL, carpeta_salida, duracion, ffmpeg, leer_guion

FPS = 30
guion_path = sys.argv[1]
vista = None
if "--vista" in sys.argv:
    vista = [float(x) for x in sys.argv[sys.argv.index("--vista") + 1].split(",")]

g = leer_guion(guion_path)
salida = carpeta_salida(guion_path)
al = json.load(open(os.path.join(salida, "voz.tiempos.json")))
DUR = duracion(os.path.join(salida, "voz.mp3")) + 1.2  # la pregunta final se queda un momento


def normal(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9ñ]", "", s)


# palabras con su inicio y fin
palabras, cur, s0, e0 = [], "", None, None
for c, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
    if c.isspace():
        if cur:
            palabras.append({"t": cur, "start": s0, "end": e0})
        cur, s0 = "", None
    else:
        if s0 is None:
            s0 = a
        cur += c
        e0 = b
if cur:
    palabras.append({"t": cur, "start": s0, "end": e0})
claves = [normal(w["t"]) for w in palabras]


def cuando(frase):
    """Segundo en que la voz empieza a decir esa frase."""
    p = [normal(x) for x in frase.split() if normal(x)]
    for i in range(len(claves) - len(p) + 1):
        if claves[i:i + len(p)] == p:
            return palabras[i]["start"]
    sys.exit(f"No encuentro en la voz la frase: «{frase}». Cópiala tal cual del texto_voz.")


# subtítulos: se cambian las palabras habladas por su forma escrita ("noventa millones" -> "90 millones")
cambios = sorted(((k.split(), v) for k, v in g.get("subtitulos", {}).items()), key=lambda kv: -len(kv[0]))
subs, i = [], 0
while i < len(palabras):
    for k, v in cambios:
        kn = [normal(x) for x in k]
        if claves[i:i + len(kn)] == kn:
            ultima = palabras[i + len(kn) - 1]
            cola = re.sub(r"[\wáéíóúñü]", "", ultima["t"][-1:], flags=re.I)
            # si el cambio tiene varias palabras ("3 récords"), se reparten el tiempo
            trozos = (v + cola).split()
            a, b = palabras[i]["start"], ultima["end"]
            for j, tz in enumerate(trozos):
                subs.append({"t": tz, "start": a + (b - a) * j / len(trozos), "end": a + (b - a) * (j + 1) / len(trozos)})
            i += len(kn)
            break
    else:
        subs.append(dict(palabras[i]))
        i += 1

# bloques de hasta 3 palabras (cortando en la puntuación)
bloques, actual = [], []
for w in subs:
    actual.append(w)
    if len(actual) == 3 or re.search(r"[.?!:,;]$", w["t"]) or sum(len(x["t"]) + 1 for x in actual) > 16:
        bloques.append({"start": actual[0]["start"], "words": actual})
        actual = []
if actual:
    bloques.append({"start": actual[0]["start"], "words": actual})

# escenas con su tiempo
escenas = []
for n, e in enumerate(g["escenas"]):
    e = dict(e)
    e["start"] = 0.0 if n == 0 else cuando(e["desde"])
    if "revelar" in e:
        e["revelar"] = [cuando(f) for f in e["revelar"]]
    if e.get("imagen"):
        ruta = os.path.join(MATERIAL, e["imagen"])
        if not os.path.exists(ruta):
            sys.exit(f"No existe la imagen material/{e['imagen']}")
        e["src"] = pathlib.Path(ruta).as_uri()
    escenas.append(e)
for n in range(1, len(escenas)):
    # red de seguridad: si una escena cae encima de la anterior, se corre un poco y se avisa
    if escenas[n]["start"] < escenas[n - 1]["start"] + 1.0:
        print(f"  Aviso: la escena {n + 1} ({escenas[n].get('tipo')}) caía encima de la anterior; la retraso un segundo.")
        escenas[n]["start"] = escenas[n - 1]["start"] + 1.0
for n, e in enumerate(escenas):
    e["end"] = escenas[n + 1]["start"] if n + 1 < len(escenas) else DUR

for e in escenas:
    # todo lo que se revela tiene que verse antes de que la escena termine
    if "revelar" in e:
        e["revelar"] = [min(r, e["end"] - 0.6 * (len(e["revelar"]) - i)) for i, r in enumerate(e["revelar"])]

datos = {"dur": DUR, "scenes": escenas, "chunks": bloques}
html = pathlib.Path(HERRAMIENTAS, "animacion.html").as_uri()
FF, _ = ffmpeg()

PARTES = 4  # se graba en 4 trozos a la vez para ir unas 3 veces más rápido
total = int(DUR * FPS)


def abrir(p):
    nav = p.chromium.launch()
    pg = nav.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(html)
    pg.evaluate("d => load(d)", datos)
    return nav, pg


if "--parte" in sys.argv:
    # trabajo de un solo trozo: fotogramas [ini, fin)
    k = int(sys.argv[sys.argv.index("--parte") + 1])
    ini, fin = total * k // PARTES, total * (k + 1) // PARTES
    trozo = os.path.join(salida, f"trozo_{k}.mp4")
    with sync_playwright() as p:
        nav, pg = abrir(p)
        enc = subprocess.Popen([FF, "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
                                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "fast",
                                "-r", str(FPS), trozo], stdin=subprocess.PIPE)
        for f in range(ini, fin):
            pg.evaluate(f"draw({f / FPS})")
            enc.stdin.write(pg.screenshot(type="jpeg", quality=92))
        enc.stdin.close()
        enc.wait()
        nav.close()
elif vista:
    with sync_playwright() as p:
        nav, pg = abrir(p)
        d = os.path.join(salida, "vista")
        os.makedirs(d, exist_ok=True)
        for t in vista:
            pg.evaluate(f"draw({t})")
            pg.screenshot(path=os.path.join(d, f"vista_{t:05.1f}.png"))
        nav.close()
    print(f"Vista previa en {d}")
else:
    print(f"  {total} fotogramas en {PARTES} trozos a la vez...", flush=True)
    procesos = [subprocess.Popen([sys.executable, os.path.abspath(__file__), guion_path, "--parte", str(k)])
                for k in range(PARTES)]
    if any(pr.wait() != 0 for pr in procesos):
        sys.exit("Falló uno de los trozos de la animación.")
    lista = os.path.join(salida, "trozos.txt")
    with open(lista, "w", encoding="utf-8") as f:
        for k in range(PARTES):
            f.write(f"file 'trozo_{k}.mp4'\n")
    mudo = os.path.join(salida, "video_mudo.mp4")
    subprocess.run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", mudo], check=True)
    for k in range(PARTES):
        os.remove(os.path.join(salida, f"trozo_{k}.mp4"))
    os.remove(lista)
    print(f"Animación lista: {total} fotogramas, {DUR:.1f} s.")
