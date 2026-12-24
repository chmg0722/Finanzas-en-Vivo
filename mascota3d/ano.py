"""Saludo de Año Nuevo. Uso: python3 ano.py salida.mp4 | salida.png t1,t2,..."""
import random
import animador as A
from animador import *
N=HERE/"piezas-ano"; Wd=json.load(open(N/"words.json")); CH=json.load(open(N/"chars.json")); OFF=.45; VEND=CH[-1][2]+.1; DUR=round(OFF+VEND+3.4,2); T=lambda i:Wd[i][1]; BEAT=60/106*2
def luz(im,k): a=np.array(im).astype(float); a[...,:3]=np.clip(a[...,:3]*k,0,255); return Image.fromarray(a.astype("uint8"),"RGBA")
# ---- noche: la construcción desenfocada detrás y la mesa del taller adelante ----
_e=Image.open(HERE/"piezas-plantillas/edificio.jpg").convert("RGB").crop((90,0,330,240)).resize((1330,1330),Image.LANCZOS).filter(ImageFilter.GaussianBlur(26)).crop((125,0,1205,1330)); _a=np.array(BG).astype("float32")*np.array((.52,.51,.51),"float32"); _b=np.array(_e).astype("float32"); _g=_b.mean(-1,keepdims=True); _b=_g*np.array((.25,.25,.26),"float32"); _s=np.linspace(0,1,1330)[:,None,None]; _b=_b*(.45+.75*_s)+np.array((12,12,14),"float32")+np.array((92,2,3),"float32")*_s**2.4   # noche negra con resplandor rojo en el horizonte
_m=np.clip((1330-np.arange(1330))/150,0,1)[:,None,None]; BGN=_a.copy(); BGN[:1330]=_b*_m+_a[:1330]*(1-_m); BGN=np.clip(BGN,0,255)
# ---- fuegos artificiales ----
random.seed(21); COL=[(255,240,228),(255,34,26),(255,255,255),(255,60,46),(236,20,16)]; G0=OFF+T(6)
FU=[(G0+.02,540,560,1.25,0),(G0+.22,220,430,1.0,1),(G0+.40,870,420,1.0,3)]; _t=G0+1.0
while _t<DUR-.9: FU.append((_t,random.choice([random.uniform(90,330),random.uniform(750,990)]),random.uniform(260,900),random.uniform(.6,1.0),random.randrange(5))); _t+=random.uniform(.42,.78)
FU=[f+([(random.uniform(0,6.283),random.uniform(.55,1.0)) for _ in range(64)],) for f in FU]
_y,_x=np.mgrid[-7:8,-7:8]; PT=np.clip(1-np.hypot(_x,_y)/7,0,1)**2.2; _y,_x=np.mgrid[-90:91,-90:91]; HL=np.clip(1-np.hypot(_x,_y)/90,0,1)**2
def suma(L,g,x,y,c):
    h=g.shape[0]//2; x,y=int(x),int(y); x0,y0,x1,y1=max(0,x-h),max(0,y-h),min(540,x+h+1),min(720,y+h+1)
    if x1>x0 and y1>y0: L[y0:y1,x0:x1]+=g[y0-y+h:y1-y+h,x0-x+h:x1-x+h,None]*c
def fuegos(t):
    L=np.zeros((720,540,3),"float32")
    for t0,x,y,s,k,P in FU:
        u=t-t0; c=np.array(COL[k],"float32")
        if -.55<u<0: q=-u/.55; suma(L,PT,x/2,(y+q*620)/2,c*.8); continue
        if not 0<=u<1.9: continue
        a=max(0,1-u/1.9)**1.3; suma(L,HL,x/2,y/2,c*.55*max(0,1-u/.5))
        for i,(g,r) in enumerate(P):
            for j in range(4):
                w=u-j*.045
                if w>0: R=330*s*r*(1-math.exp(-3.2*w)); suma(L,PT,(x+R*math.cos(g))/2,(y+R*math.sin(g)+95*w*w)/2,1.9*c*a*(1-.24*j)*(.75+.25*math.sin(u*26+i*2.4)))
    return L
def fondo(t):
    B=BGN.copy(); L=fuegos(t)
    if L.max()>1: k=np.array(Image.fromarray(np.clip(L,0,255).astype("uint8")).resize((1080,1440),Image.BILINEAR)).astype("float32"); B[:1440]=255-(255-B[:1440])*(1-k/255)
    u=t-G0
    if 0<=u<.5: B+=(255-B)*.32*(1-u/.5)**2
    return Image.fromarray(np.clip(B,0,255).astype("uint8"))
def _tq(r,c):
    im=Image.new("RGBA",(r*8,r*8)); d=ImageDraw.Draw(im); d.polygon([(r*4+r*3.7*math.cos(math.pi/3*i),r*4+r*3.7*math.sin(math.pi/3*i)) for i in range(6)],fill=c+(255,)); d.ellipse((r*2.2,r*2.2,r*5.8,r*5.8),fill=(0,0,0,0)); return im.resize((r*2,r*2),Image.LANCZOS)
TQ=[_tq(r,c) for r in(10,14) for c in(WHITE,ACC,MUTE)]; CO=[(random.randrange(6),random.uniform(0,W),random.uniform(0,2600),random.uniform(170,300),random.uniform(0,360),random.uniform(-160,160)) for _ in range(20)]
def confeti(fr,t):
    u=t-G0
    if u<=0: return
    for k,x,y,v,a,g in CO:
        yy=(y+v*u)-2600 if y+v*u<2600 else (y+v*u)%2100-90
        if y+v*u<2600: yy=y+v*u-2620
        if yy>-60: pega(fr,TQ[k],x+30*math.sin(u*1.3+a),yy,1,.9,a+g*u)
def blanco(im):   # las cifras doradas pasan a blanco; la tuerca del cero queda roja
    a=np.array(im).astype("float32"); r,g,b=a[...,0],a[...,1],a[...,2]; m=(np.clip((r-b-12)/20,0,1)*np.clip((g/np.maximum(r,1)-.17)/.08,0,1))[...,None]; a[...,:3]=a[...,:3]*(1-m)+np.maximum(r,g)[...,None]*m; return Image.fromarray(a.astype("uint8"),"RGBA")
N27=luz(blanco(rgba(HERE/"piezas-fechas/2027.png")),1.5); N27=N27.crop(N27.getbbox())
SEG=[(0,"saludo"),(T(1)-.1,"senala"),(T(6)-.06,"celebra"),(T(11)-.05,"explica"),(T(16)-.05,"principal"),(T(18)-.05,"pulgar"),(T(20)-.05,"explica"),(T(25)-.05,"celebra"),(T(27)-.05,"principal"),(T(32)-.05,"saludo"),(T(41)-.05,"celebra"),(VEND+.4,"saludo")]; PAR=[T(9),T(13),T(23),T(29),T(37),VEND+1.4]
def persona(fr,t,v):
    i=max(j for j,(a,_) in enumerate(SEG) if v>=a or j==0); t0,p=SEG[i]; m=boca(CH,v) if 0<=v<VEND else "cerrada" if v<0 else "chica"; e=back((t-.05)/.5); br=0
    for k in(6,41):
        u=v-T(k)
        if 0<=u<1.1: br=150*abs(math.sin(u*math.pi/.55))*(1-u/1.4)
    return mascota(fr,t,p,m,p!="pulgar" and any(0<=v-b<.125 for b in PAR),.58,540,1665+(1-e)*600-br,v-t0 if i else 9,0,BEAT)
def cuenta(fr,v):
    for i in range(1,6):
        a,b=T(i)-.06,T(i+1)-.08
        if a<=v<b+.16:
            u=v-a; o=1-ease((v-b)/.16); s=(1.55-.55*ease(u/.26))*(1+.05*u); n=int(560*s); f=ar(n,96,900); q=Image.new("RGBA",(1080,980)); d=ImageDraw.Draw(q); d.text((548,502),str(6-i),font=f,fill=(0,0,0,130),anchor="mm"); q=q.filter(ImageFilter.GaussianBlur(14)); d=ImageDraw.Draw(q); d.text((540,490),str(6-i),font=f,fill=WHITE,anchor="mm")
            r=250+u*330; k=max(0,1-u/.8); d.ellipse((540-r,490-r,540+r,490+r),outline=(222,16,14,int(235*k)),width=13); q.putalpha(q.getchannel("A").point(lambda p:int(p*o*min(1,u/.08)))); fr.paste(q,(0,130),q)
def textos(fr,v):
    G=[(0,1,[("¿Listos?",0)],190,(0,)),(6,11,[("¡Feliz",6),("año nuevo,",7),("Costa Rica!",9)],150,(7,8)),(11,18,[("Que el 2027",11),("venga firme...",16)],138,(17,)),(18,20,[("bien",18),("apretado...",19)],150,(19,)),(20,27,[("¡y sin que",20),("le falte",23),("un tornillo!",25)],142,(26,)),(27,32,[("¡Gracias por",27),("construir",29),("con nosotros!",30)],142,(27,)),(32,41,[("De parte de toda",32),("la familia de",36)],112,(37,))]
    for a,b,L,z,h in G: titular(fr,v,T,T(a)-(.1 if a==0 else 0),T(b)-.22,L,236,z,h)
    b=T(41)-.22
    if T(39)-.15<=v<b+.25: pon_logo(fr,492,ease((v-T(39)+.12)/.6),suave((v-T(40)+.1)/.6),1-ease((v-b)/.25))
    y=236+242*ease((v-VEND-.1)/.55); titular(fr,v,T,T(41),99,[("¡Próspero",41),("año nuevo!",42)],y,150,(42,43))
    u=v-VEND-.35
    if u>0: pon_logo(fr,236,ease(u/.7),suave((u-.25)/.7))
def n2027(fr,v):
    a,b=T(13)-.08,T(18)-.2
    if a<=v<b+.3: e=back((v-a)/.5); pega(fr,N27,540,735-(1-e)*900+8*math.sin((v-a)*3),900/N27.width*(1-.2*inq((v-b)/.3)),1-ease((v-b)/.3),2*math.sin((v-a)*2.2))
def frame(t): v=t-OFF; fr=fondo(t); confeti(fr,t); n2027(fr,v); fr=persona(fr,t,v); cuenta(fr,v); textos(fr,v); return fr
ev=[("logo",.35),("golpe",OFF+T(6)),*[("whoosh",OFF+T(i)-.2) for i in(11,18,27,32)],("golpe",OFF+T(13)+.25),("recibe",OFF+T(19)),("recibe",OFF+T(26)),("logo",OFF+T(40)),("recibe",OFF+T(41)),("logo",OFF+VEND+.5)]
if __name__=="__main__":
    mus=N/"mus.wav"
    if not mus.exists() or len(sys.argv)<3: subprocess.run([sys.executable,str(HERE/"musica_ano.py"),str(mus),str(DUR),",".join(f"{OFF+T(i):.3f}" for i in range(1,6)),f"{G0:.3f}"],check=True)
    exporta(frame,sys.argv[1],DUR,N/"voz.wav",OFF,mus,DUR,ev,dict(whoosh=.16,logo=.28,recibe=.28,golpe=.42),sys.argv[2] if len(sys.argv)>2 else None)
