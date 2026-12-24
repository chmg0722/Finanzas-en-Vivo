"""Paleta oficial de Tornillos MG. Sale del logo oficial y de tornillos-ferreteros.com. Todo lo que se diseña toma los colores de aquí.
Uso: python3 paleta.py SALIDA.png     (dibuja la lámina)"""
import pathlib, sys
ROJO, NEGRO, BLANCO = "#bb0101", "#14161a", "#ffffff"                                  # principales
ROJO_OSCURO, ACERO, GRIS, CLARO = "#880000", "#646567", "#d1d1d1", "#ebebeb"           # apoyo
VERDE = "#2e7d52"   # solo para decir "correcto"
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def lum(h): return sum(k * ((c / 255 / 12.92) if c / 255 <= .04045 else ((c / 255 + .055) / 1.055) ** 2.4) for k, c in zip((.2126, .7152, .0722), rgb(h)))
def contraste(a, b): x, y = sorted((lum(a), lum(b)), reverse=True); return (x + .05) / (y + .05)
def cmyk(h):   # punto de partida para imprenta: la imprenta lo ajusta a su máquina
    r, g, b = (c / 255 for c in rgb(h)); k = 1 - max(r, g, b); return tuple(round(100 * (0 if k == 1 else (1 - c - k) / (1 - k))) for c in (r, g, b)) + (round(100 * k),)
def lamina(sale, W=1440, H=1624):
    import numpy as np
    from perfil import LG, b64, capa, guarda, pega
    css = f"""body{{background:#fff;color:{NEGRO}}}.p{{position:absolute;inset:0;padding:84px 84px 0}}.c{{display:flex;justify-content:space-between;align-items:center}}h1{{font-size:84px;font-weight:780;font-stretch:96%;letter-spacing:-.028em;line-height:1}}.c img{{width:360px;display:block}}
.g{{display:grid;grid-template-columns:2.1fr 1.35fr 1fr;height:520px;margin-top:56px;border:1px solid {GRIS}}}.g>div,.a>div{{display:flex;flex-direction:column;justify-content:flex-end;padding:30px 32px}}b{{display:block;font-size:42px;font-weight:760;letter-spacing:-.016em;line-height:1.05}}.v{{font-size:27px;line-height:1.42;font-weight:480;margin-top:10px;font-variant-numeric:tabular-nums}}
.a{{display:grid;grid-template-columns:repeat(4,1fr);height:236px;margin-top:20px}}.a b{{font-size:30px}}.a .v{{font-size:24px;margin-top:5px}}.a>div{{padding:22px 24px}}h2{{font-size:42px;font-weight:760;letter-spacing:-.014em;margin:58px 0 22px}}
.u{{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}}.u div{{height:150px;display:flex;align-items:center;justify-content:center;font-size:38px;font-weight:740;letter-spacing:-.012em}}.r{{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;margin-top:16px;font-size:27px;line-height:1.34;font-weight:460;color:rgba(20,22,26,.84)}}.n{{font-size:27px;line-height:1.42;color:rgba(20,22,26,.84);margin-top:46px;font-weight:460}}"""
    t = lambda n, h: f'<b>{n}</b><div class="v">{h.upper()}<br>RGB {" ".join(map(str, rgb(h)))}<br>CMYK {" ".join(map(str, cmyk(h)))}</div>'; q = lambda n, h, f: f'<div style="background:{h};color:{f}"><b>{n}</b><div class="v">{h.upper()}</div></div>'
    l = capa(f"""<div class="p"><div class="c"><h1>Paleta oficial</h1><img src="data:image/png;base64,{b64(LG / 'logo-fondo-claro.png')}"></div>
<div class="g"><div style="background:{ROJO};color:#fff">{t("Rojo MG", ROJO)}</div><div style="background:{NEGRO};color:#fff">{t("Negro", NEGRO)}</div><div>{t("Blanco", BLANCO)}</div></div>
<div class="a">{q("Rojo oscuro", ROJO_OSCURO, "#fff")}{q("Acero", ACERO, "#fff")}{q("Gris", GRIS, NEGRO)}{q("Gris claro", CLARO, NEGRO)}</div>
<h2>Cómo se combinan</h2><div class="u"><div style="background:{ROJO};color:#fff">Blanco sobre rojo</div><div style="background:{NEGRO};color:#fff">Blanco sobre negro</div><div style="background:{CLARO};color:{NEGRO}">Negro sobre claro</div></div>
<div class="r"><div>Para ofertas, botones y palabras importantes.</div><div>Para acero, tornillos estructurales y mensajes fuertes.</div><div>Para explicar, enseñar y mostrar medidas.</div></div>
<p class="n">Letra roja sobre negro no se usa: casi no se lee. La palabra importante va en blanco dentro de un bloque rojo. La madera, el cielo, las plantas y las puntas pintadas según norma conservan su color real. El verde #2E7D52 solo marca la respuesta correcta en las trivias.</p></div>""", css, W, H); guarda(pega(np.ones((H, W, 3), np.float32), l), sale)
if __name__ == "__main__":
    lamina(pathlib.Path(sys.argv[1])); print("blanco sobre rojo", round(contraste(BLANCO, ROJO), 1), "| blanco sobre negro", round(contraste(BLANCO, NEGRO), 1), "| negro sobre claro", round(contraste(NEGRO, CLARO), 1), "| rojo sobre negro", round(contraste(ROJO, NEGRO), 1), "| rojo sobre claro", round(contraste(ROJO, CLARO), 1), "| CMYK", cmyk(ROJO), cmyk(NEGRO))
