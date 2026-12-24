"""Foto de perfil, portadas y la hoja que las compara. Uso: python3 perfil.py CARPETA_FOTOS CARPETA_SALIDA
Las fotos salen de fotos3d.py: facebook, youtube y linkedin son la escena portada con RED="", youtube y linkedin; además portada_bichito y retrato."""
import pathlib, subprocess, sys, tempfile
import numpy as np
from PIL import Image
import arte
from arte import AQUI, CHROME, LG, WS, acero, b64, gauss, marca
from paleta import CLARO, ROJO, rgb
def foto(f, w, h, grano=0):
    d = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", f"scale={w}:{h}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-"], capture_output=True, check=True).stdout; a = np.frombuffer(d, "<u2").reshape(h, w, 3).astype(np.float32) / 65535
    s = a * a * (3 - 2 * a); a = marca(acero(a + (s - a) * .16)); a = a + (a - gauss(a, 1.0)) * .5; return np.clip(a + np.random.RandomState(7).normal(0, grano, (h, w, 1)).astype(np.float32) if grano else a, 0, 1)   # un grano mínimo evita franjas en el fondo liso
def capa(cuerpo, css, w, h, k=1):   # letras con fondo transparente
    with tempfile.TemporaryDirectory() as T:
        T = pathlib.Path(T); (T / "a.html").write_text(f'<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:A;src:url(data:font/ttf;base64,{b64(AQUI/"fuentes/Archivo.ttf")});font-weight:100 900;font-stretch:62% 125%}}*{{box-sizing:border-box;margin:0;padding:0}}html,body{{width:{w}px;height:{h}px;background:transparent;overflow:hidden}}body{{position:relative;font-family:A;text-rendering:geometricPrecision;-webkit-font-smoothing:antialiased}}{css}</style>{cuerpo}'); subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={T/'u'}", f"--force-device-scale-factor={k}", "--default-background-color=00000000", f"--window-size={w},{h}", f"--screenshot={T/'a.png'}", (T / "a.html").as_uri()], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL); return np.asarray(Image.open(T / "a.png").convert("RGBA")).astype(np.float32) / 255
pega = lambda a, l: a * (1 - l[..., 3:]) + l[..., :3] * l[..., 3:]
guarda = lambda a, f: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype("uint8")).save(f, **(dict(quality=96, subsampling=0, optimize=True) if f.suffix == ".jpg" else {}))
def perfil(sale, n=2048):   # MG blanco sobre el rojo oficial; el emblema va en vector y sale nítido a cualquier tamaño
    v = (LG / "emblema-mg.svg").read_text(); a, h = map(float, v.split('viewBox="0 0 ')[1].split('"')[0].split()); w = round(n * .6); h = round(h * w / a)
    l = capa(v.replace("<svg ", '<svg class="m" ').replace(ROJO.upper(), "#fff"), f".m{{position:absolute;left:{(n - w) // 2}px;top:{round(n * .53 - h / 2)}px;width:{w}px;height:{h}px}}", n, n)
    guarda(pega(np.full((n, n, 3), rgb(ROJO), np.float32) / 255, l), sale / "PERFIL-todas-las-redes.png")
# por red: ancho y alto de diseño (el archivo sale al doble), dónde empieza el texto, ancho del logo, letra, separación y si lleva el WhatsApp
REDES = dict(facebook=("PORTADA-facebook-y-whatsapp.jpg", 1920, 1080, 284, 212, 336, 72, 32, "Todo lo grande<br>empieza con<br>un tornillo.", True), youtube=("PORTADA-youtube.jpg", 1280, 720, 322, 269, 170, 44.5, 17, "Todo lo grande<br>empieza con<br>un tornillo.", False), linkedin=("PORTADA-linkedin.jpg", 2100, 350, 546, 52, 300, 77, 31, "Todo lo grande empieza<br>con un tornillo.", False))
def portada(f3, sale, W, H, x, y, wl, t, sep, titulo, ws, k=2):
    e = t / 70; css = f""".b{{position:absolute;left:{x}px;top:{y}px;color:#14161a}}.b img{{display:block;width:{wl}px}}h1{{font-size:{t}px;font-weight:770;font-stretch:97%;line-height:.985;letter-spacing:-.024em;word-spacing:.05em;margin:{sep}px 0 0 {-2 * e}px;white-space:nowrap}}
.k{{zoom:{e};display:flex;align-items:center;gap:20px;margin-top:36px}}.k div{{height:72px;padding:0 26px 0 20px;display:flex;align-items:center;gap:13px;background:#bb0101;color:#fff;font-size:38px;font-weight:740;font-stretch:94%;letter-spacing:-.006em;clip-path:polygon(12px 0,calc(100% - 12px) 0,100% 12px,100% calc(100% - 12px),calc(100% - 12px) 100%,12px 100%,0 calc(100% - 12px),0 12px)}}.ws{{width:42px;height:42px}}.k span{{font-size:25px;font-weight:540;line-height:1.16;color:rgba(20,22,26,.86)}}"""
    im = Image.open(LG / "logo-fondo-claro.png"); im = im.resize((wl * k, round(im.height * wl * k / im.width)), Image.LANCZOS); f = pathlib.Path(tempfile.gettempdir()) / "_lp.png"; im.save(f)
    pie = f'<div class="k"><div>{WS}8370-4751</div><span>Envíos a todo<br>Costa Rica</span></div>' if ws else ""
    l = capa(f'<div class="b"><img src="data:image/png;base64,{b64(f)}"><h1>{titulo}</h1>{pie}</div>', css, W, H, k); guarda(pega(foto(f3, W * k, H * k, .0035), l), sale)
def comparacion(sale, W=1440, H=1800):   # una hoja: qué portada conviene y por qué
    css = """body{background:#fff;color:#14161a}.p{position:absolute;inset:0;padding:84px 84px 0}h1{font-size:88px;font-weight:780;font-stretch:96%;line-height:.96;letter-spacing:-.028em;word-spacing:.05em}.r{font-size:35px;line-height:1.3;margin-top:24px;font-weight:460;color:rgba(20,22,26,.82)}.r b{font-weight:720;color:#14161a}
.d{display:grid;grid-template-columns:1fr 1fr;gap:32px;margin-top:48px}.d img{display:block;width:100%;border-radius:4px}.e{display:flex;align-items:center;justify-content:space-between;height:46px;margin-bottom:14px;font-size:30px;font-weight:720}.e i{font-style:normal;background:#bb0101;color:#fff;font-size:23px;font-weight:680;padding:8px 16px 9px}.q{font-size:30px;line-height:1.34;margin-top:20px;font-weight:460;color:rgba(20,22,26,.82)}.q b{color:#14161a;font-weight:700}
h2{font-size:42px;font-weight:760;letter-spacing:-.014em;margin:52px 0 18px}.h{display:grid;grid-template-columns:1fr 1fr;column-gap:56px}.h div{border-top:2px solid #d1d1d1;padding:22px 0 30px;font-size:31px;line-height:1.3;font-weight:540;letter-spacing:-.004em}.h small{display:block;font-size:24px;line-height:1.35;color:#646567;font-weight:450;margin-top:10px;letter-spacing:0}
.u{display:grid;grid-template-columns:repeat(3,1fr);gap:0;margin-top:20px;background:#14161a;color:#fff}.u div{padding:30px 32px 32px;border-left:1px solid rgba(255,255,255,.2)}.u div:first-child{border:0}.u span{display:block;font-size:26px;color:#d1d1d1;font-weight:480}.u b{display:block;font-size:40px;font-weight:740;letter-spacing:-.012em;margin-top:6px}.n{font-size:28px;line-height:1.4;color:rgba(20,22,26,.78);margin-top:32px;font-weight:450}"""
    def g(n):   # la portada recortada como se ve en el celular
        i = Image.open(sale / n).convert("RGB"); h = round(i.width * 720 / 1640); f = pathlib.Path(tempfile.gettempdir()) / "_g.png"; i.crop((0, (i.height - h) // 2, i.width, (i.height + h) // 2)).resize((1240, 544), Image.LANCZOS).save(f); return b64(f)
    l = capa(f'''<div class="p"><h1>Producto en la portada.<br>Bichito en los videos.</h1><p class="r">La portada la mira quien está decidiendo si le compra. <b>Ahí tiene que verse una empresa seria.</b></p>
<div class="d"><div><div class="e">Con producto<i>Recomendada</i></div><img src="data:image/png;base64,{g(REDES["facebook"][0])}"><p class="q"><b>A primera vista:</b> aquí hay pernos para mi obra.</p></div><div><div class="e">Con el bichito</div><img src="data:image/png;base64,{g("opcion-PORTADA-bichito.jpg")}"><p class="q"><b>A primera vista:</b> qué marca más simpática.</p></div></div>
<h2>Lo que encontré</h2><div class="h"><div>Al vender directo, un personaje tierno puede jugar en contra. Cuando ya hay cariño, ayuda.<small>Journal of Advertising Research, 2021</small></div><div>Lo que más confianza da en la página de un proveedor son los datos de contacto completos.<small>KoMarketing, 2015: 262 personas, 94&nbsp;% de EE.&nbsp;UU.</small></div><div>A una empresa técnica le calza más un personaje gracioso que uno tierno.<small>Frontiers in Psychology, 2026: dos pruebas, 824 personas en China.</small></div><div>A favor del bichito: las campañas largas con personaje ganan mercado más seguido, 40&nbsp;% contra 30&nbsp;%.<small>MPC y System1, 2021. Las dos venden ese servicio.</small></div></div>
<div class="u"><div><span>Portada</span><b>Producto</b></div><div><span>Foto de perfil</span><b>Logo MG</b></div><div><span>Reels, trivias y TikTok</span><b>Bichito</b></div></div>
<p class="n">Ningún estudio de los que hallé se hizo con portadas de ferreterías. La prueba que vale es suya: mande las dos a cinco clientes y pregunte a cuál empresa le comprarían los pernos de una estructura.</p></div>''', css, W, H); guarda(pega(np.ones((H, W, 3), np.float32), l), sale / "ESTUDIO-portada.png")
if __name__ == "__main__":
    fo, sa = map(pathlib.Path, sys.argv[1:3]); sa.mkdir(parents=True, exist_ok=True); perfil(sa); hay = lambda n: (fo / f"{n}.png").exists()
    for red, (n, *v) in REDES.items():
        if hay(red): portada(fo / f"{red}.png", sa / n, *v)
    if hay("facebook"): guarda(foto(fo / "facebook.png", 3840, 2160, .0035)[368:1808, 1272:3832], sa / "PORTADA-google.jpg")   # la misma foto de cerca y sin letras: Google limita el texto encima de las fotos
    if hay("portada_bichito"): portada(fo / "portada_bichito.png", sa / "opcion-PORTADA-bichito.jpg", *REDES["facebook"][1:])
    if hay("retrato"): guarda(foto(fo / "retrato.png", 2048, 2048, .0025), sa / "opcion-PERFIL-bichito.jpg")
    if hay("facebook") and hay("portada_bichito"): comparacion(sa)
    print(*sorted(p.name for p in sa.glob("*.*g")))
