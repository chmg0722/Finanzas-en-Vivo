"""Calendario de publicaciones: genera calendario.pdf y textos-2027.txt en publicar/plan-2027/. Uso: python3 plan.py"""
import datetime as D,html,pathlib,subprocess,re
P=pathlib.Path(__file__).resolve().parent/"publicar"/"plan-2027"; W="📲 WhatsApp: 8370-4751"; H="#TornillosMG #Ferretería #CostaRica"
viejos={int(m[1]):m[2].strip() for m in re.finditer(r"(?ms)^(\d+)\) [^\n]*\n(.*?)(?=^\d+\) |\Z)",(P.parent/"textos.txt").read_text())}
R=lambda n:("video",n)
# fecha, hora sugerida, título, archivo, texto (o número del texto ya escrito), estado
L=[
("2026-12-24","10:00","Feliz Navidad","8-VIDEO-feliz-navidad.mp4",8,"listo"),
("2026-12-29","18:00","Trivia: ¿qué significa 8.8?","1-REEL-trivia-8.8.mp4",1,"listo"),
("2026-12-31","16:00","Feliz Año Nuevo","9-VIDEO-feliz-ano-nuevo.mp4","🎆 5, 4, 3, 2, 1... ¡Feliz año nuevo, Costa Rica!\nQue el 2027 venga firme, bien apretado... ¡y sin que le falte un tornillo! 🔩\nGracias por construir con nosotros.\n\n#FelizAñoNuevo #TornillosMG #CostaRica","listo"),
("2027-01-01","09:00","¡Feliz año!","imagenes/2027-01-01-ano-nuevo.png","¡Feliz 2027! 🎉 Que este año todo le quede bien apretado.\n¿Qué va a construir este año? Cuéntenos 👇\n\n#AñoNuevo #TornillosMG #CostaRica","listo"),
("2027-01-05","18:00","Pernos de anclaje","2-REEL-pernos-de-anclaje.mp4",2,"listo"),
("2027-01-06","12:00","Su proyecto empieza aquí","imagenes/2027-01-06-resolvemos-proyectos.png",f"¿Arranca obra este año? 🏗️\nTornillería, fabricación y soluciones a la medida, en un solo lugar.\n{W}\n🚚 Envíos a todo Costa Rica\n\n{H}","listo"),
("2027-01-08","12:00","Pida su tornillo con 5 datos","imagenes/2027-01-08-como-pedir.png",f"Guárdese esta imagen, le va a servir 📌\nCon estos 5 datos le cotizamos más rápido:\n1. Diámetro\n2. Rosca (gruesa o fina)\n3. Largo\n4. Grado\n5. Cantidad\n¿No sabe alguno? Mándenos una foto y le ayudamos.\n{W}\n\n{H}","listo"),
("2027-01-12","18:00","Trivia: ¿para qué sirve la arandela?","3-REEL-trivia-arandela.mp4",3,"listo"),
("2027-01-15","12:00","¡Arrancó Palmares!","imagenes/2027-01-15-palmares.png","🤠 ¡Arrancaron las fiestas de Palmares!\nDisfrute el tope... y vuelva con todos los tornillos en su lugar 😅\n¿Con quién va? Etiquételo 👇\n\n#Palmares2027 #TornillosMG #CostaRica","listo"),
("2027-01-19","18:00","Me apretaron de más","4-REEL-me-apretaron-de-mas.mp4",4,"listo"),
("2027-01-22","12:00","Varilla cortada a su medida","imagenes/2027-01-22-varilla-roscada.png",f"Varilla roscada y espárragos 🔩 ¡cortados a su medida!\nDíganos diámetro, rosca, largo y cantidad.\n{W}\n🚚 Envíos a todo Costa Rica\n\n#VarillaRoscada {H}","listo"),
("2027-01-26","18:00","Trivia: A325","5-REEL-trivia-A325.mp4",5,"listo"),
("2027-01-29","12:00","El color dice el grado","imagenes/2027-01-29-anclajes.png",f"¿Vio un perno de anclaje con la punta pintada? No es adorno 👀\nEn la norma ASTM F1554 el color le dice el grado:\n🔵 Azul: 36\n🟡 Amarillo: 55\n🔴 Rojo: 105\nTambién los hacemos en barra lisa, grado 40 y 60.\n{W}\n\n#PernosDeAnclaje #ASTMF1554 {H}","listo"),
("2027-02-02","18:00","Trivia: A490","6-REEL-trivia-A490.mp4",6,"listo"),
("2027-02-03","12:00","¿No sabe cuál? Pregúntenos","imagenes/2027-02-03-pregunte.png",f"¿Tornillo, perno, grado, rosca...? 🤔 No tiene que saberlo todo.\nMándenos una foto de la pieza o cuéntenos para qué la necesita, y le ayudamos a escoger.\n{W}\n\n{H}","listo"),
("2027-02-05","12:00","¿Qué significa 8.8?","imagenes/2027-02-05-que-significa-8.8.png",f"Ese 8.8 en la cabeza del tornillo le está hablando 🔩\n• El 8: aguanta unos 800 MPa antes de romperse.\n• El .8: aguanta el 80 % de esa fuerza sin deformarse.\nGuárdelo para la próxima compra 📌\n\n#Grado88 {H}","listo"),
("2027-02-09","18:00","Tornillos estructurales","7-REEL-tornillos-estructurales.mp4",7,"listo"),
("2027-02-12","12:00","Platinas según su plano","imagenes/2027-02-12-platinas.png",f"Platinas y placas base a la medida 📐\nDe 3 a 25 mm de espesor, según su plano o su muestra.\nMándenos las medidas y le cotizamos.\n{W}\n\n#Platinas #EstructuraMetálica {H}","listo"),
("2027-02-14","09:00","Cada tornillo tiene su tuerca","imagenes/2027-02-14-amor-y-amistad.png","Cada tornillo tiene su tuerca ❤️🔩\nEtiquete a la suya 👇\n¡Feliz Día del Amor y la Amistad!\n\n#14DeFebrero #TornillosMG #CostaRica","listo"),
("2027-02-16","18:00","Trivia: ¿rosca gruesa o fina?","Reel nuevo 1",None,"guion"),
("2027-02-19","12:00","Estructurales en stock","imagenes/2027-02-19-estructurales.png",f"ASTM A325 y A490... ¡los tenemos en stock! 🏗️\nCon su tuerca y su arandela.\nDíganos medida y cantidad.\n{W}\n\n#A325 #A490 #EstructuraMetálica {H}","listo"),
("2027-02-23","18:00","Trivia: la tuerca de seguridad","Reel nuevo 2",None,"guion"),
("2027-02-24","12:00","¿No lo encuentra? Se lo fabricamos","imagenes/2027-02-24-fabricacion.png",f"¿No lo encuentra en medida estándar? Se lo fabricamos 🛠️\nPernos de anclaje, placas base y piezas según su plano.\n{W}\n\n#Fabricación {H}","listo"),
("2027-02-26","12:00","De vuelta a clases","imagenes/2027-02-26-regreso-a-clases.png","El lunes 1.º de marzo vuelven las clases 🎒\nEste fin de semana revise pupitres, sillas y portones... ¡que no falte ni un tornillo!\n\n#RegresoAClases #TornillosMG #CostaRica","listo"),
("2027-03-02","18:00","Me confundieron de rosca","Reel nuevo 3",None,"guion"),
("2027-03-04","12:00","Día de la Ingeniería: gracias por medir dos veces","imagenes/2027-03-04-ingenieria.png","Gracias a quienes calculan para que todo quede en pie 👷📐\n¡Feliz Día Mundial de la Ingeniería!\nEtiquete a su ingeniera o ingeniero de confianza 👇\n\n#DíaDeLaIngeniería #TornillosMG #CostaRica","listo"),
("2027-03-08","09:00","Día de la Mujer: ellas también construyen el país","imagenes/2027-03-08-dia-de-la-mujer.png","Por las que diseñan, sueldan, construyen y dirigen 💜\nHoy y todos los días, nuestro respeto.\n\n#8M #MujeresEnLaConstrucción #TornillosMG #CostaRica","listo"),
("2027-03-09","18:00","Trivia: ¿qué quiere decir M12?","Reel nuevo 4",None,"guion"),
("2027-03-12","12:00","¿Con arandela o sin ella?","imagenes/2027-03-12-arandela.png","¿Ve la diferencia? 👀\nSin arandela, la tuerca se hunde en la madera. Con arandela, la fuerza se reparte.\n¿Usted la pone siempre? Sea honesto 👇\n\n#Consejo "+H,"listo"),
("2027-03-16","18:00","Anuncio: fabricación a la medida","Reel nuevo 5",None,"guion"),
("2027-03-19","09:00","San José: ¡feliz día, carpinteros!","imagenes/2027-03-19-san-jose.png","Hoy es San José, patrono de los carpinteros 🔨\nNuestro respeto a todos los que se ganan la vida con sus manos.\nEtiquete a ese carpintero que lo ha sacado de apuros 👇\n\n#SanJosé #Carpintería #TornillosMG #CostaRica","listo"),
("2027-03-24","12:00","Semana Santa en paz","imagenes/2027-03-24-semana-santa.png","Que sean días de paz, descanso y familia 🙏\nSi va de viaje, maneje con cuidado.\n\n#SemanaSanta #TornillosMG #CostaRica","listo"),
("2027-03-30","18:00","Trivia: las rayas del grado 8","Reel nuevo 6",None,"guion"),
("2027-03-31","12:00","¿Rosca gruesa o fina?","imagenes/2027-03-31-unc-y-unf.png",f"Se parecen, pero no se mezclan ⚠️\n• UNC: rosca gruesa, menos hilos por pulgada.\n• UNF: rosca fina, más hilos por pulgada.\nLa tuerca siempre tiene que ser de la misma rosca.\n{W}\n\n#UNC #UNF {H}","listo")]
G=[("Reel nuevo 1 · Trivia: ¿rosca gruesa o fina?","Dos tornillos de media pulgada. ¡Igualitos! Pero uno tiene trece hilos por pulgada... y el otro, veinte. ¿Cuál es el de rosca fina? A: el de trece. B: el de veinte. C: el que tiene menos plata. (cuenta de 5) ¡La B! Más hilos, rosca más fina. Y ojo: la tuerca de uno no le sirve al otro."),
("Reel nuevo 2 · Trivia: la tuerca de seguridad","¿Para qué sirve ese anillito de nailon que trae la tuerca de seguridad? A: para que no se raye. B: para que no se afloje con la vibración. C: para que se vea bonita. (cuenta de 5) ¡La B! El nailon abraza la rosca y la tuerca no se devuelve. Por eso se usa donde todo tiembla."),
("Reel nuevo 3 · Historia: me confundieron de rosca","Me fue mal en el amor. Yo soy de media pulgada... y me presentaron una tuerca M12. ¡Se veía perfecta! Casi la misma medida. Entramos dos vueltas... y nos trabamos. Es que ella es milimétrica... y yo soy de pulgadas. Moraleja: antes de apretar... ¡pregunte la rosca!"),
("Reel nuevo 4 · Trivia: ¿qué quiere decir M12?","En la caja dice M12. ¿Qué significa? A: que pesa doce gramos. B: que la rosca mide doce milímetros de diámetro. C: que trae doce tornillos. (cuenta de 5) ¡La B! La M es de rosca métrica, y el doce es el diámetro en milímetros."),
("Reel nuevo 5 · Anuncio: fabricación a la medida","¿Su pieza no sale en ningún catálogo? ¡Entonces la hacemos! Pernos de anclaje, platinas de tres a veinticinco milímetros, placas base... según su plano o su muestra. Mándenos el dibujo por WhatsApp, al 8370-4751, y se lo cotizamos. Envíos a todo Costa Rica."),
("Reel nuevo 6 · Trivia: las rayas del grado 8","Un tornillo de pulgadas, grado ocho. ¿Cuántas rayas trae en la cabeza? A: ocho. B: seis. C: ninguna, es tímido. (cuenta de 5) ¡La B! El grado ocho lleva seis rayas, y el grado cinco lleva tres. ¿Quién se la sabía?")]
DI="lun mar mié jue vie sáb dom".split(); ME="enero febrero marzo".split(); E=html.escape
import tempfile; from PIL import Image; TM=pathlib.Path(tempfile.mkdtemp())
def mini_(f): q=TM/(f.stem+".jpg"); Image.open(f).convert("RGB").resize((240,300),Image.LANCZOS).save(q,quality=88); return q
txt=[]; filas={}
for f,h,t,a,c,e in L:
    d=D.date.fromisoformat(f); c=viejos[c] if isinstance(c,int) else c; m="Diciembre 2026" if d.year==2026 else ME[d.month-1].capitalize()+" 2027"; fe=f"{DI[d.weekday()]} {d.day}"; assert (P/a).exists() or (P.parent/a).exists() or e=="guion",a
    if c: txt.append(f"{'='*46}\n{fe} de {m.lower()} · {h} · {t}\nArchivo: {a}\n{'='*46}\n{c}\n")
    im=mini_(P/a) if a.startswith("imagenes") else None; mini=f'<img src="{im.as_uri()}">' if im else f'<div class="v {e}">{"▶" if e=="listo" else "✎"}</div>'
    filas.setdefault(m,[]).append(f'<div class="f"><div class="d"><b>{d.day}</b>{DI[d.weekday()]}</div>{mini}<div class="t"><b>{E(t)}</b><span>{"Imagen" if im else "Reel" if "VIDEO" not in a else "Video"} · {h}</span></div><div class="e {e}">{"Listo" if e=="listo" else "Falta grabar"}</div></div>')
(P/"textos-2027.txt").write_text("\n".join(txt)); (P/"guiones-nuevos.txt").write_text("\n\n".join(f"{a}\n{b}" for a,b in G)+"\n")
css="""@page{size:A4;margin:14mm 14mm}*{box-sizing:border-box}body{font:11pt Archivo,Arial;color:#17181b;margin:0}h1{font-size:25pt;margin:0 0 2mm;line-height:1.05}p{margin:0 0 5mm;color:#55585f;max-width:165mm}h2{font-size:16pt;margin:0 0 2mm;color:#c81e18}section{break-before:page}section:first-of-type{break-before:auto}
.f{display:grid;grid-template-columns:15mm 16mm 1fr 27mm;gap:4mm;align-items:center;border-top:.3mm solid #dcdde0;padding:1.4mm 0;break-inside:avoid}.d{text-align:center;color:#55585f;font-size:9pt}.d b{display:block;font-size:16pt;color:#17181b;line-height:1}img{height:17mm;border-radius:1mm;display:block}.v{height:17mm;width:13.6mm;border-radius:1mm;background:#17181b;color:#fff;display:grid;place-items:center;font-size:15pt}.v.guion{background:#fff;color:#c81e18;border:.4mm dashed #c81e18}.t b{display:block}.t span{color:#55585f;font-size:9.5pt}.e{font-size:9.5pt;font-weight:700;text-align:right;color:#1c7a3e}.e.guion{color:#c81e18}.g{break-inside:avoid;margin:0 0 5mm}.g b{display:block;margin-bottom:1mm}"""
fu=(P.parent.parent/"fuentes/Archivo.ttf").as_uri(); n=sum(e=="listo" for *_,e in L)
h=f'<meta charset="utf-8"><style>@font-face{{font-family:Archivo;src:url({fu});font-weight:100 900;font-stretch:62% 125%}}{css}</style><h1>Calendario de publicaciones</h1><p>Del 24 de diciembre de 2026 al 31 de marzo de 2027. Son {len(L)} publicaciones: {n} listas y {len(L)-n} Reels por grabar. Las horas son una sugerencia para empezar.</p>'+"".join(f"<section><h2>{m}</h2>{''.join(x)}</section>" for m,x in filas.items())+"<section><h2>Guiones por aprobar</h2>"+"".join(f'<div class="g"><b>{E(a)}</b>{E(b)}</div>' for a,b in G)+"</section>"
q=P/"_c.html"; q.write_text(h); subprocess.run(["/opt/pw-browsers/chromium","--headless","--no-sandbox","--disable-gpu","--no-pdf-header-footer","--allow-file-access-from-files",f"--print-to-pdf={P/'calendario.pdf'}",q.as_uri()],check=True,stderr=subprocess.DEVNULL); q.unlink(); print(len(L),n)
