"""Estudio de redes: qué publicar en cada una, qué se comparte y cómo verse profesional. Láminas de 1080 x 1344 para leer en el celular.
Uso: python3 estudio_redes.py CARPETA_FOTOS     (las fotos salen de fotos3d.py; los íconos de insumos/iconos son del paquete simple-icons, licencia CC0)"""
import html, pathlib, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image
from paleta import ACERO, CLARO, GRIS, NEGRO, ROJO
from perfil import foto
AQUI = pathlib.Path(__file__).resolve().parent; PUB = AQUI / "publicar"; IM = PUB / "plan-2027/imagenes"; LG = AQUI / "logo-nuevo"; SALE = PUB / "estudio-de-redes.pdf"
FOTOS = pathlib.Path(sys.argv[1]); ICONOS = pathlib.Path(__file__).resolve().parent / "insumos/iconos"; TM = pathlib.Path(tempfile.mkdtemp()); E = html.escape
def mini(f, w):   # copia liviana para que el PDF abra rápido
    i = Image.open(f).convert("RGB"); q = TM / f"{f.stem}-{w}.jpg"; i.resize((w, round(i.height * w / i.width)), Image.LANCZOS).save(q, quality=90, subsampling=0); return q.as_uri()
def logo(n, w): i = Image.open(LG / f"{n}.png"); q = TM / f"{n}-{w}.png"; i.resize((w, round(i.height * w / i.width)), Image.LANCZOS).save(q); return q.as_uri()
icono = lambda n: re.sub(r"<title>.*?</title>", "", (ICONOS / f"{n}.svg").read_text()).replace("<svg ", '<svg class="ic" fill="currentColor" ')
im = lambda n: next(IM.glob(n + "*.jpg")); po = lambda n: next(PUB.glob(f"{n}-portada-*.jpg"))
F = dict(   # fuentes: nombre corto y enlace
    ucr=("Encuesta Actualidades 2026, UCR", "https://semanariouniversidad.com/universitarias/encuesta-ucr-casi-la-mitad-de-los-costarricenses-usa-las-redes-sociales-mas-tiempo-del-deseado/"),
    red=("RED506 2026, La Nación", "https://www.nacion.com/economia/tiktok-gana-participacion-entre-los-adultos-en/PKKTJWS4GBH4JDMWWMTONAU354/story/"),
    compras=("Deloitte 2026, El Financiero", "https://www.elfinancierocr.com/tecnologia/de-compras-en-navidad-como-usan-los-consumidores/KRYN3V7UJVAWJO2RENOX44D5AU/story/"),
    cicom=("CICOM-UCR, mayo de 2026", "https://www.ucr.ac.cr/noticias/2026/5/27/un-estudio-desmonta-mitos-sobre-el-uso-de-las-plataformas-digitales-en-costa-rica.html"),
    pymes=("Pymes y redes, El Financiero", "https://www.elfinancierocr.com/tecnologia/como-deben-usar-las-pymes-las-redes-sociales-en/DEFQTE6Z4RDQDJ6SBRSVLZUJWI/story/"),
    metri=("Metricool 2027, MarketingNews", "https://www.marketingnews.es/investigacion/noticia/1196526031605/redes-sociales-en-2027-por-que-publicar-mas-ya-no-funciona.1.html"),
    tiktok=("Cómo recomienda TikTok", "https://newsroom.tiktok.com/en-us/how-tiktok-recommends-videos-for-you"),
    google=("Perfil de Negocio, Google", "https://support.google.com/business/answer/10515606"),
    buffer=("Guía de crecimiento 2026, Buffer", "https://buffer.com/resources/creator-growth-playbook/"),
    contesta=("Contestar comentarios, Buffer", "https://support.buffer.com/en-us/articles/growing-on-social-media-a-buffer-resource-guide-Vt0q4k0Sqr"),
    tellis=("Tellis y otros, Journal of Marketing", "https://www.ama.org/2020/06/11/what-drives-virality-sharing-of-online-digital-content-the-critical-role-of-information-emotion-and-brand-prominence/"),
    berger=("Berger y Milkman, 2012", "https://faculty.wharton.upenn.edu/wp-content/uploads/2011/11/Virality.pdf"),
    mosseri=("Instagram, Social Media Today", "https://www.socialmediatoday.com/news/instagram-shares-algorithm-insights-for-2025/738034/"),
    cebo=("Lo que Facebook frena, Meta", "https://transparency.meta.com/features/approach-to-ranking/content-distribution-guidelines/engagement-bait/"),
    agua=("Contenido original, Facebook", "https://creators.facebook.com/blog/combating-unoriginal-content/?locale=es_LA"),
    prueba=("Reels de prueba, Instagram", "https://creators.instagram.com/blog/instagram-trial-reels"),
    prueba2=("Requisitos de los Reels de prueba", "https://superprofile.bio/guides/instagram-trial-reels"),
    coso=("«El coso del cosito», El Diario Sur", "https://www.eldiariosur.com/lanus/2022/10/18/un-ferretero-de-lanus-es-viral-en-tiktok-quiere-que-dejen-pedirle-el-coso-del-cosito-56725.html"),
    marcos=("Etcheverry, Sin Libreto", "https://sinlibretoproducciones.com.ar/sociedad/marcos-etcheverry-el-ferretero-tiktoker-que-factura-el-60-de-sus-ventas-por-redes-sociales/"),
    marcos2=("Etcheverry, La Nación (Argentina)", "https://www.lanacion.com.ar/lifestyle/en-las-redes/marcos-etcheverry-es-ferretero-se-convirtio-en-una-estrella-de-las-redes-sociales-y-revelo-su-nid27122023/"),
    ia=("Etiqueta de IA, Meta", "https://transparency.meta.com/enforcement/taking-action/transparency-for-ai-generated-media/"),
    ia2=("Cambio de diciembre, TechCrunch", "https://techcrunch.com/2026/12/02/instagram-cracks-down-on-undisclosed-realistic-ai-generated-content/"),
    musica=("Música para negocios, TikTok", "https://ads.tiktok.com/business/en-US/blog/audio-library-royalty-free-music"),
    hashtags=("Hashtags, Social Media Today", "https://www.socialmediatoday.com/news/instagram-implements-new-limits-on-hashtag-use/808309/"),
    jps=("Autorización de rifas, JPS", "https://www3.jps.go.cr/autorizacion-de-rifas"))
usadas = []
def fu(*k):   # línea de fuentes al pie; se anotan para la última lámina
    usadas.extend(x for x in k if x not in usadas); return '<div class="fu">' + "".join(f'<a href="{E(F[x][1])}">{E(F[x][0])}</a>' for x in k) + "</div>"
def barras(titulo, nota, L):   # una sola serie: la primera en rojo, el resto en acero
    m = 70; return f'<div class="ba"><h3>{titulo}</h3><p>{nota}</p>' + "".join(f'<div class="b"><span>{n}</span><i style="width:{v / m * 440:.0f}px;background:{ROJO if k == 0 else ACERO}"></i><b>{str(v).replace(".", ",")} %</b></div>' for k, (n, v) in enumerate(L)) + "</div>"
red = lambda ic, n, rol, t, f: f'<div class="rd"><div><h3>{icono(ic)}{n}</h3><b>{rol}</b><p>{t}</p></div><img src="{mini(f, 380)}"></div>'
lista = lambda L, k0=1: '<ol class="ls">' + "".join(f'<li><i>{k}</i><div><b>{a}</b>{" " + b if b else ""}</div></li>' for k, (a, b) in enumerate(L, k0)) + "</ol>"
ideas = lambda L, k0: '<ol class="id">' + "".join(f'<li><i>{k}</i><div><b>{a}</b><p>{b}</p></div></li>' for k, (a, b) in enumerate(L, k0)) + "</ol>"

# ---------- láminas ----------
r = (foto(FOTOS / "retrato.png", 1080, 1080) * 255 + .5).astype("uint8"); g = np.ones(161) / 161; arriba = np.stack([np.convolve(np.pad(r[:6, :, c].mean(0), 80, "edge"), g, "valid") for c in range(3)], -1)   # el fondo de la foto sigue hacia arriba para que quepa el título
o = np.zeros((1350, 1080, 3), "f4"); o[270:] = r; k = np.linspace(.86, 1, 270)[:, None, None]; o[:270] = arriba[None] * k; Image.fromarray((o + np.random.RandomState(3).normal(0, .8, o.shape)).clip(0, 255).astype("uint8")).save(TM / "tapa.jpg", quality=92, subsampling=0)
P = []
P.append(("tapa", f'<img class="fondo" src="{(TM / "tapa.jpg").as_uri()}"><h1>Qué publicar<br>y cómo llegar<br>a más gente</h1><div class="fr"><span>Estudio de redes<br>Diciembre de 2026</span><img src="{logo("logo-fondo-oscuro", 720)}"></div>'))
P.append(("n", f"""<h1>En corto</h1><div class="co">
<p><b>Facebook para vender.</b> Es la más usada y ahí se averigua de negocios.</p>
<p><b>TikTok, Instagram y YouTube para crecer.</b> El mismo video, subido aparte en cada una.</p>
<p><b>WhatsApp para cerrar.</b> Todo lo que vende termina ahí.</p>
<p><b>Tres publicaciones por semana, sin fallar.</b> Publicar más ya no trae más.</p>
<p><b>Risa, o un dato que evita un error caro.</b> Eso es lo que la gente comparte.</p></div>
<div class="rojo">Lo que más falta: videos reales de su taller.</div>"""))
P.append(("", f"""<h1 class="a">Facebook tiene más gente.<br>TikTok, más tiempo.</h1>
{barras("Quiénes la usan", "De cada 100 adultos con celular", [("Facebook", 67.5), ("TikTok", 44.1), ("Instagram", 40.8)])}
{barras("Dónde pasan el tiempo", "Del tiempo que dedican a ver contenido", [("TikTok", 32), ("YouTube", 25), ("Instagram", 19)])}
{barras("Dónde averiguan antes de comprar", "Para las compras de fin de año, en Costa Rica", [("Facebook, YouTube y X", 60), ("TikTok", 35), ("Instagram", 33)])}
{fu("ucr", "red", "compras")}"""))
P.append(("", f"""<h1>Qué poner en cada red</h1>
{red("facebook", "Facebook", "Para vender", "Los Reels del bichito, fotos de producto y trabajos entregados, siempre con su WhatsApp.", im("2027-02-12"))}
{red("tiktok", "TikTok", "Para que lo descubran", "Trivias, humor y taller. Cada video se muestra según el interés de la persona, aunque usted tenga pocos seguidores.", po(4))}
{red("instagram", "Instagram", "Para enseñar", "Los mismos Reels, y láminas que la gente guarda, como los 5 datos para pedir un tornillo.", im("2027-01-08"))}
{red("youtubeshorts", "YouTube Shorts", "Para que lo encuentren", "Los mismos videos, con la pregunta de título: «¿Qué significa 8.8 en un tornillo?».", po(1))}
{fu("tiktok", "pymes")}"""))
P.append(("", f"""<h1>Dónde se cierra la venta</h1>
{red("whatsapp", "WhatsApp", "Para cerrar", "Catálogo con los 10 productos que más le piden, respuestas rápidas y un estado por publicación. Lo usa el 96 % de la gente con celular.", im("2027-02-03"))}
{red("google", "Google", "Para que lleguen", "Horario, ubicación, fotos reales y reseñas. Con el perfil completo es 2,7 veces más probable que lo vean como un negocio confiable.", im("2027-01-06"))}
{red("linkedin", "LinkedIn", "Para ingenieros y constructoras", "Dos publicaciones al mes: estructurales en stock, anclajes con su norma y proyectos entregados.", im("2027-02-19"))}
<div class="gris"><b>¿Poco tiempo?</b> Empiece por Facebook, TikTok, WhatsApp y Google. En las otras se sube el mismo video.</div>
{fu("cicom", "google")}"""))
P.append(("", f"""<h1>Su semana</h1><div class="se">
<div><h3>Lunes</h3><p class="x"><b>Diez minutos para ver qué funcionó.</b></p></div>
<div><h3>Martes<small>6 p. m.</small></h3><p><b>Reel del bichito.</b> Facebook, Instagram, TikTok y YouTube.</p><img src="{mini(po(3), 300)}"></div>
<div><h3>Jueves<small>12 m.</small></h3><p><b>Video real del taller.</b> Veinte segundos con su celular, en las mismas cuatro.</p><span class="cel"><i></i></span></div>
<div><h3>Viernes<small>12 m.</small></h3><p><b>Imagen o láminas.</b> Facebook e Instagram. Si es técnica, también LinkedIn.</p><img src="{mini(im("2027-01-22"), 300)}"></div>
<div><h3>Cada día</h3><p class="x"><b>Contestar comentarios y mensajes.</b> A las cuentas que contestan les va mejor.</p></div></div>
<div class="gris">Los Reels y las imágenes ya están en su calendario. <b>El video del jueves solo lo puede grabar usted.</b></div>
{fu("metri", "contesta")}"""))
P.append(("", f"""<h1>Por qué alguien comparte un video</h1><div class="pq">
<p><b>Porque sintió algo.</b> La risa, la sorpresa, el cariño y la inspiración suben los compartidos.</p>
<p><b>Porque evita un error caro.</b> Un dato por sí solo casi no se comparte, salvo que haya un riesgo de por medio. En tornillos lo hay: una rosca equivocada, un A490 usado dos veces, una vuelta de más.</p>
<p><b>Porque no parece anuncio.</b> Mostrar la marca al inicio y a cada rato baja los compartidos. El logo grande va al final, como en sus videos.</p>
<p><b>Porque lo vio completo.</b> Instagram mide el tiempo visto, los «me gusta» y los envíos. Para llegar a gente nueva, los envíos pesan un poco más.</p></div>
{fu("tellis", "berger", "mosseri")}"""))
P.append(("", f"""<h1>Cómo llevar más lejos al bichito</h1><p class="en">Sus videos ya hacen bien lo principal: la pregunta sale en el primer segundo y hay pausa para contestar.</p>
{lista([("Suba el archivo original en cada red.", "Facebook pide evitar la marca de agua de otra app."),
("Pregunte de verdad.", "«¿Usted la sabía?» sirve. «Etiquete», «comparta» o «comente A» le bajan el alcance en Facebook. Ya cambié sus textos."),
("Conteste las dudas buenas con otro video.", ""),
("Si uno pega, saque la segunda parte esa semana.", ""),
("Pruebe dos arranques.", "El Reel de prueba de Instagram sale primero a gente que no lo sigue. Pide cuenta de negocio y unos 200 seguidores."),
("Invite gente del oficio.", "Un soldador o una ingeniera que conteste la trivia."),
("Pague pauta solo al video que ya funcionó,", "con botón de WhatsApp.")])}
{fu("agua", "cebo", "prueba", "prueba2")}"""))
P.append(("", f"""<h1>Cinco ideas con el bichito</h1><p class="en">Estas las hago yo. Dígame el número.</p>
{ideas([("«Deme el chunche ese»", "El cliente no sabe el nombre y el bichito adivina. En Argentina, «el coso del cosito» se hizo viral."),
("«Me sobró uno»", "Armaron la cama y él quedó olvidado en la mesa. Adivine quién amanece en el suelo."),
("«Entrevista de trabajo»", "Un A325 y un tornillo corriente buscan puesto."),
("«¿Perno o tornillo?»", "La discusión de siempre, para que la gente opine."),
("«¿Cuál es mi tuerca?»", "Tres tuercas, un tornillo y cinco segundos para escoger.")], 1)}
<div class="di"><h4>Así sonaría la 1</h4><p><b>Cliente:</b> Deme el chunche ese, el de la vara.</p><p><b>Bichito:</b> ¿El redondo o el que enrosca?</p><p><b>Cliente:</b> El que se me perdió.</p></div>
{fu("coso")}"""))
P.append(("", f"""<h1>Cinco ideas con su celular</h1><p class="en">Estas solo las puede grabar usted, y son las que más confianza dan.</p>
{ideas([("«De la barra al perno»", "Cortar, roscar y doblar. Sin hablar, solo el sonido del taller."),
("«¿Cuál revienta primero?»", "Uno corriente contra un 8.8, en la prensa. Con careta y sin nadie cerca."),
("«Lo más raro que nos pidieron»", "La pieza, para qué era y cómo la resolvieron."),
("«El más grande y el más chiquito»", "Los dos extremos de la bodega, en la misma mano."),
("«De su plano a la obra»", "La pieza terminada y ya instalada, con permiso del cliente.")], 6)}
<div class="gris"><b>Cómo grabar:</b> celular vertical, buena luz, de 15 a 30 segundos y lo más llamativo de primero.</div>"""))
P.append(("r", f"""<h1>Un ferretero que lo logró</h1><div class="nu"><div><b>3 %</b><span>el primer mes</span></div><svg viewBox="0 0 120 60"><path d="M4 30h104M84 8l24 22-24 22" fill="none" stroke="currentColor" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg><div><b>60 %</b><span>dos años y medio después</span></div></div>
<p class="gr">Esa parte de sus ventas llegaba por redes. Así lo contó Marcos Etcheverry, de Río Cuarto, Argentina.</p><div class="pq">
<p><b>Las ideas salen del mostrador:</b> lo que le preguntan hoy es el video de mañana.</p>
<p><b>Vende la solución,</b> no el producto.</p>
<p><b>Se la juega en los primeros dos segundos.</b></p>
<p><b>Lo simple pega:</b> uno de sus videos más vistos enseña a conectar una manguera.</p></div>
{fu("marcos", "marcos2")}"""))
P.append(("", f"""<h1>Para que la página se vea seria</h1><div class="ck"><h3>Ya está</h3>
<p class="si">Logo, colores, foto de perfil y portada iguales en todo.</p><p class="si">Calendario, textos e imágenes hasta marzo.</p><h3>Le toca a usted</h3>
<p>El mismo nombre en todas las redes, con WhatsApp y horario en la descripción.</p>
<p>WhatsApp con saludo automático y catálogo de los 10 productos que más le piden.</p>
<p>Perfil de Google completo, y pedir una reseña en cada entrega.</p>
<p>Tres publicaciones fijadas: qué hacen, cómo pedir y la mejor trivia.</p>
<p>Fotos reales del equipo, del taller y de las entregas.</p>
<p>Verificación en dos pasos. A Etcheverry le robaron una cuenta con 330 mil seguidores.</p></div>
{fu("marcos")}"""))
P.append(("", f"""<h1>Cinco cuidados</h1><div class="pq">
<p><b>Active la etiqueta de IA.</b> La voz es hecha con IA y las fotos son 3D muy realistas. Desde el 2 de diciembre, Meta no recomienda contenido así sin la etiqueta. Ponerla no baja el alcance.</p>
<p><b>Use la música que trae cada video.</b> En TikTok, las canciones de moda no son para cuentas de negocio.</p>
<p><b>Máximo cinco hashtags.</b> Es el límite de Instagram. Ya recorté los suyos.</p>
<p><b>Cuidado con las rifas.</b> Vender números pide permiso de la Junta de Protección Social. Si quiere regalar algo, consulte antes.</p>
<p><b>No compre seguidores.</b> No compran tornillos y le dañan los números.</p></div>
{fu("ia", "ia2", "musica", "hashtags", "jps")}"""))
P.append(("", f"""<h1>Diez minutos cada lunes</h1><div class="tb">
<div><b>Mensajes de WhatsApp</b><p>¿Cuál publicación los trajo? A esa, póngale pauta.</p></div>
<div><b>Envíos y compartidos</b><p>Si un video pasa lo normal, haga la segunda parte.</p></div>
<div><b>Tiempo visto</b><p>Si se van al inicio, cambie la primera frase.</p></div>
<div><b>Seguidores</b><p>De último. Solos no venden.</p></div></div>
<div class="no"><b>450 %</b><p>más interacción por publicación tuvieron las cuentas que publicaron en 20 semanas o más, de 26, contra las que lo hicieron en cuatro o menos.</p></div>
<p class="gr">Dele cinco meses antes de juzgar. La constancia vale más que la cantidad.</p>
{fu("buffer")}"""))
P.append(("", f"""<h1>Fuentes y límites</h1><p class="en">Comprobé en su página original los datos de la UCR, La Nación, El Financiero, Buffer, TikTok y Sin Libreto. De las demás leí un resumen. Varias son de otros países y de otros productos. Todo esto sube las opciones de que un video se haga viral, pero nadie lo puede garantizar.</p>
<div class="fs">{"".join(f'<a href="{E(F[k][1])}">{E(F[k][0])}</a>' for k in usadas)}</div>"""))

CSS = f"""@font-face{{font-family:A;src:url({(AQUI / "fuentes/Archivo.ttf").as_uri()});font-weight:100 900;font-stretch:62% 125%}}@page{{size:1080px 1344px;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:A;color:{NEGRO};-webkit-print-color-adjust:exact;font-kerning:normal}}a{{color:inherit;text-decoration:none}}
.p{{position:relative;width:1080px;height:1344px;padding:78px 80px 0;overflow:hidden;break-after:page;background:#fff;font-size:34px;line-height:1.33;font-weight:440}}.p:last-child{{break-after:auto}}
h1{{font-size:76px;line-height:1;font-weight:790;font-stretch:96%;letter-spacing:-.027em;word-spacing:.05em;text-wrap:balance}}h3{{font-size:40px;font-weight:760;letter-spacing:-.014em;line-height:1.15}}b{{font-weight:740}}
.fu{{position:absolute;left:80px;right:80px;bottom:44px;display:flex;flex-wrap:wrap;gap:7px 28px;font-size:23px;line-height:1.35;color:{ACERO}}}p,li,.rojo{{text-wrap:pretty}}.fu a{{border-bottom:1px solid {GRIS}}}.en{{margin-top:24px;color:{ACERO};font-size:34px}}
.n{{background:{NEGRO};color:#fff}}.r{{background:{ROJO};color:#fff}}.r .fu,.r .fu a{{color:#fff;border-color:rgba(255,255,255,.45)}}
.tapa{{color:#fff}}.fondo{{position:absolute;inset:0;width:1080px}}.tapa h1{{position:relative;font-size:104px;line-height:.95}}.fr{{position:absolute;left:0;right:0;bottom:0;height:172px;background:{NEGRO};padding:0 80px;display:flex;align-items:center;justify-content:space-between;font-size:30px;line-height:1.3;font-weight:540}}.fr img{{width:350px;display:block}}
.co p{{border-top:1px solid rgba(255,255,255,.24);padding:33px 0 35px;font-size:36px;line-height:1.3;color:{GRIS}}}.co{{margin-top:50px}}.co b{{color:#fff;display:block;font-size:41px;letter-spacing:-.012em;line-height:1.2;margin-bottom:5px}}.rojo{{position:absolute;left:0;right:0;bottom:0;background:{ROJO};padding:42px 80px 46px;font-size:42px;line-height:1.16;font-weight:740;letter-spacing:-.014em}}
.ba{{margin-top:54px}}h1.a{{white-space:nowrap;font-size:73px}}.ba p{{font-size:28px;color:{ACERO};margin:2px 0 14px}}.b{{display:grid;grid-template-columns:336px auto 1fr;align-items:center;gap:18px;height:54px;white-space:nowrap;font-size:31px;line-height:1.05}}.b i{{height:24px;border-radius:0 4px 4px 0}}.b b{{font-variant-numeric:tabular-nums}}.b span{{font-weight:520}}
.rd{{display:grid;grid-template-columns:1fr 176px;gap:36px;border-top:2px solid {GRIS};padding:24px 0;align-items:center}}h1+.rd{{margin-top:38px}}.rd h3{{display:flex;align-items:center;gap:16px}}.ic{{width:38px;height:38px;flex:none}}.rd b{{display:block;font-size:31px;margin-top:5px}}.rd p{{font-size:31px;line-height:1.3;margin-top:3px}}.rd img{{width:176px;height:212px;object-fit:cover;border-radius:6px;display:block}}
.gris{{background:{CLARO};padding:28px 34px 30px;font-size:33px;line-height:1.3;border-radius:6px;margin-top:20px}}
.se{{margin-top:34px}}.se>div{{display:grid;grid-template-columns:190px 1fr 124px;gap:26px;align-items:center;border-top:2px solid {GRIS};padding:21px 0;min-height:118px}}.se small{{display:block;font-size:27px;color:{ACERO};font-weight:480;letter-spacing:0;margin-top:3px}}.se p{{font-size:33px;line-height:1.28}}.se p b{{display:block}}.se .x{{grid-column:2/4}}.se img,.cel{{width:124px;height:155px;object-fit:cover;border-radius:6px;display:block}}
.cel{{border:5px solid {NEGRO};border-radius:20px;width:92px;margin:0 auto;display:grid;place-items:center}}.cel i{{width:34px;height:34px;border-radius:50%;background:{ROJO}}}
.pq{{margin-top:40px}}.pq p{{border-top:2px solid {GRIS};padding:27px 0 29px;font-size:34px;line-height:1.32}}.pq b{{font-size:39px;letter-spacing:-.012em;display:block;line-height:1.2;margin-bottom:6px}}
.r .pq{{margin-top:36px}}.r .pq p{{border-color:rgba(255,255,255,.36);padding:22px 0 24px}}.r .pq b{{display:inline;font-size:inherit}}.gr{{font-size:36px;line-height:1.28;font-weight:560;margin-top:34px}}
.nu{{display:flex;align-items:flex-start;gap:40px;margin-top:60px}}.nu b{{display:block;white-space:nowrap;font-size:158px;line-height:.86;letter-spacing:-.05em;font-weight:800}}.nu span{{display:block;font-size:31px;margin-top:18px;font-weight:560}}.nu svg{{width:104px;margin-top:42px;flex:none}}
.ls,.id{{list-style:none}}.ls{{margin-top:26px}}.ls li{{display:grid;grid-template-columns:52px 1fr;gap:20px;border-top:2px solid {GRIS};padding:15px 0 16px;font-size:32px;line-height:1.3}}.ls i,.id i{{font-style:normal;font-weight:780;color:{ROJO};font-size:36px;line-height:1.15}}
.id{{margin-top:30px}}.id li{{display:grid;grid-template-columns:62px 1fr;gap:18px;border-top:2px solid {GRIS};padding:20px 0 21px}}.id b{{display:block;font-size:38px;letter-spacing:-.012em;line-height:1.16}}.id p{{font-size:32px;line-height:1.29;margin-top:3px}}.id i{{font-size:40px}}
.di h4{{font-size:27px;font-weight:560;color:{ACERO};margin-bottom:6px}}.di{{background:{CLARO};padding:24px 34px 26px;border-radius:6px;font-size:32px;line-height:1.36;margin-top:8px}}
.ck{{margin-top:30px}}.ck h3{{margin:26px 0 8px}}.ck p{{position:relative;padding:15px 0 16px 58px;border-top:2px solid {GRIS};font-size:33px;line-height:1.27}}.ck p:before{{content:"";position:absolute;left:3px;top:21px;width:28px;height:28px;border:3px solid {NEGRO};border-radius:5px}}.ck .si:before{{background:{NEGRO}}}.ck .si:after{{content:"";position:absolute;left:13px;top:26px;width:7px;height:14px;border:solid #fff;border-width:0 4px 4px 0;transform:rotate(42deg)}}
.tb{{margin-top:44px}}.tb div{{display:grid;grid-template-columns:330px 1fr;gap:30px;border-top:2px solid {GRIS};padding:28px 0 30px;font-size:35px;line-height:1.28}}.no{{background:{NEGRO};color:#fff;border-radius:6px;padding:38px 42px 40px;display:grid;grid-template-columns:auto 1fr;gap:38px;align-items:center;margin-top:26px}}.no b{{font-size:104px;line-height:1;letter-spacing:-.04em;font-weight:800;white-space:nowrap}}.no p{{font-size:31px;line-height:1.3}}
.fs{{margin-top:34px;display:grid;grid-template-columns:1fr 1fr;column-gap:44px}}.fs a{{border-top:2px solid {GRIS};padding:14px 0 15px;font-size:25px;line-height:1.24;font-weight:560;white-space:nowrap}}"""
q = TM / "estudio.html"; q.write_text(f'<!doctype html><html lang="es"><meta charset="utf-8"><title>Estudio de redes · Tornillos MG</title><style>{CSS}</style>' + "".join(f'<section class="p {c}">{x}</section>' for c, x in P))
subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files", f"--print-to-pdf={SALE}", q.as_uri()], check=True, stderr=subprocess.DEVNULL)
if len(sys.argv) > 2: pathlib.Path(sys.argv[2]).write_text(q.read_text())
print(len(P), "láminas,", round(SALE.stat().st_size / 1e6, 1), "MB")
