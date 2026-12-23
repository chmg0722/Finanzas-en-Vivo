#!/usr/bin/env python3
"""Convierte un guion JSON en un video vertical con voz y subtítulos.

Uso: python3 herramientas/crear_video.py tematicas/<tema>/guiones/<guion>.json

La voz se guarda por escena en recursos/voz: si cambia una frase, solo esa se
vuelve a generar. En "voz", [hablado|mostrado] separa lo que se dice de lo que
sale en los subtítulos. Los colores de cada temática van en su estilo.json.
"""
import base64, hashlib, json, os, re, subprocess, sys, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, PAUSA = 1080, 1920, 30, 0.3
FONDO, FONDO2, CREMA, TINTA = "#0F3B33", "#14493F", "#F8F1E1", "#12312B"
AMARILLO, ROJO, GRIS = "#FFC933", "#E8472F", "#8A9A8F"
MAYUSCULAS = False
BAJAR = 0  # desplaza las escenas cuando hay título fijo
LETRAS = "/usr/share/fonts/opentype/inter/"


def letra(t, peso="ExtraBold", _c={}):
    t = int(t)
    if (t, peso) not in _c:
        _c[t, peso] = ImageFont.truetype(f"{LETRAS}Inter-{peso}.otf", t)
    return _c[t, peso]


def ajustar(texto, t, ancho):
    while letra(t).getlength(texto) > ancho:
        t -= 4
    return letra(t)


def suave(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def generar_voz(texto, voz, carpeta):
    modelo = "eleven_multilingual_v2"
    clave = hashlib.sha256(f"{modelo}|{voz}|{texto}".encode()).hexdigest()[:16]
    mp3, tiempos = carpeta / f"{clave}.mp3", carpeta / f"{clave}.json"
    if not (mp3.exists() and tiempos.exists()):
        req = urllib.request.Request(
            f"https://api.elevenlabs.io/v1/text-to-speech/{voz}/with-timestamps?output_format=mp3_44100_128",
            data=json.dumps({"text": texto, "model_id": modelo}).encode(),
            headers={"content-type": "application/json",
                     "xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "proxy")})
        r = json.load(urllib.request.urlopen(req, timeout=120))
        mp3.write_bytes(base64.b64decode(r["audio_base64"]))
        tiempos.write_text(json.dumps(r["alignment"], ensure_ascii=False))
        print(f"voz nueva: {len(texto)} caracteres")
    return mp3, json.loads(tiempos.read_text())


def palabras(marcado, al, mayusculas):
    """Lista de (texto mostrado, inicio, fin, cierra frase) según los tiempos por carácter."""
    ini, fin = al["character_start_times_seconds"], al["character_end_times_seconds"]
    salida, pos = [], 0
    for m in re.finditer(r"\[([^|\]]+)\|([^\]]+)\]([^\s\[]*)|\S+", marcado):
        hablado = m[1] + m[3] if m[1] else m[0]
        mostrado = m[2] + m[3] if m[1] else m[0]
        mostrado = mostrado.upper() if mayusculas else mostrado
        salida.append((mostrado.strip(".,;:"), ini[pos], fin[pos + len(hablado) - 1],
                       hablado[-1] in ".,;:?!"))
        pos += len(hablado) + 1
    return salida


def agrupar(ps):
    grupos, g = [], []
    for p in ps:
        if g and (g[-1][3] or len(g) == 3 or len(" ".join(x[0] for x in g + [p])) > 20):
            grupos.append(g); g = []
        g.append(p)
    return grupos + [g]


def pildora(d, y, texto, fondo, color, t=58):
    f = ajustar(texto, t, 840)
    a = f.getlength(texto) / 2 + 44
    d.rounded_rectangle((W/2 - a, y - 58, W/2 + a, y + 58), 26, fill=fondo)
    d.text((W/2, y), texto, font=f, fill=color, anchor="mm")


def dibujar(d, e, t, dur):
    s = suave(t / 0.35)
    dy = (1 - s) * 90 + BAJAR
    tarde = t > min(dur * 0.45, 1.6)
    if e["tipo"] == "texto":
        t0 = min(ajustar(l, 170, 940).size for l in e["lineas"])
        y = 760 - (len(e["lineas"]) - 1) * t0 * 0.56
        for i, l in enumerate(e["lineas"]):
            d.text((W/2, y + i * t0 * 1.12 + dy), l, font=letra(t0),
                   fill=AMARILLO if i and i == len(e["lineas"]) - 1 else CREMA, anchor="mm")
        if tarde:
            pildora(d, 1050 + BAJAR, e["resalte"], AMARILLO, TINTA)
    elif e["tipo"] == "recibo":
        x0, x1, y0 = 120, 960, 430 + dy
        d.rounded_rectangle((x0, y0, x1, y0 + 720), 30, fill=CREMA)
        d.text((x0 + 50, y0 + 75), e["titulo"], font=letra(52), fill=TINTA, anchor="lm")
        d.line((x0 + 50, y0 + 135, x1 - 50, y0 + 135), fill=TINTA, width=4)
        for i, f in enumerate(e["filas"]):
            y = y0 + 205 + i * 95
            d.text((x0 + 50, y), f, font=letra(42, "SemiBold"), fill=TINTA, anchor="lm")
            d.rounded_rectangle((x1 - 190, y - 14, x1 - 50, y + 14), 8, fill="#D8D3C2")
        y = y0 + 580
        d.rounded_rectangle((x0 + 25, y - 85, x1 - 25, y + 85), 22, fill=AMARILLO if tarde else "#ECE5D2")
        d.rounded_rectangle((x0 + 50, y - 32, x0 + 114, y + 32), 12, fill=TINTA)
        d.line((x0 + 65, y, x0 + 78, y + 15, x0 + 100, y - 15), fill=CREMA, width=9, joint="curve")
        d.text((x0 + 140, y), e["extra"], font=letra(46), fill=TINTA, anchor="lm")
        d.text((x1 - 50, y), e["monto"], font=letra(54), fill=TINTA, anchor="rm")
    elif e["tipo"] == "numero":
        v = f'{round(e["valor"] * suave(t / 1.1)):,}'.replace(",", ".")
        final = e["prefijo"] + f'{e["valor"]:,}'.replace(",", ".")
        d.text((W/2, 560 + dy), e["arriba"], font=ajustar(e["arriba"], 80, 900), fill=CREMA, anchor="mm")
        d.text((W/2, 780 + dy), e["prefijo"] + v, font=ajustar(final, 250, 940), fill=AMARILLO, anchor="mm")
        if tarde:
            pildora(d, 1050 + BAJAR, e["abajo"], CREMA, TINTA)
    elif e["tipo"] == "calendario":
        c = ROJO if e.get("alerta") else AMARILLO
        y0 = 400 + dy
        d.rounded_rectangle((270, y0, 810, y0 + 530), 40, fill=CREMA)
        d.rounded_rectangle((270, y0, 810, y0 + 140), 40, fill=c, corners=(True, True, False, False))
        d.text((W/2, y0 + 70), e["mes"], font=letra(68), fill=CREMA if e.get("alerta") else TINTA, anchor="mm")
        d.text((W/2, y0 + 335), e["dia"], font=letra(300), fill=TINTA, anchor="mm")
        if tarde:
            pildora(d, 1050 + BAJAR, e["abajo"], c, CREMA if e.get("alerta") else TINTA)
    elif e["tipo"] == "marcador":
        # partidos: [[equipo, goles, equipo, goles], ...]; aparecen uno tras otro
        n = len(e["partidos"])
        for i, (eq1, g1, eq2, g2) in enumerate(e["partidos"]):
            s = suave((t - i * dur * 0.45) / 0.35)
            if s <= 0:
                continue
            y0 = 725 - n * 165 + i * 330 + (1 - s) * 90 + BAJAR
            d.rounded_rectangle((110, y0, 970, y0 + 290), 30, fill=CREMA)
            for j, (eq, g, gana) in enumerate(((eq1, g1, g1 > g2), (eq2, g2, g2 > g1))):
                y = y0 + 80 + j * 130
                d.text((160, y), eq, font=letra(62, "ExtraBold" if gana else "SemiBold"), fill=TINTA, anchor="lm")
                d.rounded_rectangle((800, y - 56, 930, y + 56), 20, fill=ROJO if gana else "#D8D3C2")
                d.text((865, y), str(g), font=letra(84), fill="white" if gana else TINTA, anchor="mm")
        if e.get("abajo") and tarde:
            pildora(d, 1050 + BAJAR, e["abajo"], AMARILLO, TINTA)
    else:
        raise ValueError(f'tipo de escena desconocido: {e["tipo"]}')


def subtitulos(d, grupos, t):
    visibles = [g for g in grupos if g[0][1] <= t + 0.05]
    g = visibles[-1] if visibles else grupos[0]
    texto = " ".join(p[0] for p in g)
    f = ajustar(texto, 84, 920)
    x = W/2 - f.getlength(texto) / 2
    activa = max([i for i, p in enumerate(g) if p[1] <= t + 0.05], default=0)
    for i, p in enumerate(g):
        d.text((x, 1330 + BAJAR), p[0], font=f, fill=AMARILLO if i == activa else "white",
               anchor="lm", stroke_width=8, stroke_fill=TINTA)
        x += f.getlength(p[0] + " ")


def main(ruta):
    ruta = Path(ruta).resolve()
    guion, tema = json.loads(ruta.read_text()), ruta.parent.parent
    voces, salida = tema / "recursos" / "voz", tema / "videos" / f"{ruta.stem}.mp4"
    estilo = tema / "estilo.json"
    if estilo.exists():
        globals().update(json.loads(estilo.read_text()))
    titulo = guion.get("titulo", [])
    if titulo:
        globals()["BAJAR"] = 130
    voces.mkdir(parents=True, exist_ok=True)
    salida.parent.mkdir(exist_ok=True)

    base = Image.new("RGB", (W, H), FONDO)
    b = ImageDraw.Draw(base)
    for i in range(-H, W, 240):
        b.polygon([(i, H), (i + 120, H), (i + 120 + H, 0), (i + H, 0)], fill=FONDO2)

    escenas = []
    for e in guion["escenas"]:
        hablado = re.sub(r"\[([^|\]]+)\|[^\]]+\]", r"\1", e["voz"])
        mp3, al = generar_voz(hablado, guion["voz"], voces)
        cuadros = round((al["character_end_times_seconds"][-1] + PAUSA) * FPS)
        escenas.append((e, mp3, agrupar(palabras(e["voz"], al, MAYUSCULAS)), cuadros))
    total = sum(x[3] for x in escenas)

    entradas, filtro = [], ""
    for i, (_, mp3, _, n) in enumerate(escenas):
        entradas += ["-i", str(mp3)]
        filtro += f"[{i+1}:a]aresample=44100,apad,atrim=0:{n/FPS:.4f}[a{i}];"
    filtro += "".join(f"[a{i}]" for i in range(len(escenas)))
    filtro += f"concat=n={len(escenas)}:v=0:a=1,loudnorm=I=-14:TP=-1.5,aresample=44100[a]"
    ff = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", *entradas, "-filter_complex", filtro, "-map", "0:v", "-map", "[a]",
         "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
         "-movflags", "+faststart", str(salida)], stdin=subprocess.PIPE)
    hecho = 0
    for e, _, grupos, n in escenas:
        for k in range(n):
            im = base.copy()
            d = ImageDraw.Draw(im)
            pildora(d, 170 if titulo else 270, guion["etiqueta"], ROJO, CREMA, 46)
            for i, l in enumerate(titulo):
                d.text((W/2, 305 + i * 112), l, font=ajustar(l, 108, 940), anchor="mm",
                       fill=AMARILLO if i else "white", stroke_width=8, stroke_fill=TINTA)
            dibujar(d, e, k / FPS, n / FPS)
            subtitulos(d, grupos, k / FPS)
            d.rectangle((0, 0, W * (hecho + 1) / total, 14), fill=AMARILLO)
            ff.stdin.write(im.tobytes())
            hecho += 1
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg falló")
    print(f"{salida} ({total / FPS:.1f} s)")


if __name__ == "__main__":
    main(sys.argv[1])
