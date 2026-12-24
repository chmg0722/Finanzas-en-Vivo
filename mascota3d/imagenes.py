"""Tres familias: VENDER (foto real del taller y botón), ENSEÑAR (fondo claro) y CONECTAR (rojo de marca con la mascota).
Imágenes 4:5 del plan de publicaciones. Uso: python3 imagenes.py CARPETA [nombre ...]"""
import random
import animador as A
from animador import *
from cabezas import CAB,TOMA
FE=HERE/"piezas-fechas"; Y0=330; ORO=(255,198,88); ROJO=(255,58,50); VERDE=(60,222,120)
def luz(im,k): a=np.array(im).astype(float); a[...,:3]=np.clip(a[...,:3]*k,0,255); return Image.fromarray(a.astype("uint8"),"RGBA")
def pieza(n,k=1.4): im=luz(rgba(FE/f"{n}.png"),k); return im.crop(im.getbbox())
PL=HERE/"piezas-plantillas"; ROJO=(202,2,3); LOGO=rgba(HERE/'logo-nuevo/logo-pagina-oscuro.png')   # logo tal como está en tornillos-ferreteros.com
IC={k:rgba(PL/f"ico-{k}.png").resize((74,74),Image.LANCZOS) for k in("ws","web","lugar")}
TA=HERE/"piezas-taller"; NEG=(22,23,26); CLARO=(238,238,235)
def _tinte(im,f): a=np.array(im).copy(); a[...,:3]=f(a[...,:3].astype(int)); return Image.fromarray(a.astype("uint8"),"RGBA")
LOGOS=dict(n=LOGO,c=_tinte(LOGO,lambda p:np.where((p.min(-1)>120)[...,None],np.array(NEG),p)),r=_tinte(LOGO,lambda p:np.full_like(p,255)))
def liso(tema,col=None):   # fondo de un color con luz suave
    k0,k1=dict(n=((14,15,17),(58,59,64)),c=((228,228,224),(250,250,248)),r=((150,2,4),(214,10,10)))[tema] if not col else col; y,x=np.mgrid[0:1350,0:W]; g=np.clip(1-np.hypot((x-540)/900,(y-780)/760),0,1)[...,None]; k=np.array(k0)*(1-g)+np.array(k1)*g; fr=Image.new("RGB",(W,H),k0); fr.paste(Image.fromarray(k.astype("uint8")),(0,Y0)); return fr
def _corta(foto,w,h,cx=.5,cy=.5,z=1.0):
    im=Image.open(TA/foto).convert("RGB"); k=max(w/im.width,h/im.height)*z; im=im.resize((math.ceil(im.width*k),math.ceil(im.height*k)),Image.LANCZOS); x=int((im.width-w)*cx); y=int((im.height-h)*cy); return im.crop((x,y,x+w,y+h)).filter(ImageFilter.UnsharpMask(1.6,60,2))
def con_foto(foto,alto=400,cx=.5,cy=.5,z=1.0):   # panel de color arriba y foto real abajo
    fr=Image.new("RGB",(W,H),(14,15,17)); fr.paste(_corta(foto,W,1180-alto,cx,cy,z),(0,Y0+alto)); return fr
def a_sangre(foto,cx=.5,cy=.5,osc=235):   # foto completa, oscurecida arriba para el texto
    fr=Image.new("RGB",(W,H),(14,15,17)); fr.paste(_corta(foto,W,1350,cx,cy),(0,Y0)); m=Image.new("L",(1,1350)); [m.putpixel((0,i),int(osc*max(0,1-i/760)**.8)) for i in range(1350)]; fr.paste(Image.new("RGB",(W,1350),(10,10,12)),(0,Y0),m.resize((W,1350))); return fr
def ceja(fr,t,col): ImageDraw.Draw(fr).text((X0+3,Y0+92),t,font=ar(42,94,700),fill=col,anchor="ls")
def titulo(fr,L,y=124,mx=172,col=None,raya=False,base=WHITE):   # las palabras entre *asteriscos* van en color
    col=col or (202,2,3); L=[l.upper() for l in L]; n=tam([l.replace("*","") for l in L],mx,74,900); f=ar(n,74,900); d=ImageDraw.Draw(fr); y=Y0+y+n*.76
    for l in L:
        x=X0
        for i,p in enumerate(l.split("*")):
            d.text((x,y),p,font=f,fill=col if i%2 else base,anchor="ls"); x+=f.getlength(p)
        y+=n*.95
    y=y-n*.95+24
    if raya: d.rectangle((X0,y+3,X0+560,y+5),fill=col); d.rectangle((X0+440,y,X0+560,y+8),fill=col)
    return y-Y0+22
def bajada(fr,L,y,mx=47,col=(236,236,238)):
    n=tam(L,mx,92,600); f=ar(n,92,600); d=ImageDraw.Draw(fr)
    for i,l in enumerate(L): d.text((X0+3,Y0+y+n+i*n*1.28),l,font=f,fill=col,anchor="ls")
    return y+n*(1.28*len(L)+.2)
def pie(fr,tema="n",vende=False):   # logo siempre abajo a la izquierda; botón solo en las que venden
    d=ImageDraw.Draw(fr); l=LOGOS[tema].resize((430,int(LOGO.height*430/LOGO.width)),Image.LANCZOS)
    if tema=="n": d.rectangle((0,Y0+1180,W,Y0+1350),fill=(14,15,17))
    fr.paste(l,(X0,Y0+1263-l.height//2),l); tx=NEG if tema=="c" else WHITE
    if vende: d.rounded_rectangle((566,Y0+1212,W-X0,Y0+1318),16,fill=ROJO); d.text((594,Y0+1251),"Cotice por WhatsApp",font=ar(30,92,600),fill=WHITE,anchor="ls"); d.text((594,Y0+1303),"8370-4751",font=ar(56,84,900),fill=WHITE,anchor="ls")
    else: ic=IC["ws"] if tema!="r" else _tinte(IC["ws"],lambda p:np.where((p[...,1:2]>120),np.array((190,4,4)),255)); fr.paste(ic,(W-X0-74-292,Y0+1226),ic); d.text((W-X0,Y0+1286),"8370-4751",font=ar(62,76,900),fill=tx,anchor="rs")
def mono(fr,pose,x,y,sc,boca_="chica",t=.62,**k): return mascota(fr,t,pose,boca_,False,sc,x,Y0+y,9,0,1.24,**k)
def sombra(fr,x,y,w,h=46,a=120): q=Image.new("L",(W,H)); ImageDraw.Draw(q).ellipse((x-w/2,Y0+y-h/2,x+w/2,Y0+y+h/2),fill=a); fr.paste(Image.new("RGB",(W,H),(6,5,5)),(0,0),q.filter(ImageFilter.GaussianBlur(20)))
def pon(fr,im,x,y,ancho,rot=0): pega(fr,im,x,Y0+y,ancho/im.width,1,rot)
def pre(fr,A_,ancho,x,y): pon_pre(fr,A_,ancho,x,Y0+y)
def foto(fr,p,caja,w,h,x,y,rot=0):
    im=Image.open(HERE/p).convert("RGB"); im=im.crop(caja) if caja else im; k=max(w/im.width,h/im.height); im=im.resize((int(im.width*k)+1,int(im.height*k)+1),Image.LANCZOS); a,b=(im.width-w)//2,(im.height-h)//2; im=im.crop((a,b,a+w,b+h))
    m=Image.new("L",(w*2,h*2)); ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),70,fill=255); c=Image.new("RGBA",(w+120,h+120)); s=Image.new("L",c.size); ImageDraw.Draw(s).rounded_rectangle((60,74,w+60,h+74),36,fill=170); c.putalpha(s.filter(ImageFilter.GaussianBlur(24))); e=Image.new("RGBA",c.size); e.paste(im,(60,60),m.resize((w,h),Image.LANCZOS)); pega(fr,Image.alpha_composite(c,e),x,Y0+y,1,1,rot)
def lista(fr,L,y,paso=122,x=X0,w=ANCHO,n0=True):
    d=ImageDraw.Draw(fr)
    for i,(a,b) in enumerate(L):
        q=pastilla(w,paso-16,(28,31,35,238),26); fr.paste(q,(x,Y0+y+i*paso),q); yy=Y0+y+i*paso+(paso-16)/2; d.rounded_rectangle((x+16,yy-33,x+82,yy+33),16,fill=ORO); d.text((x+49,yy+2),str(i+1) if n0 else "•",font=ar(46,88,900),fill=(24,24,26),anchor="mm")
        d.text((x+106,yy-4),a,font=ar(46,88,800),fill=WHITE,anchor="ls"); d.text((x+106,yy+35),b,font=ar(32,90,500),fill=MUTE,anchor="ls")
def confeti(fr,n=60,sem=2,cols=(ORO,ROJO,WHITE)):
    random.seed(sem)
    for _ in range(n):
        x,y,s=random.uniform(0,W),Y0+random.uniform(470,1150),random.uniform(8,17); im=Image.new("RGBA",(60,60)); d=ImageDraw.Draw(im); d.polygon([(30+28*math.cos(math.pi/3*i),30+28*math.sin(math.pi/3*i)) for i in range(6)],fill=random.choice(cols)+(255,)); d.ellipse((19,19,41,41),fill=(0,0,0,0)); pega(fr,im,x,y,s/30,random.uniform(.5,1),random.uniform(0,60))
def sombrero(s):   # encima del casco
    im=pieza("sombrero",1.35); k=690/im.width; im=im.resize((690,int(im.height*k)),Image.LANCZOS).rotate(-5,Image.BICUBIC,expand=True); q=Image.new("RGBA",s.size); q.paste(im,(585-im.width//2,118)); a=q.getchannel("A"); s.paste(Image.composite(q.convert("RGB"),Image.new("RGB",q.size),a),(0,0),a); al=ImageChops.lighter(s.getchannel("A"),a); s.putalpha(al)
def boton(fr,t,y,x=X0):
    f=ar(42,84,800); w=int(f.getlength(t))+90; q=Image.new("RGBA",(w*2+100,168)); e=ImageDraw.Draw(q); e.polygon([(0,0),(w*2,0),(w*2-44,168),(0,168)],fill=ROJO+(255,)); e.polygon([(w*2+20,0),(w*2+44,0),(w*2,168),(w*2-24,168)],fill=ROJO+(255,)); q=q.resize((w+50,84),Image.LANCZOS); fr.paste(q,(x,Y0+y),q); ImageDraw.Draw(fr).text((x+36,Y0+y+43),t,font=f,fill=WHITE,anchor="lm")
def puntos(fr,L,y,x=X0,paso=62,mx=42):
    d=ImageDraw.Draw(fr)
    for i,t in enumerate(L): d.rectangle((x,Y0+y+i*paso-32,x+7,Y0+y+i*paso+6),fill=ROJO); d.text((x+26,Y0+y+i*paso),t,font=ar(mx,86,600),fill=WHITE,anchor="ls")
# ---------------- una función por imagen ----------------
# --- CONECTAR ---
AM=(255,204,84)
def ano_nuevo():
    fr=liso("r"); titulo(fr,["¡Feliz año!"],96,200); pon(fr,pieza("2027",1.5) if False else _dos27(),540,520,880); fr=mono(fr,"celebra",540,1165,.52,"abierta"); pie(fr,"r"); return fr
def _dos27():   # el cero rojo pasa a blanco para que resalte sobre rojo
    a=np.array(pieza("2027",1.5)).astype(float); r=(a[...,0]>1.9*a[...,1])&(a[...,2]<a[...,0]*.6)&(a[...,1]<120); g=a[...,0]/230; a[r,:3]=np.clip(g[r][:,None]*np.array((250,250,248)),0,255); return Image.fromarray(a.astype("uint8"),"RGBA")
def palmares():
    fr=liso("r"); titulo(fr,["¡Arrancó","Palmares!"],110); fr=mono(fr,"saludo",540,1170,.60,"abierta",extra=sombrero); pie(fr,"r"); return fr
def san_valentin():
    fr=liso("c"); ceja(fr,"14 de febrero",(110,112,118)); titulo(fr,["Cada tornillo","*tiene su tuerca*"],base=NEG); sombra(fr,540,1130,560,40,60); pon(fr,pieza("corazon",1.45),540,820,840); pie(fr,"c"); return fr
def clases():
    fr=liso("r"); ceja(fr,"1.º de marzo",WHITE); titulo(fr,["¡De vuelta","a clases!"]); pon(fr,pieza("lapiz",1.4),810,810,380); fr=mono(fr,"explica",330,1165,.58); pie(fr,"r"); return fr
def mujer():
    fr=liso("n",((226,214,244),(250,246,255))); ceja(fr,"8 de marzo · Día de la Mujer",(92,60,140)); titulo(fr,["Ellas también","*construyen el país*"],col=(112,44,190),base=(38,22,62)); sombra(fr,540,1075,760,60,70); pon(fr,pieza("casco",1.45),540,850,820); pie(fr,"c"); return fr
def san_jose():
    fr=liso("c"); ceja(fr,"19 de marzo · San José",(110,112,118)); titulo(fr,["¡Feliz día,","*carpinteros!*"],base=NEG); pon(fr,pieza("martillo",1.45),560,830,480); pie(fr,"c"); return fr
def semana_santa():
    fr=liso("n"); titulo(fr,["Semana Santa","en paz"]); sombra(fr,540,1130,380); pon(fr,pieza("cruz",1.7),540,820,360); pie(fr); return fr
def ingenieria():
    fr=a_sangre("calibre.jpg",.62,.5,150); ceja(fr,"4 de marzo · Día de la Ingeniería",WHITE); titulo(fr,["Gracias por","*medir dos veces*"],col=AM); pie(fr); return fr
# --- VENDER ---
def institucional():
    fr=con_foto("local.jpg",400,.42,.5); titulo(fr,["Su proyecto","*empieza aquí*"],70); pie(fr,"n",True); return fr
def varilla():
    fr=con_foto("corte.jpg",345,.62,.5); titulo(fr,["Varilla cortada","*a su medida*"],70); pie(fr,"n",True); return fr
def asesoria():
    fr=con_foto("equipo.jpg",400,.93,.95,1.30); titulo(fr,["¿No sabe cuál?","*Pregúntenos*"],70); pie(fr,"n",True); return fr
def platinas():
    fr=con_foto("pulido.jpg",400,.42,.3); titulo(fr,["Platinas","*según su plano*"],70); pie(fr,"n",True); return fr
def estructurales():
    fr=a_sangre("union.jpg",.52,.5); ceja(fr,"ASTM A325 y A490",WHITE); titulo(fr,["Estructurales","*en stock*"],col=AM); pie(fr,"n",True); return fr
def fabricacion():
    fr=con_foto("roscado.jpg",335,.60,.2); titulo(fr,["¿No lo encuentra?","*Se lo fabricamos*"],70); pie(fr,"n",True); return fr
# --- ENSEÑAR ---
def como_pedir():
    fr=liso("c"); titulo(fr,["Pida su tornillo","*con 5 datos*"],base=NEG); d=ImageDraw.Draw(fr)
    for i,a in enumerate(("Diámetro","Rosca","Largo","Grado","Cantidad")): yy=Y0+590+i*122; d.text((X0,yy),str(i+1),font=ar(84,80,900),fill=ROJO,anchor="ls"); d.text((X0+84,yy),a,font=ar(72,86,700),fill=NEG,anchor="ls")
    fr=mono(fr,"piensa",800,1165,.58); pie(fr,"c"); return fr
def anclajes():
    fr=liso("c"); titulo(fr,["El color","*dice el grado*"],base=NEG); d=ImageDraw.Draw(fr); va=rgba(HERE/"piezas-pernos/hilo-g.webp")
    for i,(q,g) in enumerate((("tip36","36"),("tip55","55"),("tip105","105"))):
        yy=Y0+580+i*190; h=138; k=h/422; p=rgba(HERE/f"piezas-pernos/{q}.webp").resize((int(90*k*2.2),h),Image.LANCZOS); b=va.resize((int(1566*k),h),Image.LANCZOS); fr.paste(p,(X0,yy),p); fr.paste(b,(X0+p.width,yy),b); d.text((W-X0,yy+96),f"Grado {g}",font=ar(80,78,800),fill=NEG,anchor="rs")
    pie(fr,"c"); return fr
def ocho_ocho():
    fr=liso("c"); titulo(fr,["¿Qué significa","*ese 8.8?*"],base=NEG); im=luz(rgba(sorted((HERE/"piezas-trivia/cabeza").glob("c*.png"))[-1]),1.25); im=im.crop(im.getbbox()); sombra(fr,560,1135,520,40,80); pon(fr,im,540,815,600); pie(fr,"c"); return fr
def arandela():
    fr=liso("c"); titulo(fr,["¿Con arandela","*o sin ella?*"],base=NEG); CO=sorted((HERE/"piezas-arandela/compara").glob("C*.png")); a=np.array(rgba(CO[-1])).astype("float32"); a[...,:3]*=a[...,3:]/255; pre(fr,a,1020,30,520); pie(fr,"c"); return fr
def unc_unf():
    fr=liso("c"); titulo(fr,["¿Rosca gruesa","*o rosca fina?*"],base=NEG); d=ImageDraw.Draw(fr)
    for i,(p,a,b) in enumerate((("unc","UNC","gruesa"),("unf","UNF","fina"))): y=560+i*300; foto(fr,f"piezas-plantillas/{p}.jpg",(4,8,404,178),640,266,X0+320,y+130); d.text((W-X0,Y0+y+128),a,font=ar(96,80,900),fill=ROJO,anchor="rs"); d.text((W-X0,Y0+y+190),b,font=ar(52,88,700),fill=NEG,anchor="rs")
    pie(fr,"c"); return fr
TODAS=dict([("2027-02-03-pregunte",asesoria),("2027-01-01-ano-nuevo",ano_nuevo),("2027-01-08-como-pedir",como_pedir),("2027-01-15-palmares",palmares),("2027-01-22-varilla-roscada",varilla),("2027-01-29-anclajes",anclajes),("2027-02-05-que-significa-8.8",ocho_ocho),("2027-02-12-platinas",platinas),("2027-02-14-amor-y-amistad",san_valentin),("2027-02-19-estructurales",estructurales),("2027-02-26-regreso-a-clases",clases),("2027-03-04-ingenieria",ingenieria),("2027-03-08-dia-de-la-mujer",mujer),("2027-03-12-arandela",arandela),("2027-03-19-san-jose",san_jose),("2027-03-24-semana-santa",semana_santa),("2027-02-24-fabricacion",fabricacion),("2027-01-06-resolvemos-proyectos",institucional),("2027-03-31-unc-y-unf",unc_unf)])
if __name__=="__main__":
    O=pathlib.Path(sys.argv[1]); O.mkdir(parents=True,exist_ok=True)
    from multiprocessing import Pool
    def _f(n): TODAS[n]().crop((0,Y0,W,Y0+1350)).save(O/f"{n}.png")
    with Pool(4) as p: p.map(_f,sys.argv[2:] or list(TODAS))
