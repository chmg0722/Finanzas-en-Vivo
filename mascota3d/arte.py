"""Arte final de las publicaciones: revela la foto y le pone título, logo oficial y WhatsApp.
Uso: python3 arte.py CARPETA_FOTOS CARPETA_SALIDA [escena ...]     Las fotos salen de fotos3d.py"""
import base64, concurrent.futures as cf, json, math, pathlib, subprocess, sys, tempfile
import numpy as np
from PIL import Image
AQUI = pathlib.Path(__file__).resolve().parent; W, H = 1440, 1800; M = 92; CHROME = "/opt/pw-browsers/chromium"; LG = AQUI / "logo-nuevo"
from paleta import ROJO, NEGRO

# ---------- foto: revelado ----------
def abre(f):   # la foto viene en 16 bits
    d = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", f"scale={W}:{H}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-"], capture_output=True, check=True).stdout; return np.frombuffer(d, "<u2").reshape(H, W, 3).astype(np.float32) / 65535
def gauss(a, s):   # desenfoque gaussiano separable, sin perder los 16 bits
    k = int(3 * s + .5); g = np.exp(-np.arange(-k, k + 1) ** 2 / (2 * s * s)); g = (g / g.sum()).astype(np.float32)
    for e in (0, 1):
        q = np.pad(a, [(k, k) if i == e else (0, 0) for i in range(a.ndim)], "edge"); n = a.shape[e]; a = sum(v * (q[i:i + n] if e == 0 else q[:, i:i + n]) for i, v in enumerate(g))
    return a
def borra(a, r):   # desenfoque grande: se hace en chico
    k = max(1, int(r / 3)); q = [np.asarray(Image.fromarray(gauss(np.asarray(Image.fromarray(a[..., c]).resize((W // k, H // k), Image.BOX)), r / k)).resize((W, H), Image.BICUBIC)) for c in range(a.shape[2])]; return np.stack(q, -1)
def marca(a):   # los rojos de la foto caen en el rojo oficial; la transición es larga para que el casco conserve su volumen y sus brillos
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; mx, mn = a.max(-1), a.min(-1); c = mx - mn; s = c / (mx + 1e-5); h = np.where(r >= mx - 1e-6, 60 * (g - b) / (c + 1e-5), 99.)
    k = np.clip((s - .36) / .60, 0, 1); k = k * k * (3 - 2 * k) * np.clip((11 - np.abs(h - 2)) / 4, 0, 1); f = lambda v: v * (1 - .92 * k); R = np.where(r > .72, r - (r - .72) * .45 * k, r); return np.stack([R, f(g), f(b)], -1)
def acero(a, k=.85):   # el azul de las sombras y los reflejos vuelve a gris: los neutros de la marca no son azules (un azul de verdad, como la pintura del grado 36, no se toca)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; m = np.clip((b - r) / .02, 0, 1) * np.clip((b - g + .012) / .02, 0, 1) * k * np.clip((.42 - (b - np.minimum(r, g)) / (b + 1e-5)) / .12, 0, 1); l = (a @ np.array([.30, .59, .11], np.float32))[..., None]; return a + (l - a) * m[..., None]
def tinte(a, de, a_, ancho=26, smin=.28, gris=0):   # gira un tono a otro (veranera morada a roja) y conserva la luz de cada hoja
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; mx, mn = a.max(-1), a.min(-1); c = mx - mn; q = c + 1e-5; h = np.where(mx == r, ((g - b) / q) % 6, np.where(mx == g, (b - r) / q + 2, (r - g) / q + 4)) * 60; s = c / (mx + 1e-5)
    k = np.clip((ancho - np.abs((h - de + 180) % 360 - 180)) / 9, 0, 1) * np.clip((s - smin) / .14, 0, 1); x = 1 - abs((a_ / 60) % 2 - 1); n = np.stack([mx, mn + c * x * .5, mn + c * .10], -1); return a * (1 - k[..., None]) + n * k[..., None]
def sin_lila(a, k0=.45):   # el lila del atardecer se vuelve gris y rosado suave
    mx, mn = a.max(-1), a.min(-1); c = mx - mn; q = c + 1e-5; r, g, b = a[..., 0], a[..., 1], a[..., 2]; h = np.where(mx == r, ((g - b) / q) % 6, np.where(mx == g, (b - r) / q + 2, (r - g) / q + 4)) * 60; k = k0 * np.clip((58 - np.abs(h - 292)) / 20, 0, 1) * np.clip((.55 - c / (mx + 1e-5)) / .15, 0, 1); l = (a @ np.array([.30, .59, .11], np.float32))[..., None]; return a + (l + (mx - l[..., 0])[..., None] * .35 - a) * k[..., None]
def nubes(a, cruces=((.600, .264), (.9025, .250), (.748, .365))):   # las manchas naranja del cielo se funden con el atardecer; las cruces de la iglesia no se tocan
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32); mx, mn = a.max(-1), a.min(-1); m = np.clip((mx - .70) / .10, 0, 1) * np.clip((.50 - (mx - mn) / (mx + 1e-5)) / .08, 0, 1) * np.clip((.47 - Y / H) / .10, 0, 1)
    w = np.clip((a[..., 0] - a[..., 2]) / .09 - .4, 0, 1)
    for x, y in cruces: m = m * (1 - w * np.clip((72 - np.hypot(X - x * W, Y - y * H)) / 26, 0, 1))
    m = m[..., None].astype(np.float32); l = a.mean(-1, keepdims=True); c = a - l; b = borra(np.concatenate([c * m, m], -1), 90); s = b[..., :3] / np.maximum(b[..., 3:], .04)
    t = borra(np.concatenate([l * m, m], -1), 26); q = m * (np.clip((.31 - Y / H) / .06, 0, 1))[..., None]; l = l + (t[..., :1] / np.maximum(t[..., 1:], .04) - l) * q * np.clip((m - .55) / .4, 0, 1); return l + c + (s - c) * m * .94
def tarde(a, k0=.88, cielo=(1.045, .994, .957), piso=(1.03, .998, .972)):   # paleta oficial en la foto de la iglesia: lo lila del cielo pasa a crema y el adoquín rosado a gris tibio
    Y = (np.mgrid[0:H, 0:W][0] / H).astype(np.float32); mx, mn = a.max(-1), a.min(-1); c = mx - mn; q = c + 1e-5; r, g, b = a[..., 0], a[..., 1], a[..., 2]; h = np.where(mx == r, ((g - b) / q) % 6, np.where(mx == g, (b - r) / q + 2, (r - g) / q + 4)) * 60; s = c / (mx + 1e-5)
    l = (a @ np.array([.30, .59, .11], np.float32))[..., None]; k = np.clip((h - 225) / 20, 0, 1) * np.clip((.24 - s) / .10, 0, 1) * np.clip((.66 - Y) / .04, 0, 1); o = a + (l * np.array(cielo, np.float32) - a) * (k0 * k)[..., None]
    d = np.minimum(h, 360 - h); k = np.maximum(np.clip((34 - d) / 12, 0, 1), np.clip((h - 225) / 20, 0, 1)) * np.clip((.34 - s) / .10, 0, 1) * np.clip((Y - .625) / .03, 0, 1); return o + (l * np.array(piso, np.float32) - o) * (k0 * k)[..., None]
def madera(a, tono=21, k=.72):   # la madera café rojiza no es el rojo de la marca: sus vetas se acercan a un solo tono (lo claro, como las virutas, no se toca)
    mx, mn = a.max(-1), a.min(-1); q = mx - mn; h = 60 * (a[..., 1] - a[..., 2]) / (q + 1e-5); m = k * np.clip((q / (mx + 1e-5) - .30) / .10, 0, 1) * (a[..., 0] >= mx - 1e-6) * np.clip((46 - np.abs(h - tono)) / 10, 0, 1) * np.clip((.56 - mx) / .08, 0, 1); n = np.stack([mx, mn + q * tono / 60, mn], -1); return a + (n - a) * m[..., None]
def revelado(a, contraste=.16, brillo=.10, vineta=.10, calido=0, satura=1.0, arriba=0, abajo=0, claro=False, grano=.0052, flores=False, veta=False):
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32); s = a * a * (3 - 2 * a); a = a + (s - a) * contraste   # curva suave
    if brillo: l = np.clip((a - .72) / .28, 0, 1); a = 1 - (1 - a) * (1 - brillo * np.clip(borra(l, 14) * .55 + borra(l, 60) * .9, 0, 1))   # el resplandor de un lente real
    g = a.mean(-1, keepdims=True); a = g + (a - g) * satura; a = a * np.array([1 + calido, 1, 1 - calido], np.float32)
    r = np.hypot((X / W - .5) * .9, (Y / H - .5)) / .67; a = a * (1 - vineta * np.clip(r, 0, 1.2) ** 2.6)[..., None]
    v = arriba * np.clip(1 - Y / H / .46, 0, 1) ** 1.2 + abajo * np.clip((Y / H - .76) / .16, 0, 1) ** 1.3; v = np.clip(v, 0, 1)[..., None]; a = a * (1 - v) + (np.array([.96, .96, .955], np.float32) if claro else a * .10 + .010) * v
    a = np.clip(a, 0, 1)
    if flores: a = nubes(sin_lila(tinte(a, 300, 0, 42)))
    a = tarde(marca(a)) if flores else madera(acero(a)) if veta else marca(acero(a)); a = a + (a - gauss(a, 1.1)) * .55
    n = gauss(np.random.RandomState(7).normal(0, 1, (H, W)).astype(np.float32), .55); l = a.mean(-1); return np.clip(a + (n * grano * 2.1 * (.35 + 2.6 * l * (1 - l)))[..., None], 0, 1)

# ---------- letras ----------
b64 = lambda f: base64.b64encode(pathlib.Path(f).read_bytes()).decode()
def _logo(n, w=470):
    im = Image.open(LG / f"{n}.png"); im = im.resize((w * 2, round(im.height * w * 2 / im.width)), Image.LANCZOS); f = pathlib.Path(tempfile.gettempdir()) / f"_{n}.png"; im.save(f); return b64(f)
WS = '<svg class="ws" viewBox="0 0 24 24"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 1.8a8.2 8.2 0 1 1-4.2 15.3l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 0 1 12 3.8zM8.5 7.3c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.3 0 1.4 1 2.7 1.2 2.9.1.2 2 3.1 4.900 4.200 2.400 1 2.900.8 3.400.7.500 0 1.700-.7 1.900-1.300.2-.7.2-1.200.2-1.300-.1-.2-.3-.2-.6-.4l-1.900-.9c-.3-.1-.5-.2-.7.1l-.9 1.100c-.1.2-.3.2-.6.1-.3-.1-1.200-.4-2.300-1.400-.8-.8-1.400-1.700-1.600-2-.2-.3 0-.4.1-.6l.5-.5.3-.5v-.5l-.9-2.100c-.2-.5-.4-.5-.6-.5z"/></svg>'
CSS = """@font-face{font-family:A;src:url(FUENTE);font-weight:100 900;font-stretch:62% 125%}*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1440px;height:1800px;background:transparent;overflow:hidden}body{position:relative;font-family:A;color:var(--t);font-kerning:normal;text-rendering:geometricPrecision;-webkit-font-smoothing:antialiased}
.o{--t:#fff;--s:rgba(255,255,255,.86);--b:#bb0101;--bt:#fff}.c{--t:#14161a;--s:rgba(20,22,26,.80);--b:#bb0101;--bt:#fff}.r{--t:#fff;--s:rgba(255,255,255,.90);--b:#fff;--bt:#14161a}
.t{position:absolute;left:92px;top:88px;font-weight:760;font-stretch:98%;line-height:.985;letter-spacing:-.023em;word-spacing:.055em;white-space:nowrap}
.s{position:absolute;left:96px;font-size:45px;font-weight:460;line-height:1.3;letter-spacing:-.004em;color:var(--s);white-space:nowrap}
.l{position:absolute;left:92px;bottom:86px;width:470px;display:block}
.w{position:absolute;right:92px;bottom:92px;height:86px;display:flex;align-items:center;gap:16px;font-size:50px;font-weight:700;font-stretch:94%;letter-spacing:-.004em;color:var(--t)}.w .ws{width:58px;height:58px}
.k{position:absolute;right:92px;bottom:80px;height:112px;padding:0 38px 0 32px;display:flex;align-items:center;gap:22px;background:var(--b);color:var(--bt);clip-path:polygon(18px 0,calc(100% - 18px) 0,100% 18px,100% calc(100% - 18px),calc(100% - 18px) 100%,18px 100%,0 calc(100% - 18px),0 18px)}.k .ws{width:62px;height:62px}
.k div{line-height:1}.k small{display:block;font-size:27px;font-weight:560;letter-spacing:.002em;margin-bottom:9px}.k b{display:block;font-size:52px;font-weight:760;font-stretch:94%;letter-spacing:-.006em}.r .k .ws{color:#bb0101}
.n{position:absolute;font-weight:640;font-size:42px;line-height:1.08;letter-spacing:-.008em;white-space:nowrap}.n small.h{margin-left:7px}.n small{display:block;font-size:33px;font-weight:470;color:var(--s);letter-spacing:0;margin-top:6px}.g{font-weight:780;font-stretch:92%;letter-spacing:-.03em;line-height:.8;display:block}
svg.x{position:absolute;inset:0;width:1440px;height:1800px;overflow:visible}""".replace("FUENTE", "data:font/ttf;base64," + b64(AQUI / "fuentes/Archivo.ttf"))
EMP = {}
def html(p, pt):
    te = p["tema"]; lo = p.get("logo", te); L = EMP.setdefault(lo, _logo(dict(o="logo-fondo-oscuro", c="logo-fondo-claro", r="logo-blanco")[lo])); d = p.get("pie", "ws")
    q = f'<div class="t" style="font-size:{p["tam"]}px;{p.get("en","")}">{p["titulo"]}</div>'
    if p.get("sub"): q += f'<div class="s" style="{p["donde"]}">{p["sub"]}</div>'
    q += p["extra"](pt) if p.get("extra") else ""; q += f'<img class="l" src="data:image/png;base64,{L}">'
    if d == "vende": q += f'<div class="k">{WS}<div><small>Cotice por WhatsApp</small><b>8370-4751</b></div></div>'
    elif d == "ws": q += f'<div class="w">{WS}<span>8370-4751</span></div>'
    return f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><body class="{te}">{q}</body>'
def letras(p, pt, nom):
    with tempfile.TemporaryDirectory() as T:
        T = pathlib.Path(T); (T / "a.html").write_text(html(p, pt)); subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={T/'u'}", "--force-device-scale-factor=1", "--default-background-color=00000000", f"--window-size={W},{H}", f"--screenshot={T/'a.png'}", (T / "a.html").as_uri()], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL); return np.asarray(Image.open(T / "a.png").convert("RGBA")).astype(np.float32) / 255

# ---------- anotaciones sobre la foto ----------
X = lambda p: (p[0] * W, p[1] * H)
hexa = lambda x, y, r, f: f'<polygon points="{" ".join(f"{x+r*math.cos(math.pi/3*i+math.pi/6):.1f},{y+r*math.sin(math.pi/3*i+math.pi/6):.1f}" for i in range(6))}" fill="{f}"/>'
def linea(P, w=2.6, c="var(--t)", o=.9): return f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in P)}" fill="none" stroke="{c}" stroke-width="{w}" opacity="{o}"/>'
def cinco(pt):   # los cinco datos, sobre el propio tornillo
    q = '<svg class="x">'; t = ""
    def num(n, x, y, tx, lado="d"):
        nonlocal q, t
        q += hexa(x, y, 33, "#fff") + f'<text x="{x}" y="{y+13}" text-anchor="middle" font-family="A" font-size="37" font-weight="800" fill="{ROJO}">{n}</text>'; t += f'<div class="n" style="{"left:%dpx" % (x+48) if lado=="d" else "right:%dpx" % (W-x+48)};top:{y-23}px">{tx}</div>'
    a, b = X(pt["diametro_i"]), X(pt["diametro_d"]); la, lb = X(pt["largo_a"]), X(pt["largo_b"]); g = X(pt["grado"]); c = X(pt["cantidad"]); r = X(pt["rosca"]); y = la[1] - 40; x = la[0] - 62
    q += linea([(a[0], y + 16), (a[0], y - 16)]) + linea([(b[0], y + 16), (b[0], y - 16)]) + linea([(a[0], y), (b[0], y)]) + linea([((a[0] + b[0]) / 2, y), ((a[0] + b[0]) / 2, y - 34)]); num(1, (a[0] + b[0]) / 2, y - 66, "Diámetro")
    q += linea([(x - 16, la[1]), (x + 16, la[1])]) + linea([(x - 16, lb[1]), (x + 16, lb[1])]) + linea([(x, la[1]), (x, lb[1])]); q += hexa(x, (la[1] + lb[1]) / 2 + 60, 33, "#fff") + f'<text x="{x}" y="{(la[1]+lb[1])/2+73}" text-anchor="middle" font-family="A" font-size="37" font-weight="800" fill="{ROJO}">3</text>'; t += f'<div class="n" style="right:{W-x+48}px;top:{(la[1]+lb[1])/2+37}px">Largo</div>'
    q += linea([(r[0] + 14, r[1]), (r[0] + 62, r[1])]); num(2, r[0] + 95, r[1], "Rosca")
    q += linea([(g[0] + 78, g[1] + 6), (g[0] + 190, g[1] + 6)]); num(4, g[0] + 223, g[1] + 6, "Grado"); num(5, c[0] + 14, (a[1] * 0 + y - 66), "Cantidad"); q += linea([(c[0] + 14, y - 34), (c[0] + 14, y + 16)])
    return q + "</svg>" + t
def colores(pt):   # F1554: el color de la punta
    return "".join(f'<div class="n" style="left:{X(pt["p%d"%i])[0]-150}px;width:300px;text-align:center;top:{X(pt["p%d"%i])[1]-122}px"><span class="g" style="font-size:100px">{g}</span></div>' for i, g in enumerate((36, 55, 105)))
def hilos(pt):   # 13 contra 20
    y1, y2 = pt["unc"][1] * H, pt["unf"][1] * H
    return f'<div class="n" style="left:900px;top:{y1-250}px"><span class="g" style="font-size:190px">13</span><small class="h" style="margin-top:22px;font-size:40px">hilos por pulgada</small></div><div class="n" style="right:900px;text-align:right;top:{y2-250}px"><span class="g" style="font-size:190px">20</span><small style="margin-top:22px;font-size:40px">hilos por pulgada</small></div>'
def sincon(pt): return "".join(f'<div class="n" style="left:{X(pt[k])[0]-200}px;width:400px;text-align:center;top:1392px;font-size:46px">{t}</div>' for k, t in (("sin", "Sin arandela"), ("con", "Con arandela")))

# ---------- las 19 piezas ----------
V = "vende"; N = "no"; B = lambda y: f"top:{y}px"
P = dict(
 ano_nuevo=dict(a="01-01-ano-nuevo", tema="o", tam=120, titulo="Que este año<br>arranque con chispa.", pie=N, rev=dict(brillo=.30, vineta=.05, abajo=.45)),
 institucional=dict(a="01-06-resolvemos-proyectos", tema="c", tam=112, titulo="Todo lo grande empieza<br>con un tornillo.", pie=V, rev=dict(contraste=.20, brillo=.04)),
 como_pedir=dict(a="01-08-como-pedir", tema="r", tam=144, titulo="Pida su tornillo<br>con 5 datos.", extra=cinco, rev=dict(contraste=.20, arriba=.25, abajo=.25)),
 palmares=dict(a="01-15-palmares", tema="o", tam=158, titulo="¡Arrancó<br>Palmares!", pie=N, rev=dict(brillo=.16, satura=1.06, abajo=.70)),
 varilla=dict(a="01-22-varilla-roscada", tema="c", tam=150, titulo="Varilla roscada<br>a su medida.", pie=V, rev=dict(contraste=.24, brillo=.04)),
 anclajes=dict(a="01-29-anclajes", tema="o", tam=150, titulo="El color dice<br>el grado.", sub="Pernos de anclaje ASTM F1554", donde=B(404), extra=colores, rev=dict(abajo=.97)),
 pregunte=dict(a="02-03-pregunte", tema="r", tam=150, titulo="¿No sabe<br>cuál lleva?", pie=V, rev=dict(contraste=.18, brillo=.05)),
 ocho=dict(a="02-05-que-significa-8.8", tema="o", tam=156, titulo="¿Qué significa<br>ese 8.8?", rev=dict(contraste=.18, abajo=.3)),
 platinas=dict(a="02-12-platinas", tema="c", tam=168, titulo="Del plano<br>al acero.", sub="Platinas a la medida, de 3 a 25 mm.", donde=B(446), pie=V, rev=dict(contraste=.22, brillo=.03)),
 corazon=dict(a="02-14-amor-y-amistad", tema="r", tam=150, titulo="Hechos el uno<br>para el otro.", sub="Feliz día del amor y la amistad.", donde=B(410), pie=N, rev=dict(contraste=.20, brillo=.05, satura=1.05)),
 estructurales=dict(a="02-19-estructurales", tema="o", tam=168, titulo="A325 y A490.<br>En stock.", pie=V, rev=dict(contraste=.18, arriba=.90, abajo=.55)),
 fabricacion=dict(a="02-24-fabricacion", tema="o", tam=142, titulo="¿No lo encuentra?<br>Se lo fabricamos.", pie=V, rev=dict(contraste=.18, abajo=.25)),
 regreso=dict(a="02-26-regreso-a-clases", tema="o", logo="c", tam=158, titulo="¡De vuelta<br>a clases!", pie=N, rev=dict(contraste=.18, satura=1.05, arriba=.20)),
 ingenieria=dict(a="03-04-ingenieria", tema="o", tam=150, titulo="De la idea<br>a la obra.", sub="Feliz Día Mundial de la Ingeniería.", donde=B(404), pie=N, rev=dict(brillo=.24, abajo=.35)),
 mujer=dict(a="03-08-dia-de-la-mujer", tema="r", tam=138, titulo="Ellas también<br>construyen el país.", sub="8 de marzo, Día de la Mujer.", donde=B(388), pie=N, rev=dict(contraste=.20, arriba=.18, abajo=.18)),
 arandela_=dict(a="03-12-arandela", tema="o", tam=152, titulo="¿Con arandela<br>o sin ella?", extra=sincon, rev=dict(contraste=.18, abajo=.60)),
 carpinteros=dict(a="03-19-san-jose", tema="o", tam=152, titulo="¡Feliz día,<br>carpinteros!", pie=N, rev=dict(contraste=.18, brillo=.08, abajo=.25, veta=True)),
 semana_santa=dict(a="03-24-semana-santa", tema="c", tam=140, titulo="Bendecida<br>Semana Santa.", pie=N, rev=dict(contraste=.14, brillo=.08, vineta=.05, flores=True)),
 rosca_gruesa_fina=dict(a="03-31-unc-y-unf", tema="c", tam=142, titulo="¿Rosca gruesa<br>o rosca fina?", sub="En un tornillo de 1/2 pulgada.", donde=B(394), extra=hilos, rev=dict(contraste=.22, brillo=.04)))
def pieza(n, fotos, sale):
    p = P[n]; j = pathlib.Path(fotos) / f"{n}.json"; pt = json.loads(j.read_text()) if j.exists() else {}; r = dict(p.get("rev", {})); a = revelado(abre(pathlib.Path(fotos) / f"{n}.png"), **r); l = letras(p, pt, n); al = l[..., 3:]; a = a * (1 - al) + l[..., :3] * al
    f = pathlib.Path(sale) / f"2027-{p['a']}.jpg"; Image.fromarray((a * 255 + .5).astype("uint8")).save(f, quality=95, subsampling=0, optimize=True); return f.name
if __name__ == "__main__":
    fo, sa = sys.argv[1:3]; pathlib.Path(sa).mkdir(parents=True, exist_ok=True); Q = sys.argv[3:] or list(P); [_logo(x) for x in ("logo-fondo-oscuro", "logo-fondo-claro", "logo-blanco")]
    with cf.ThreadPoolExecutor(3) as ex: print(*ex.map(lambda n: pieza(n, fo, sa), Q), sep="\n")
