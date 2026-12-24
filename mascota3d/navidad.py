"""Saludo de Navidad. Uso: python3 navidad.py salida.mp4 | salida.png t1,t2,... | --imagen salida.png"""
import random
import animador as A
from animador import *
N=HERE/"piezas-navidad"; Wd=json.load(open(N/"words.json")); CH=json.load(open(N/"chars.json")); OFF=.35; VEND=CH[-1][2]+.1; DUR=round(OFF+VEND+3.4,2); T=lambda i:Wd[i][1]; BEAT=60/(60*71.4/DUR)*2;   # la mascota se mece con el villancico
random.seed(12)
def luz(im,k): a=np.array(im).astype(float); a[...,:3]=np.clip(a[...,:3]*k,0,255); return Image.fromarray(a.astype("uint8"),"RGBA")
# ---- gorro sobre el casco: lienzo 400 px más alto que las poses ----
_sp=A.sprite; EX=400; GO=luz(rgba(N/"gorro.png"),1.32); _ga=GO.getchannel("A"); _gp=Image.composite(GO.convert("RGB"),Image.new("RGB",GO.size),_ga); _c={}
def sprite(*k):
    if k not in _c:
        s=_sp(*k); q=Image.new("RGBA",GO.size); q.paste(s,(0,EX)); a=q.getchannel("A"); rgb=ImageChops.add(Image.composite(Image.new("RGB",q.size),q.convert("RGB"),_ga),_gp); rgb.putalpha(ImageChops.lighter(a,_ga)); _c[k]=rgb
    return _c[k]
A.sprite=sprite; A.AY=1284+EX
# ---- el taller de siempre, con luces blancas y rojas desenfocadas ----
_v=np.array(BG).astype(float)*np.array((1.05,1.0,.97)); BGN=np.clip(_v,0,255).astype("float32"); CAPA=[]
for q in range(3):
    L=Image.new("RGB",(W,H)); 
    for _ in range(9):
        x,y,r=random.uniform(-20,1100),random.uniform(0,1050),random.uniform(26,70); c=random.choice([(255,232,208),(255,232,208),(222,16,14),(222,16,14)]); k=random.uniform(.16,.34)*(1.5 if c[1]<50 else .85); C1=Image.new("L",(W,H)); d=ImageDraw.Draw(C1); d.ellipse((x-r,y-r,x+r,y+r),fill=int(255*k)); d.ellipse((x-r*.9,y-r*.9,x+r*.9,y+r*.9),fill=int(200*k)); L=ImageChops.add(L,Image.merge("RGB",[C1.point(lambda p,z=z:int(p*z/255)) for z in c]))
    CAPA.append(np.array(L.filter(ImageFilter.GaussianBlur(5))).astype("float32"))
def fondo(t): return Image.fromarray(np.clip(BGN+sum(c*(.72+.28*math.sin(t*1.7+i*2.1)) for i,c in enumerate(CAPA)),0,255).astype("uint8"))
# ---- arbolito ----
def orilla(im):   # la sombra se desvanece antes del corte lateral de la toma
    a=np.array(im).astype(float); x=np.arange(a.shape[1]); g=np.clip(np.minimum((x-135)/95,(988-x)/110),0,1); a[...,3]*=(g*g*(3-2*g))[None,:]; return Image.fromarray(a.astype("uint8"),"RGBA")
def plata(im):   # la estrella y las tuercas doradas pasan a acero, como el producto
    a=np.array(im).astype("float32"); r,g,b=a[...,0],a[...,1],a[...,2]; m=(np.clip((r-b-45)/40,0,1)*np.clip((g/np.maximum(r,1)-.50)/.08,0,1)*np.clip((1.0-g/np.maximum(r,1))/.05,0,1))[...,None]; q=np.maximum(np.maximum(r,g),b)[...,None]*.97; a[...,:3]=a[...,:3]*(1-m)+np.clip(q,0,250)*m; return Image.fromarray(a.astype("uint8"),"RGBA")
AR=[plata(neutro(orilla(borde(rgba(p))))) for p in sorted((N/"arbol").glob("A*.png"))]; LUZ=json.load(open(N/"luces.json"))
def _halo(r,c): y,x=np.mgrid[-r:r,-r:r]; g=np.clip(1-np.hypot(x,y)/r,0,1)**2.4; return (g[...,None]*np.array(c)).astype("float32")
HA=_halo(74,(255,214,170)); HE=_halo(170,(255,238,218))
def suma(fr,h,x,y,k):
    r=h.shape[0]//2; b=(int(x-r),int(y-r)); q=(max(0,b[0]),max(0,b[1]),min(W,b[0]+2*r),min(H,b[1]+2*r))
    if q[2]<=q[0] or q[3]<=q[1]: return
    c=np.array(fr.crop(q)).astype("float32"); g=h[q[1]-b[1]:q[3]-b[1],q[0]-b[0]:q[2]-b[0]]*k; fr.paste(Image.fromarray((255-(255-c)*(1-np.clip(g/255,0,1))).astype("uint8")),q[:2])
def arbol(fr,t,cx=785,py=1650,s=.86):
    f=min(len(AR)-1,int(t*FPS)); im=AR[f]; q=im.resize((int(1080*s),int(1440*s)),Image.LANCZOS); x0,y0=cx-540*s,py-1284*s; fr.paste(q,(int(x0),int(y0)),q)
    for i,(k,x,y) in enumerate(LUZ):
        on=ease((t*FPS-(2+k*2.6+6))/8)
        if on>0: suma(fr,HA,x0+x*s,y0+y*s,on*(.42+.34*math.sin(t*3.1+i*1.9)))
    on=ease((t*FPS-30)/8)
    if on>0: suma(fr,HE,x0+540*s,y0+305*s,on*(.42+.12*math.sin(t*2.2)))
# ---- tuerquitas que caen despacio, como nieve ----
def _tq(r,c):
    im=Image.new("RGBA",(r*8,r*8)); d=ImageDraw.Draw(im); d.polygon([(r*4+r*3.7*math.cos(math.pi/3*i),r*4+r*3.7*math.sin(math.pi/3*i)) for i in range(6)],fill=c+(255,)); d.ellipse((r*2.2,r*2.2,r*5.8,r*5.8),fill=(0,0,0,0)); return im.resize((r*2,r*2),Image.LANCZOS)
TQ=[_tq(8,WHITE),_tq(11,MUTE),_tq(15,WHITE)]; CAE=[(random.randrange(3),random.uniform(0,W),random.uniform(0,2100),random.uniform(55,120),random.uniform(0,360),random.uniform(-70,70),random.uniform(.25,.7)) for _ in range(34)]
def caen(fr,t):
    for k,x,y,v,a,g,o in CAE: pega(fr,TQ[k],x+22*math.sin(t*.9+a),(y+v*t)%2100-90,1,o*(.75+.25*math.sin(t*4+a)),a+g*t)
TAM=luz(rgba(N/"tamal.png"),1.38); TAM=TAM.crop(TAM.getbbox()); _q=np.array(TAM).astype(float); _g=_q[...,:3].mean(-1,keepdims=True); _q[...,:3]=np.clip((_g+(_q[...,:3]-_g)*.62)*np.array((1.10,1.0,.92)),0,255); TAM=Image.fromarray(_q.astype("uint8"),"RGBA")   # hoja soasada, menos verde plástico
TOR=rgba(D/"b0.png"); TOR=TOR.crop(TOR.getbbox())
SEG=[(0,"celebra"),(T(4)-.05,"explica"),(T(8)-.05,"principal"),(T(12)-.05,"saludo"),(T(14)-.05,"senala"),(T(24)-.05,"pulgar"),(T(31)-.05,"explica"),(T(39)-.05,"saludo"),(T(47)-.05,"pulgar"),(T(54)-.05,"saludo"),(T(63)-.05,"celebra"),(VEND+.3,"saludo")]; PAR=[T(5),T(10),T(17),T(21),T(33),T(43),T(57),VEND+1.4]
def persona(fr,t,v,ax=300,ay=1665,sc=.56):
    i=max(j for j,(a,_) in enumerate(SEG) if v>=a or j==0); t0,p=SEG[i]; m=boca(CH,v) if 0<=v<VEND else "cerrada" if v<0 else "chica"; e=back((t-.05)/.5)
    return mascota(fr,t,p,m,p!="pulgar" and any(0<=v-b<.125 for b in PAR),sc,ax,ay+(1-e)*600,v-t0 if i else 9,0,BEAT)
def chiquito(fr,t,v):   # el tornillito de la familia
    for a,b in((T(12)-.05,T(14)-.1),(T(59)-.1,99)):
        if a<=v<b+.3: u=v-a; fr=mascota(fr,t+.3,"celebra" if a>T(20) else "saludo","chica",.9<u%2.6<1.02,.25,560,1735+(1-back(u/.45))*520+inq((v-b)/.3)*520,u,0,BEAT/2)
    return fr
def textos(fr,v):
    G=[(0,4,[("¡Feliz",0),("Navidad,",1),("Costa Rica!",2)],138,(1,)),(4,8,[("Hoy guardamos",4),("las herramientas...",6)],132,(7,)),(8,14,[("y nos juntamos",8),("con la familia",11)],132,(13,)),
       (14,24,[("A cada cliente,",14),("a cada taller",17),("y a cada constructor",20)],132,(16,19,23)),(24,31,[("¡Gracias por",24),("confiar en nosotros",26),("este año!",29)],150,(24,)),
       (31,39,[("Que en su mesa",31),("no falte",35),("el tamal...",37)],134,(38,)),(39,47,[("que en su casa",39),("no falte",43),("la alegría...",45)],134,(46,)),(47,54,[("¡y que nunca",47),("le falte",50),("un tornillo!",52)],142,(53,)),(54,63,[("De parte de toda",54),("la familia de",58)],112,(59,))]
    for a,b,L,z,h in G: titular(fr,v,T,T(a) if a else 0,T(b)-.22,L,236,z,h)
    b=T(63)-.22
    if T(61)-.15<=v<b+.25: pon_logo(fr,492,ease((v-T(61)+.12)/.6),suave((v-T(62)+.1)/.6),1-ease((v-b)/.25))
    y=236+242*ease((v-VEND-.1)/.55); titular(fr,v,T,T(63),99,[("¡Felices fiestas,",63),("y pura vida!",65)],y,116,(66,67))
    u=v-VEND-.35
    if u>0: pon_logo(fr,236,ease(u/.7),suave((u-.25)/.7))
def tamal(fr,v):
    for im,a,b,k in((TAM,T(37)-.05,T(39)-.05,.64),(TOR,T(52)-.05,T(54)-.15,300/max(TOR.size))):
        if a<=v<b+.3: e=back((v-a)/.4); u=v-a; pega(fr,im,560,1395-18*abs(math.sin(u*3))+inq((v-b)/.3)*900,k*e,1,5*math.sin(u*3))
def frame(t):
    v=t-OFF; fr=fondo(t); arbol(fr,t); fr=persona(fr,t,v); caen(fr,t); tamal(fr,v); fr=chiquito(fr,t,v); textos(fr,v); return fr
def imagen(out):   # publicación 4:5
    t=3.0; fr=fondo(.6); arbol(fr,t,792,1572,.80); fr=mascota(fr,1.21,"celebra","abierta",False,.555,300,1576,9,0,BEAT); caen(fr,2)
    y0=352; _p=np.array(fr).astype("float32"); _p[y0+1130:y0+1350]*=np.linspace(1,.42,220)[:,None,None]; fr=Image.fromarray(_p.astype("uint8"))   # sombra suave para que el logo se lea
    f=ar(tam(["¡Feliz Navidad!"],200,86,900)-6,86,900); d=ImageDraw.Draw(fr); w=f.getlength("¡Feliz "); d.text((X0,y0+205),"¡Feliz ",font=f,fill=WHITE,anchor="ls"); q=fr.convert("RGBA"); bloque(q,X0+w+f.size*.075,X0+w+f.size*.075+f.getlength("Navidad!"),y0+205,f,"Navidad!"); fr=q.convert("RGB"); d=ImageDraw.Draw(fr); d.text((X0+w+f.size*.075,y0+205),"Navidad!",font=f,fill=WHITE,anchor="ls")
    g=ar(45,92,600); d.text((X0+3,y0+288),"Que no falten el tamal ni la alegría...",font=g,fill=WHITE,anchor="ls"); d.text((X0+3,y0+345),"¡y que nunca le falte un tornillo!",font=g,fill=WHITE,anchor="ls")
    k=.38; l=LG.resize((int(LG.width*k),int(LG.height*k)),Image.LANCZOS); fr.paste(l,(int(540-l.width/2),y0+1350-l.height-16),l); fr.crop((0,y0,W,y0+1350)).save(out)
ev=[*[("clink",.30+.11*i) for i in range(8)],("logo",1.32),*[("whoosh",OFF+T(i)-.2) for i in(4,14,31,54)],("recibe",OFF+T(13)),("logo",OFF+T(24)),("recibe",OFF+T(38)),("recibe",OFF+T(46)),("golpe",OFF+T(53)),("recibe",OFF+T(59)),("logo",OFF+T(62)),("logo",OFF+VEND+.5)]
if __name__=="__main__":
    if sys.argv[1]=="--imagen": imagen(sys.argv[2])
    else:
        mus=N/"villancico.wav"
        if not mus.exists() or len(sys.argv)<3: subprocess.run([sys.executable,str(HERE/"villancico.py"),str(mus),str(DUR)],check=True)
        exporta(frame,sys.argv[1],DUR,N/"voz.wav",OFF,mus,DUR,ev,dict(whoosh=.16,clink=.16,logo=.30,recibe=.28,golpe=.38),sys.argv[2] if len(sys.argv)>2 else None)
