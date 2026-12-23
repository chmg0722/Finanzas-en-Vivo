"""Lámina de presentación: python3 hoja.py && node hoja.js"""
from generar import *
f=lambda x:svg(x,"0 20 900 1170"); c=lambda n:svg(head(n),"220 30 500 570")
P=[("saludo","Saluda"),("pulgar","Aprueba"),("senala","Señala el producto"),("piensa","Tiene la solución"),("celebra","Celebra")]
C=[("feliz","Feliz"),("hablando","Hablando"),("guino","Guiño"),("pensando","Pensando"),("sorpresa","Sorpresa"),("celebra","Risa")]
T=[("SU OFERTA",768,62,RED),("AQUÍ",842,66,INK)]
(OUT/"hoja.html").write_text(f'''<!doctype html><meta charset=utf-8><style>
*{{box-sizing:border-box;margin:0}}body{{width:1600px;font-family:"Inter Display",Inter,Arial;color:{INK};background:#fff}}svg{{display:block;width:100%;height:auto}}
.a{{display:grid;grid-template-columns:1fr 620px;background:{INK};color:#fff;height:900px;overflow:hidden}}.t{{padding:90px 40px 0 90px}}
h1{{font-size:150px;line-height:.92;font-weight:900;letter-spacing:-4px}}.t p{{font-size:32px;line-height:1.4;margin-top:36px;max-width:760px;color:#dfe3e2}}
.q{{display:inline-block;background:{RED};font-size:44px;line-height:1.2;font-weight:800;padding:24px 34px;margin-top:48px}}.m{{background:#f1e9dd;padding:36px 20px 0}}
.g{{display:grid;gap:20px;padding:60px 70px 0}}.g div{{text-align:center;font-size:25px;font-weight:600}}
.l{{display:grid;grid-template-columns:520px 1fr;gap:60px;padding:60px 90px 80px;align-items:center}}h2{{font-size:44px;font-weight:800}}.l p{{font-size:28px;line-height:1.45;margin-top:16px}}</style>
<div class=a><div class=t><h1>Don<br>Tornillo</h1><p>El ferretero de Tornillos y Servicios Ferreteros MG. Amable, bromista y con solución para todo.</p><div class=q>¿Le falta un tornillo?<br>¡Aquí lo tenemos!</div></div><div class=m>{f(pose("saludo"))}</div></div>
<div class=g style="grid-template-columns:repeat(5,1fr)">{"".join(f"<div>{f(pose(a))}{b}</div>" for a,b in P)}</div>
<div class=g style="grid-template-columns:repeat(6,1fr)">{"".join(f"<div>{c(a)}{b}</div>" for a,b in C)}</div>
<div class=l>{f(pose("letrero",text=T))}<div><h2>Letrero para promociones</h2><p>El texto se cambia en cada anuncio: precio, producto o fecha. También hay una versión con el letrero en blanco.</p></div></div>''')
