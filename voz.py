"""Paso 1: voz con ElevenLabs y tiempos de cada letra (para subtítulos palabra a palabra).

Uso: python herramientas/voz.py proyecto/guion.json

Si el texto no cambió desde la última vez, NO vuelve a pagar: reutiliza la voz.
Después iguala el ritmo: parte la voz por frases, ajusta la velocidad de cada
una para que suenen parejas y deja pausas cortas y controladas.
"""
import base64
import hashlib
import json
import os
import ssl
import statistics
import subprocess
import sys
import urllib.error
import urllib.request

from comun import MODELO_VOZ, VOZ_RESERVA, carpeta_salida, clave_elevenlabs, ffmpeg, leer_guion, voz_id

guion_path = sys.argv[1]
g = leer_guion(guion_path)
salida = carpeta_salida(guion_path)
texto = g["texto_voz"].strip()
huella = hashlib.sha1(texto.encode()).hexdigest()

crudo_mp3 = os.path.join(salida, "voz.cruda.mp3")
crudo_al = os.path.join(salida, "voz.cruda.tiempos.json")
marca = os.path.join(salida, "voz.huella")
gasto = os.path.join(salida, "gasto.txt")

if os.path.exists(marca) and open(marca, encoding='utf-8').read() == huella and os.path.exists(crudo_mp3):
    print("Voz: el texto no cambió, reutilizo la que ya está (0 caracteres gastados).")
else:
    cuerpo = json.dumps({
        "text": texto,
        "model_id": MODELO_VOZ,
        "language_code": "es",
        "voice_settings": {"stability": 0.38, "similarity_boost": 0.8, "style": 0.35,
                           "use_speaker_boost": True, "speed": 1.0},
    }).encode()

    def pedir(id_voz):
        req = urllib.request.Request(
            f"https://api.elevenlabs.io/v1/text-to-speech/{id_voz}/with-timestamps?output_format=mp3_44100_128",
            data=cuerpo,
            headers={"xi-api-key": clave_elevenlabs(), "Content-Type": "application/json"},
        )
        try:
            import certifi
            ctx = ssl.create_default_context(cafile=certifi.where())
        except ImportError:
            ctx = None
        return json.load(urllib.request.urlopen(req, timeout=120, context=ctx))

    id_voz = voz_id()
    try:
        r = pedir(id_voz)
    except urllib.error.HTTPError as e:
        detalle = e.read().decode("utf-8", "replace")[:400]
        if e.code == 401:
            sys.exit("ElevenLabs no acepta la clave (401). Revisa que la copiaste entera en el .env "
                     "y que la clave tiene permiso de Text to Speech.")
        if e.code in (402, 403, 404) and id_voz != VOZ_RESERVA and "quota" not in detalle.lower():
            print(f"  Aviso: tu cuenta no deja usar la voz {id_voz} ({e.code}). "
                  "Pruebo con una voz de reserva incluida en todas las cuentas.")
            try:
                r = pedir(VOZ_RESERVA)
            except urllib.error.HTTPError as e2:
                sys.exit(f"ElevenLabs respondió {e2.code}: {e2.read().decode('utf-8', 'replace')[:400]}")
        elif "quota" in detalle.lower():
            sys.exit("Te quedaste sin caracteres este mes en ElevenLabs. Espera al mes siguiente o sube de plan.")
        else:
            sys.exit(f"ElevenLabs respondió {e.code}: {detalle}")
    except urllib.error.URLError as e:
        sys.exit(f"No pude conectar con ElevenLabs. ¿Tienes internet? Detalle: {e.reason}")
    open(crudo_mp3, "wb").write(base64.b64decode(r["audio_base64"]))
    json.dump(r["alignment"], open(crudo_al, "w"))
    open(marca, "w", encoding="utf-8").write(huella)
    with open(gasto, "a", encoding="utf-8") as f:
        f.write(f"voz: {len(texto)} caracteres de ElevenLabs\n")
    print(f"Voz generada: {len(texto)} caracteres de ElevenLabs.")

# ---------- ritmo parejo ----------
FF, _ = ffmpeg()
PAUSA = {".": 0.16, "?": 0.16, "!": 0.16, ":": 0.10, ",": 0.07, ";": 0.10}
al = json.load(open(crudo_al))
ch, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]

palabras, cur = [], None
for c, a, b in zip(ch, st, en):
    if c.isspace():
        if cur:
            palabras.append(cur)
            cur = None
    elif cur is None:
        cur = [c, a, b]
    else:
        cur[0] += c
        cur[2] = b
if cur:
    palabras.append(cur)

frases, actual = [], []
for w in palabras:
    actual.append(w)
    if w[0][-1] in PAUSA:
        frases.append(actual)
        actual = []
if actual:
    frases.append(actual)

tramos = []
for i, p in enumerate(frases):
    a, b = p[0][1] - 0.03, p[-1][2] + 0.05
    if i > 0:
        a = max(a, (frases[i - 1][-1][2] + p[0][1]) / 2)
    if i < len(frases) - 1:
        b = min(b, (p[-1][2] + frases[i + 1][0][1]) / 2)
    a = max(0, a)
    letras = sum(len(x[0]) for x in p)
    tramos.append((a, b, letras / max(0.2, p[-1][2] - p[0][1])))

objetivo = 0.9 * statistics.median(r for _, _, r in tramos)
factores = [min(1.12, max(0.84, objetivo / r)) for _, _, r in tramos]

filtros, etiquetas, mapa, pos = [], [], [], 0.0
for i, ((a, b, _), f) in enumerate(zip(tramos, factores)):
    filtros.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,atempo={f:.4f},"
                   f"aformat=sample_rates=44100:channel_layouts=mono[p{i}]")
    etiquetas.append(f"[p{i}]")
    mapa.append((a, b, pos, f))
    pos += (b - a) / f
    if i < len(tramos) - 1:
        pausa = PAUSA.get(frases[i][-1][0][-1], 0.1)
        filtros.append(f"aevalsrc=0:d={pausa}:s=44100:c=mono[g{i}]")
        etiquetas.append(f"[g{i}]")
        pos += pausa
fc = ";".join(filtros) + ";" + "".join(etiquetas) + f"concat=n={len(etiquetas)}:v=0:a=1[o]"
subprocess.run([FF, "-y", "-v", "error", "-i", crudo_mp3, "-filter_complex", fc,
                "-map", "[o]", "-b:a", "160k", os.path.join(salida, "voz.mp3")], check=True)


def nuevo_tiempo(t):
    for a, b, o, f in mapa:
        if a <= t <= b:
            return o + (t - a) / f
    ultimo = 0
    for a, b, o, f in mapa:
        if t > b:
            ultimo = o + (b - a) / f
    return ultimo


al["character_start_times_seconds"] = [nuevo_tiempo(t) for t in st]
al["character_end_times_seconds"] = [nuevo_tiempo(t) for t in en]
json.dump(al, open(os.path.join(salida, "voz.tiempos.json"), "w"))
print(f"Voz lista: {pos:.1f} s, {len(palabras)} palabras, {len(palabras) / pos:.2f} palabras por segundo.")
