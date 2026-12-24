"""Imágenes 4:5 del plan de publicaciones. Uso: python3 imagenes.py CARPETA [nombre ...]"""
import random
import animador as A
from animador import *
from cabezas import CAB,TOMA
FE=HERE/"piezas-fechas"; Y0=330; ORO=(255,198,88); ROJO=(255,58,50); VERDE=(60,222,120)
def luz(im,k): a=np.array(im).astype(float); a[...,:3]=np.clip(a[...,:3]*k,0,255); return Image.fromarray(a.astype("uint8"),"RGBA")
def pieza(n,k=1.4): im=luz(rgba(FE/f"{n}.png"),k); return im.crop(im.getbbox())
PL=HERE/"piezas-plantillas"; ROJO=(202,2,3); LOGO=rgba(HERE/'logo-nuevo/logo-pagina-oscuro.png')   # logo tal como está en tornillos-ferreteros.com
IC={k:rgba(PL/f"ico-{k}.png").resize((74,74),Image.LANCZOS) for k in("ws","web","lugar")}
def fondo(fecha=None,foto=None,caja=None,yi=700,yd=560,col=ROJO,claro=1.0):
    """Fondo limpio de la marca: negro con luz suave, o una sola foto bajo la diagonal roja."""
    y,x=np.mgrid[0:1350,0:W]; g=np.clip(1-np.hypot((x-540)/760,(y-800)/620),0,1)[...,None]**1.5; k=np.array([14,15,17])+g*np.array([46,47,51]); fr=Image.new("RGB",(W,H),(14,15,17)); fr.paste(Image.fromarray(k.astype("uint8")),(0,Y0)); d=ImageDraw.Draw(fr)
    if foto:
        h=1180-yd; im=Image.open(HERE/foto if "/" in foto else PL/foto).convert("RGB"); im=im.crop(caja) if caja else im; k=max(W/im.width,h/im.height); im=im.resize((int(im.width*k)+1,int(im.height*k)+1),Image.LANCZOS); x,y=(im.width-W)//2,(im.height-h)//2; im=Image.fromarray(np.clip(np.array(im.crop((x,y,x+W,y+h)))*claro,0,255).astype("uint8")); d.rectangle((0,Y0,W,Y0+1350),fill=(14,15,17))
        m=Image.new("L",(W*2,h*2)); ImageDraw.Draw(m).polygon([(0,(yi-yd)*2),(W*2,0),(W*2,h*2),(0,h*2)],fill=255); fr.paste(im,(0,Y0+yd),m.resize((W,h),Image.LANCZOS)); q=Image.new("RGBA",(W*2,2700)); ImageDraw.Draw(q).polygon([(0,yi*2-14),(W*2,yd*2-14),(W*2,yd*2+4),(0,yi*2+4)],fill=col+(255,)); q=q.resize((W,1350),Image.LANCZOS); fr.paste(q,(0,Y0),q)
    if fecha: d.text((X0+3,Y0+78),fecha,font=ar(40,96,700),fill=(176,178,184),anchor="ls")
    return fr
def titulo(fr,L,y=124,mx=172,col=None,raya=False):   # las palabras entre *asteriscos* van en color
    col=col or (202,2,3); L=[l.upper() for l in L]; n=tam([l.replace("*","") for l in L],mx,74,900); f=ar(n,74,900); d=ImageDraw.Draw(fr); y=Y0+y+n*.76
    for l in L:
        x=X0
        for i,p in enumerate(l.split("*")):
            d.text((x,y),p,font=f,fill=col if i%2 else WHITE,anchor="ls"); x+=f.getlength(p)
        y+=n*.95
    y=y-n*.95+24
    if raya: d.rectangle((X0,y+3,X0+560,y+5),fill=col); d.rectangle((X0+440,y,X0+560,y+8),fill=col)
    return y-Y0+22
def bajada(fr,L,y,mx=47,col=(236,236,238)):
    n=tam(L,mx,92,600); f=ar(n,92,600); d=ImageDraw.Draw(fr)
    for i,l in enumerate(L): d.text((X0+3,Y0+y+n+i*n*1.28),l,font=f,fill=col,anchor="ls")
    return y+n*(1.28*len(L)+.2)
def pie(fr,tel=True):   # solo el logo y el teléfono
    l=LOGO.resize((430,int(LOGO.height*430/LOGO.width)),Image.LANCZOS); d=ImageDraw.Draw(fr); d.rectangle((0,Y0+1180,W,Y0+1350),fill=(14,15,17)); fr.paste(l,(X0,Y0+1263-l.height//2),l); fr.paste(IC["ws"],(W-X0-74-292,Y0+1226),IC["ws"]); d.text((W-X0,Y0+1286),"8370-4751",font=ar(62,76,900),fill=WHITE,anchor="rs")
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
def ano_nuevo():
    fr=fondo(); titulo(fr,["¡Feliz año!"],96,200); confeti(fr,16,6); pon(fr,pieza("2027",1.5),540,520,860); fr=mono(fr,"celebra",540,1160,.50,"abierta"); pie(fr); return fr
def como_pedir():
    fr=fondo(); y=titulo(fr,["¿Cómo pedir","*un tornillo?*"]); d=ImageDraw.Draw(fr)
    for i,a in enumerate(("Diámetro","Rosca","Largo","Grado","Cantidad")): yy=Y0+590+i*122; d.text((X0,yy),str(i+1),font=ar(84,80,900),fill=(202,2,3),anchor="ls"); d.text((X0+84,yy),a,font=ar(72,86,700),fill=WHITE,anchor="ls")
    fr=mono(fr,"piensa",800,1160,.58); pie(fr); return fr
def palmares():
    fr=fondo(); titulo(fr,["¡Arrancó","*Palmares!*"]); fr=mono(fr,"saludo",540,1165,.58,"abierta",extra=sombrero); pie(fr); return fr
def varilla():
    fr=fondo(); y=titulo(fr,["Varilla roscada","*a su medida*"]); foto(fr,"piezas/barras.jpg",None,W-2*X0,680,540,830); pie(fr); return fr
def anclajes():
    fr=fondo(); titulo(fr,["El color","*dice el grado*"]); d=ImageDraw.Draw(fr); va=rgba(HERE/"piezas-pernos/hilo-g.webp")
    for i,(t,g) in enumerate((("tip36","36"),("tip55","55"),("tip105","105"))):
        yy=Y0+590+i*190; h=128; k=h/422; p=rgba(HERE/f"piezas-pernos/{t}.webp").resize((int(90*k*2),h),Image.LANCZOS); b=va.resize((int(1566*k),h),Image.LANCZOS); fr.paste(p,(X0,yy),p); fr.paste(b,(X0+p.width,yy),b); d.text((W-X0,yy+90),f"Grado {g}",font=ar(80,78,800),fill=WHITE,anchor="rs")
    pie(fr); return fr
def ocho_ocho():
    fr=fondo(); titulo(fr,["¿Qué significa","*8.8?*"]); im=luz(rgba(sorted((HERE/"piezas-trivia/cabeza").glob("c*.png"))[-1]),1.45); im=im.crop(im.getbbox()); pon(fr,im,540,820,590); pie(fr); return fr
def platinas():
    fr=fondo(None,"piezas/tarima.jpg",yi=600,yd=470); titulo(fr,["Platinas","*a la medida*"]); pie(fr); return fr
def san_valentin():
    fr=fondo("14 de febrero"); titulo(fr,["Cada tornillo","*tiene su tuerca*"]); pon(fr,pieza("corazon",1.45),540,830,820); pie(fr); return fr
def estructurales():
    fr=fondo(); titulo(fr,["Estructurales","*en stock*"]); pega(fr,CAB["A325"][-1],285,Y0+830,.60); pega(fr,CAB["A490"][-1],800,Y0+830,.60); pie(fr); return fr
def clases():
    fr=fondo("1.º de marzo"); titulo(fr,["De vuelta","*a clases*"]); pon(fr,pieza("lapiz",1.4),810,800,390); fr=mono(fr,"explica",330,1160,.58); pie(fr); return fr
def ingenieria():
    fr=fondo("4 de marzo","edificio.jpg",(60,0,360,240),yi=640,yd=510); titulo(fr,["Día de la","*Ingeniería*"]); fr=mono(fr,"saludo",540,1176,.56); pie(fr); return fr
def mujer():
    fr=fondo("8 de marzo"); titulo(fr,["Día de","*la mujer*"],col=(178,122,255)); sombra(fr,540,1060,700); pon(fr,pieza("casco",1.45),540,850,800); pie(fr); return fr
def arandela():
    fr=fondo(); titulo(fr,["¿Con arandela","*o sin ella?*"]); CO=sorted((HERE/"piezas-arandela/compara").glob("C*.png")); a=np.array(rgba(CO[-1])).astype("float32"); a[...,:3]*=a[...,3:]/255; pre(fr,a,1020,30,520); pie(fr); return fr
def san_jose():
    fr=fondo("19 de marzo"); titulo(fr,["Día de","*San José*"]); pon(fr,pieza("martillo",1.45),560,830,480); pie(fr); return fr
def semana_santa():
    fr=fondo(); titulo(fr,["Semana Santa","*en paz*"]); sombra(fr,540,1130,380); pon(fr,pieza("cruz",1.7),540,820,360); pie(fr); return fr
def institucional():
    fr=fondo(None,"bodega.jpg",(150,150,787,740),yi=720,yd=590); titulo(fr,["No vendemos","solo tornillos.","*Resolvemos proyectos*"],106,140); pie(fr); return fr
def fabricacion():
    fr=fondo(None,"fabrica.jpg",yi=600,yd=470); titulo(fr,["Fabricación","*a la medida*"]); pie(fr); return fr
def unc_unf():
    fr=fondo(); titulo(fr,["¿Rosca gruesa","*o rosca fina?*"]); d=ImageDraw.Draw(fr)
    for i,(p,a) in enumerate((("unc","UNC · gruesa"),("unf","UNF · fina"))): y=580+i*300; foto(fr,f"piezas-plantillas/{p}.jpg",(4,8,404,178),W-2*X0-380,260,X0+(W-2*X0-380)//2,y+110); d.text((W-X0-350,Y0+y+132),a,font=ar(60,80,800),fill=WHITE,anchor="ls")
    pie(fr); return fr
TODAS=dict([("2027-01-01-ano-nuevo",ano_nuevo),("2027-01-08-como-pedir",como_pedir),("2027-01-15-palmares",palmares),("2027-01-22-varilla-roscada",varilla),("2027-01-29-anclajes",anclajes),("2027-02-05-que-significa-8.8",ocho_ocho),("2027-02-12-platinas",platinas),("2027-02-14-amor-y-amistad",san_valentin),("2027-02-19-estructurales",estructurales),("2027-02-26-regreso-a-clases",clases),("2027-03-04-ingenieria",ingenieria),("2027-03-08-dia-de-la-mujer",mujer),("2027-03-12-arandela",arandela),("2027-03-19-san-jose",san_jose),("2027-03-24-semana-santa",semana_santa),("2027-02-24-fabricacion",fabricacion),("2027-01-06-resolvemos-proyectos",institucional),("2027-03-31-unc-y-unf",unc_unf)])
if __name__=="__main__":
    O=pathlib.Path(sys.argv[1]); O.mkdir(parents=True,exist_ok=True)
    from multiprocessing import Pool
    def _f(n): TODAS[n]().crop((0,Y0,W,Y0+1350)).save(O/f"{n}.png")
    with Pool(4) as p: p.map(_f,sys.argv[2:] or list(TODAS))
