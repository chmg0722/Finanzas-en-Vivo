"""Anuncio vertical de pernos de anclaje. Uso: python3 montar_pernos.py piezas salida.mp4 [t1,t2,... para solo fotos de prueba]"""
import json,sys,math,subprocess,pathlib
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D=pathlib.Path(sys.argv[1]); OUT=sys.argv[2]; HERE=pathlib.Path(__file__).resolve().parent; N=HERE/"piezas-pernos"; D3=N/"columna"
W,H,FPS,OFF=1080,1920,24,.10
RED,INK=(205,6,6),(24,26,27)
FD="/usr/share/fonts/opentype/inter/"; font=lambda s,w="ExtraBold":ImageFont.truetype(f"{FD}InterDisplay-{w}.otf",s)
CH=json.load(open(N/"chars.json")); WD=json.load(open(N/"words.json")); VEND=CH[-1][2]; MUS=30.92; DUR=round(VEND+OFF+3.75,2)
TB=lambda i:WD[29+i][1]  # frase de la barra lisa: Y0 en1 barra2 lisa3 grado4 cuarenta5 y6 sesenta7
TA=lambda i:WD[i+(8 if i>=29 else 0)][1]      # inicio (s) de la palabra i, parte nueva (sin contar la barra lisa)
T=lambda i:WD[i+24][1]   # lo mismo en el final compartido con el primer anuncio (i>=20)
rgba=lambda p:Image.open(p).convert("RGBA")
P={p:rgba(HERE/f"transparente/{p}.png") for p in("principal","saludo","pulgar","senala")}
import numpy as np
def borde(im):   # difumina la sombra del piso antes de llegar al borde de la pieza
    a=np.array(im).astype(float); h,w=a.shape[:2]; x=np.minimum(np.arange(w),w-1-np.arange(w))/230; y=(h-1-np.arange(h))/110
    e=np.clip(np.minimum(x[None,:],y[:,None]),0,1); e=e*e*(3-2*e); al=a[...,3]; k=np.clip((al-150)/70,0,1); a[...,3]=al*(k+(1-k)*e); return Image.fromarray(a.astype("uint8"),"RGBA")
P={k:borde(v) for k,v in P.items()}
F=(400,375); M={m:rgba(D/f"m_{m}.png") for m in("cerrada","chica","media","abierta","o")}; BL=rgba(D/"parpadeo.png"); HAND=[rgba(D/f"mano_{i}.png") for i in range(4)]
def soft(w,h,f=9):
    m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rectangle((f,f,w-f,h-f),fill=255); return m.filter(ImageFilter.GaussianBlur(f/2.2))
def put(base,crop,org,box,f=9):
    x0,y0,x1,y1=box; base.paste(crop.crop((x0-org[0],y0-org[1],x1-org[0],y1-org[1])),(x0,y0),soft(x1-x0,y1-y0,f))
MB,EB=(440,546,704,662),(420,378,726,560)
def mouth(t):
    for c,a,b in CH:
        if a<=t<b:
            c=c.lower()
            if c in"aá":return"abierta"
            if c in"eé":return"media"
            if c in"oóuú":return"o"
            if c in"mbp .,!?¡¿":return"cerrada"
            return"chica"
    return None
cache={}
def sprite(pose,m,blink,hand):
    k=(pose,m,blink,hand)
    if k not in cache:
        s=P[pose].copy()
        if hand is not None: s.paste(HAND[hand].crop((0,8,392,452)),(0,408))
        if blink and pose!="pulgar": put(s,BL,F,EB)
        if m: put(s,M[m],F,(440,554,704,662),3) if blink or pose=="pulgar" else put(s,M[m],F,MB)
        r,g,b,a=s.split(); z=Image.new("L",s.size,0); pm=Image.composite(s.convert("RGB"),Image.new("RGB",s.size),a); pm.putalpha(a); cache[k]=pm
    return cache[k]
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def back(x): x=min(1,max(0,x)); return 1+2.2*(x-1)**3+1.2*(x-1)**2
SEG=[(0,"senala"),(TA(9)-.05,"principal"),(TA(13)-.05,"senala"),(TA(19)-.05,"principal"),(TB(0)-.05,"pulgar"),(TB(4)-.05,"principal"),(TA(29)-.05,"senala"),(TA(32)-.05,"principal"),(TA(33)-.05,"pulgar"),(T(20)-.05,"principal"),(T(25)-.05,"senala"),(T(35)-.05,"pulgar"),(T(43)-.05,"saludo"),(VEND+.12,"pulgar")]
BEAT=.4225*.9425*DUR/MUS  # duración de un tiempo de la música
AX,AY=555,1284
def char(fr,t):
    v=t-OFF; i=max(j for j,(a,_) in enumerate(SEG) if v>=a or j==0); t0,pose=SEG[i]; d=v-t0
    m=mouth(math.floor((v+.03)*12)/12) if v<VEND else None
    if v<0 or(0<=v<VEND and m is None): m="cerrada"
    hand=None
    if pose=="saludo": q=math.sin(v*2*math.pi*1.7); hand=0 if q<-.75 else 1 if q<-.25 else None if q<.25 else 2 if q<.75 else 3
    blink=any(0<=v-b<.125 for b in(TA(12)+.6,TA(19)+.1,TA(29)-.1,T(22),T(29),T(44)))
    s=sprite(pose,m,blink,hand)
    k=(.7+.3*ease((v-TA(13)+.1)/.3))*(1-ease((v-T(43)+.1)/.25)*(1-ease((v-VEND-.1)/.25))); sc=1-.42*k; ax=555-15*k; ay=1284+360-(9*abs(math.sin(math.pi*t/BEAT)) if v>TA(9) else 0)
    q=ease((v-TA(9)+.08)/.34)   # primero se asoma desde abajo, luego pasa al centro
    if q<1: e=back((t-.12)/.42); sc=.62+(sc-.62)*q; ax=235+(ax-235)*q; ay=(2160+(1-e)*700)*(1-q)+ay*q
    pop=.08*math.exp(-d*9)*math.cos(d*22) if i else 0
    talk=.010 if m in("abierta","o") else 0
    sy=sc*(1+.006*math.sin(t*3.4)-pop+talk); sx=sc*(1-.004*math.sin(t*3.4)+pop*.7-talk*.5); r=math.radians(1.3*math.sin(t*2.6)+(1.2 if pose=="senala" else 0)); c,n=math.cos(r),math.sin(r)
    A=(c/sx,n/sx,AX-(ax*c+ay*n)/sx,-n/sy,c/sy,AY-(-ax*n+ay*c)/sy)
    q=s.transform((W,H),Image.AFFINE,A,Image.BICUBIC); a=q.getchannel("A"); from PIL import ImageChops
    bg=Image.composite(Image.new("RGB",(W,H)),fr,a); return ImageChops.add(bg,q.convert("RGB"))
def card(w,h,img,pad=0,fit=False):
    c=Image.new("RGBA",(w+60,h+60)); sh=Image.new("RGBA",c.size); ImageDraw.Draw(sh).rounded_rectangle((30,38,30+w,38+h),26,fill=(0,0,0,90)); c=sh.filter(ImageFilter.GaussianBlur(12))
    b=Image.new("RGB",(w,h),"white"); r=(min if fit else max)((w-2*pad)/img.width,(h-2*pad)/img.height); i=img.resize((round(img.width*r),round(img.height*r)),Image.LANCZOS); b.paste(i,((w-i.width)//2,(h-i.height)//2))
    mk=Image.new("L",(w,h),0); ImageDraw.Draw(mk).rounded_rectangle((0,0,w-1,h-1),26,fill=255); c.paste(b,(30,30),mk); return c
def show(fr,im,cx,cy,s,a=1):
    if s<=.02 or a<=0: return
    q=im if abs(s-1)<.004 else im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.BICUBIC)
    if a<1: q=q.copy(); q.putalpha(q.getchannel("A").point(lambda v:int(v*a)))
    fr.paste(q,(int(cx-q.width/2),int(cy-q.height/2)),q)

# ---------- gráfica ----------
_f={}
def ar(size,wd=88,wg=800):   # Archivo variable: (peso, ancho)
    k=(size,wd,wg)
    if k not in _f:
        f=ImageFont.truetype(str(HERE/"fuentes/Archivo.ttf"),size); ax=[x["name"] for x in f.get_variation_axes()]
        f.set_variation_by_axes([wg if b"eight" in n else wd for n in ax]); _f[k]=f
    return _f[k]
WHITE,ACC,MUTE=(255,255,255),(255,46,40),(196,200,204)
expo=lambda x:1 if x>=1 else 0 if x<=0 else 1-2**(-10*x)
inq=lambda x:min(1,max(0,x))**3
X0,ANCHO=72,936
def tam(lines,mx,wd=88,wg=800):   # tamaño más grande que cabe
    n=mx
    while max(ar(n,wd,wg).getlength(l) for l in lines)>ANCHO: n-=2
    return n
def shadow_text(L,xy,tx,f,col):
    d=ImageDraw.Draw(L); d.text(xy,tx,font=f,fill=col,anchor="ls")
def titular(fr,v,a,b,lines,y,mx=150,hot=()):
    """lines: [(texto, índice de la primera palabra)], cada palabra sube desde su línea al decirse."""
    if not a-.05<=v<b+.2: return
    n=tam([l for l,_ in lines],mx); f=ar(n); lh=int(n*1.02); out=inq((v-b)/.2)
    for j,(l,i) in enumerate(lines):
        box=Image.new("RGBA",(W,int(n*1.3))); x=X0; base=int(n*.98)
        for q,w in enumerate(l.split()):
            e=expo((v-TA(i+q)+.07)/.42)
            if e>0: shadow_text(box,(x,base+(1-e)*n*1.2-out*n*1.35),w,f,ACC if i+q in hot else WHITE)
            x+=f.getlength(w+" ")
        fr.paste(box,(0,int(y+j*lh)),box)
# ---------- fotos ----------
FW,FH=800,600
def cubrir(im,box=None):
    im=im.convert("RGB"); im=im.crop(box) if box else im; k=max(FW*1.12/im.width,FH*1.12/im.height); return im.resize((int(im.width*k)+1,int(im.height*k)+1),Image.LANCZOS)
def producto(n,rot=0,esc=.70):   # foto de catálogo sobre fondo claro
    w,h=int(FW*1.12),int(FH*1.12); im=Image.open(D/n).convert("RGB")
    if rot: im=im.rotate(rot,Image.BICUBIC,expand=True,fillcolor=(255,255,255))
    k=min(w*esc/im.width,h*esc/im.height) if not rot else w*esc/im.width; im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
    c=Image.new("RGB",(w,h),"white"); c.paste(im,((w-im.width)//2,(h-im.height)//2-(20 if rot else 100))); g=np.linspace(1,.86,h)[:,None,None]; return Image.fromarray((np.array(c)*g).astype("uint8"))
O=lambda n:Image.open(D/n)
FOTO=dict(perno=producto("perno.jpg",24,1.0),corte=cubrir(O("corte.jpg"),(420,170,1198,668)),roscado=cubrir(Image.open(N/"roscado.jpg"),(620,255,1152,654)),tuerca=producto("tuerca.jpg"))
MK=Image.new("L",(FW*2,FH*2),0); ImageDraw.Draw(MK).rounded_rectangle((0,0,FW*2-1,FH*2-1),68,fill=255); MK=MK.resize((FW,FH),Image.LANCZOS)
SH=Image.new("L",(FW+160,FH+160),0); ImageDraw.Draw(SH).rounded_rectangle((80,95,FW+80,FH+95),34,fill=150); SH=SH.filter(ImageFilter.GaussianBlur(30))
from perno2d import Perno,sombra
PG=Perno(N,.40); PC=Perno(N,.52)
def blanco():
    g=np.linspace(255,222,FH)[:,None,None]; return Image.fromarray(np.broadcast_to(g,(FH,FW,3)).astype("uint8"))
def pon_perno(c,p,x,y,**k):
    im,e=p.dibuja(**k); q,m=sombra(im,12,14,.45); c.paste(q,(int(x-m),int(y-e-m)),q)
def dobla(u):   # la barra se dobla en la foto
    c=blanco(); a=ease((u-.12)/.62)*math.pi/2; pon_perno(c,PC,75,325,total=850,recto=555,phi=a,rosca=250,aro=1); return c
def ficha(phi):
    c=blanco(); pon_perno(c,PC,75,325,total=850 if phi<2 else 880,recto=555,phi=phi,rosca=250,aro=1); return c
FOTO["ele"]=FOTO["jota"]=None
FICHA={"ele":ficha(math.pi/2),"jota":ficha(math.pi)}
def plano(u):   # plano del perno que se dibuja solo
    c=Image.new("RGB",(FW*2,FH*2),(20,58,104)); d=ImageDraw.Draw(c)
    for i in range(0,FW*2,50): d.line((i,0,i,FH*2),fill=(29,70,120) if i%250 else (40,84,138),width=2)
    for i in range(0,FH*2,50): d.line((0,i,FW*2,i),fill=(29,70,120) if i%250 else (40,84,138),width=2)
    p=lambda a,b:ease((u-a)/b); LN=(236,243,250); AM=(255,196,84); y0,g=440,38; x0,x1,R=200,1130,110
    pts=[(x1,y0+g),(x0,y0+g),(x0,y0-g),(x1,y0-g)]
    borde=[(x0+(x1-x0)*i/40,y0+g) for i in range(41)]+[(x1+(R+g)*math.sin(q),y0-R+(R+g)*math.cos(q)) for q in np.linspace(0,math.pi/2,16)]+[(x1+R+g,90),(x1+R-g,90)]+[(x1+(R-g)*math.sin(q),y0-R+(R-g)*math.cos(q)) for q in np.linspace(math.pi/2,0,16)]+[(x0+(x1-x0)*i/40,y0-g) for i in range(40,-1,-1)]+[(x0,y0+g)]
    e=p(.08,.6); m=max(2,int(len(borde)*e)); 
    if e>0: d.line(borde[:m],fill=LN,width=9,joint="curve")
    e=p(.4,.4)
    for i in range(int(17*e)): x=x0+14+i*20; d.line((x,y0-g,x+9,y0+g),fill=(150,190,232),width=4)
    e=p(.6,.35)
    def cota(a,b,y,tx,mm):
        q=(a+b)/2; h=(b-a)/2*e
        if e>0: d.line((q-h,y,q+h,y),fill=AM,width=5); [d.line((q+z*h,y-24,q+z*h,y+24),fill=AM,width=5) for z in(-1,1)]
        if e>.6: d.text((q if y<400 else x0+150,y-44 if y<400 else y+50),tx,font=ar(60,100,600),fill=(255,214,130),anchor="mm")
    cota(x0,x0+350,320,"Rosca 200",0); cota(x0,x1+R+g,615,"700 mm",0)
    return c.resize((FW,FH),Image.LANCZOS)
DIN={"plano":plano,"dobla":dobla,"ele":lambda u:FICHA["ele"],"jota":lambda u:FICHA["jota"]}
#  (entra, foto, inclinación); cada grupo sale junto
GR=[(T(20)-.10,[(TA(29)-.02,"corte",2.2),(TA(30)-.02,"roscado",-2.0),(TA(32)-.08,"dobla",1.4)]),
    (T(25)-.12,[(T(20)-.02,"plano",-1.8)]),
    (T(43)-.16,[(T(35)-.02,"perno",2.3),(T(38)+.05,"ele",-2.2),(T(40)-.02,"jota",1.6)])]
def foto(fr,n,cx,cy,sc,rot,dim,z,u):
    if n in DIN: im=DIN[n](u)
    else:
        s_=FOTO[n]; w,h=FW/z*1.12,FH/z*1.12; w,h=min(w,s_.width),min(h,s_.height); k=min(w/FW,h/FH); w,h=FW*k,FH*k
        x,y=(s_.width-w)/2,(s_.height-h)/2; im=s_.resize((FW,FH),Image.BICUBIC,box=(x,y,x+w,y+h))
    if dim>0: im=Image.blend(im,Image.new("RGB",im.size,(16,17,19)),dim)
    c=Image.new("RGBA",(FW+160,FH+160)); c.putalpha(SH); e=Image.new("RGBA",c.size); e.paste(im,(80,80),MK); c=Image.alpha_composite(c,e)
    r_=math.radians(rot); co,si=math.cos(r_)/sc,math.sin(r_)/sc; w=h=int(1160*sc); 
    c=c.transform((w,h),Image.AFFINE,(co,-si,c.width/2-(co-si)*w/2,si,co,c.height/2-(si+co)*h/2),Image.BICUBIC); fr.paste(c,(int(cx-w/2),int(cy-h/2)),c)
FY=935
def fotos(fr,v):
    for sale,G in GR:
        if not G[0][0]<=v<sale+.3: continue
        o=inq((v-sale)/.3)
        for j,(t,n,rot) in enumerate(G):
            if v<t: continue
            e=expo((v-t)/.6); enc=sum(expo((v-t2)/.55) for t2,_,_ in G[j+1:]); lado=-1 if rot<0 else 1
            x=540+(1-e)*lado*160+enc*lado*62-o*1250*(1 if j%2 else 1); y=FY+(1-e)*1250-enc*44
            foto(fr,n,x,y,1-.075*enc,rot+(1-e)*lado*9+enc*lado*2.6,min(.62,.40*enc),1+.05*min(3,v-t),v-t)
# ---------- teléfono ----------
NUM="8370-4751"; TN=[T(25),T(25)+.32,T(28),T(28)+.2,None,T(29),T(29)+.3,T(32)-.45,T(32)-.2]
suave=lambda x:1-(1-min(1,max(0,x)))**4
def numero(fr,v):
    a,b=T(25)-.06,T(35)-.62
    if not a<=v<b+.45: return
    n=240; f=ar(n,62,900); cw=max(f.getlength(c) for c in "0123456789")+2; hw=f.getlength("-")+10; x=(W-(8*cw+hw))/2; o=ease((v-b)/.45); H2=int(n*.92)
    e=suave((v-a)/.8); t=ar(60,100,700); L=Image.new("RGBA",(W,90)); ImageDraw.Draw(L).text((X0+82,62+(1-e)*90-o*30),"WhatsApp",font=t,fill=WHITE,anchor="ls"); r_=30*suave((v-a)/.8)*(1-o)
    if r_>2:
        q=Image.new("RGBA",(180,180)); qd=ImageDraw.Draw(q); c_=90; g=r_*3-4; qd.ellipse((c_-g,c_-g,c_+g,c_+g),fill=(37,211,102)); qd.polygon([(c_-g*.98,c_+g*.98),(c_-g*.9,c_+g*.25),(c_-g*.2,c_+g*.92)],fill=(37,211,102)); g*=.52
        qd.rounded_rectangle((c_-g*.95,c_-g*.62,c_+g*.95,c_-g*.28),6,fill="white"); qd.rounded_rectangle((c_-g*.95,c_+g*.12,c_+g*.35,c_+g*.46),6,fill="white"); q=q.resize((64,64),Image.LANCZOS); L.paste(q,(X0,9),q)
    L.putalpha(L.getchannel("A").point(lambda p:int(p*e*(1-o)))); fr.paste(L,(0,352),L); y=450
    for i,c in enumerate(NUM):
        w=hw if c=="-" else cw; box=Image.new("RGBA",(int(w)+2,H2)); d=ImageDraw.Draw(box); base=int(n*.80)
        if c=="-":
            e=suave((v-T(29)+.2)/.7)
            if e>0: d.text((w/2,base-o*H2*.35),"-",font=f,fill=ACC+(int(255*e*(1-o)),),anchor="ms")
        else:
            t0=TN[i]-.18; e=suave((v-t0)/1.25)
            if v>=t0:
                pos=(1-e)*3; acc=np.zeros((H2,box.width),float); K=4; vel=.16*(1-e)
                for s_ in range(K):
                    p=pos+vel*s_/K; m=Image.new("L",box.size,0); md=ImageDraw.Draw(m); k0=math.floor(p)
                    for q in(k0,k0+1): md.text((w/2,base+(q-p)*-H2*-1-o*H2*.35),str((int(c)-q)%10),font=f,fill=255,anchor="ms")
                    acc+=np.array(m)
                box=Image.new("RGBA",box.size,WHITE+(0,)); box.putalpha(Image.fromarray((acc/K*ease((v-t0)/.4)*(1-o)).astype("uint8")))
        fr.paste(box,(int(x),y),box); x+=w
    e=ease((v-T(25)+.1)/(TN[8]-T(25)+.9)); d=ImageDraw.Draw(fr); 
    if o<.05 and e>.02: d.rounded_rectangle((X0,712,X0+ANCHO*e,722),5,fill=ACC)
# ---------- marca ----------
sys.path.insert(0,str(HERE)); from logo import logo
LG=logo(ANCHO/1790,WHITE,(232,16,20),str(HERE/"fuentes/Montserrat-SemiBold.ttf")); _k=ANCHO/1790; CX=int(1415*_k); LX=X0-int(33*_k)
def pon_logo(fr,y,a,b,al=1):
    """a: avance de TORNILLOS (barrido suave), b: entrada del MG"""
    L=np.array(LG).astype(float); w=L.shape[1]; x=np.arange(w); f=150
    m=np.where(x<CX,np.clip((a*(CX+f)-x)/f,0,1),0); L[...,3]*=np.where(x<CX,m,1)*al; izq=Image.fromarray(L.astype("uint8")).crop((0,0,CX,LG.height)); fr.paste(izq,(LX,int(y)),izq)
    if b>.01:
        g=LG.crop((CX,0,w,LG.height)); z=.55+.45*b; h=g.resize((int(g.width*z),int(g.height*z)),Image.LANCZOS); h.putalpha(h.getchannel("A").point(lambda p:int(p*min(1,b)*al))); cx,cy=LX+CX+g.width/2,y+LG.height*.45; fr.paste(h,(int(cx-h.width/2),int(cy-h.height*.45)),h)
def sube(fr,tx,x,y,f,col,e):
    if e<=.01: return
    h=int(f.size*1.35); L=Image.new("RGBA",(W,h)); ImageDraw.Draw(L).text((x,f.size+(1-e)*h*.45),tx,font=f,fill=col+(int(255*e),),anchor="ls"); fr.paste(L,(0,int(y)),L)
def marca(fr,v):
    a,b=T(43)-.12,T(45)-.32
    if a<=v<b+.25: pon_logo(fr,285-ease((v-b)/.25)*40,ease((v-a)/.7),suave((v-T(44)+.1)/.6),1-ease((v-b)/.25))
def cierre(fr,v):
    u=v-VEND-.12
    if u<0: return
    q=lambda a,d=1.0:suave((u-a)/d); pon_logo(fr,272,ease(u/.7),q(.25,.7)); d=ImageDraw.Draw(fr); e=ease((u-.5)/.9)
    if e>.01: d.rounded_rectangle((X0,546,X0+ANCHO*e,552),3,fill=ACC)
    f=ar(tam(["8370-4751"],400,62,900),62,900); sube(fr,"8370-4751",X0-4,552,f,WHITE,q(.75,1.2)); yy=552+f.size
    sube(fr,"WhatsApp",X0,yy+22,ar(54,88,800),(60,222,120),q(1.2,1.1)); g=ar(46,88,600); sube(fr,"tornillos-ferreteros.com",X0+ANCHO-g.getlength("tornillos-ferreteros.com"),yy+30,g,MUTE,q(1.55,1.1))
TIT=[(0,TA(6)-.2,[("¿Qué amarra",0),("esta columna",2),("al concreto?",4)],258,124,(5,)),(TA(6),TA(9)-.2,[("¡Pernos",6),("de anclaje!",7)],240,162,(8,)),
 (TA(9),TA(13)-.25,[("¡Son mi",10),("especialidad!",12)],262,160,(12,)),
 (TA(13),TA(19)-.25,[("Rectos,",13),("en L o en J",14)],262,150,(15,18)),
 (TA(29),TA(33)-.2,[("Cortados, roscados",29),("y doblados",31)],270,130,(32,)),(TA(33),T(20)-.25,[("¡A su medida!",33)],290,190,(35,)),
 (T(20),T(25)-.27,[("Mándenos su plano",36),("por WhatsApp",39)],270,150,(38,)),
 (T(35),T(43)-.27,[("Se lo enviamos",52),("a todo Costa Rica",55)],270,150,(57,58)),
 (T(45),VEND,[("Donde no falta",61),("ni un tornillo",64)],272,165,(66,))]
import random; random.seed(8)
def _bo(phi,g):
    q,_=Perno(N,.30).dibuja(total=430 if phi else 380,recto=250,phi=phi,rosca=150,aro=1); c=Image.new("RGBA",(480,480)); c.alpha_composite(q,((480-q.width)//2,(480-q.height)//2)); return c.rotate(g,Image.BICUBIC)
BO=[_bo(math.pi/2,20),_bo(math.pi,-30),_bo(0,60),_bo(math.pi/2,140),_bo(math.pi,200),_bo(0,-20)]; RAIN=[dict(im=random.choice(BO),x=random.uniform(20,1060),s=random.uniform(.55,1.05) if i%2 else random.uniform(.32,.5),d=random.uniform(0,.95),v=random.uniform(1500,2100),r=random.uniform(-260,260),a=random.uniform(0,360),front=i%2) for i in range(40)]
def rain(fr,v,front):
    for b in RAIN:
        u=v-TA(9)-.02-b["d"]
        if b["front"]!=front or u<0 or u>1.6: continue
        y=-200+b["v"]*u*.55+1500*u*u
        if y>2150: continue
        n=int(430*b["s"]); q=b["im"].resize((n,n)).rotate(b["a"]+b["r"]*u,Image.BICUBIC)
        if front and b["s"]>.8: q=q.filter(ImageFilter.GaussianBlur(2))
        fr.paste(q,(int(b["x"]-n/2),int(y)),q)
# ---------- formas y grados ----------
def formas(fr,v):
    a,b=TA(13)-.12,TA(19)-.12
    if not a<=v<b+.35: return
    s1=lambda x:1-(1-min(1,max(0,x)))**3; w=(v-TA(14))/.62; phi=math.pi/2*(ease(w)+.09*math.sin(min(1,max(0,(v-TA(14)-.5)/.4))*math.pi)*(1 if v<TA(16) else 0)+ease((v-TA(16)-.05)/.6)); phi=min(phi,math.pi)
    e=expo((v-a)/.6); o=inq((v-b)/.35); tot,rec=932,640; im,ej=PG.dibuja(total=tot,recto=rec,phi=phi,rosca=300*ease((v-a-.15)/.5),aro=ease((v-a-.45)/.35)); q,m=sombra(im)
    ancho=tot if phi<.01 else max(rec+PG.R+PG.D/2,rec+(PG.R*math.sin(min(phi,math.pi/2))+(tot-rec-PG.R*phi)*max(0,math.cos(phi)))); x=(W-ancho)/2-(1-e)*1100+o*1150; fr.paste(q,(int(x-m),int(872-ej-m)),q)
COL={36:(74,150,255),55:(255,200,20),105:(255,60,52)}
def _col(g):
    q,_=Perno(N,.52).dibuja(total=968,recto=968,rosca=330,aro=1,punta=g); return sombra(q.transpose(Image.ROTATE_270),18,16,.6)
GC={g:_col(g) for g in COL}
def grados(fr,v):
    b=TB(0)-.10
    if not TA(19)-.1<=v<b+.35: return
    o=inq((v-b)/.35)
    for g,i,x in((36,20,216),(55,23,540),(105,27,864)):
        e=expo((v-TA(i)+.08)/.6)
        if e<=0: continue
        q,m=GC[g]; fr.paste(q,(int(x-q.width/2),int(672-m+(1-e)*1300+o*1500)),q)
def numeros(fr,v):
    b=TB(0)-.20
    if not TA(19)-.1<=v<b+.2: return
    o=inq((v-b)/.2); d=ImageDraw.Draw(fr); e=expo((v-TA(19)+.07)/.42)*(1-o); L=Image.new("RGBA",(W,130)); q=ImageDraw.Draw(L); q.text((X0,100+(1-e)*120),"Grado",font=ar(104),fill=WHITE,anchor="ls"); q.text((X0+ANCHO,100+(1-e)*120),"ASTM F1554",font=ar(56,88,600),fill=MUTE,anchor="rs"); fr.paste(L,(0,255),L)
    for g,i,x in((36,20,216),(55,23,540),(105,27,864)):
        e=expo((v-TA(i)+.07)/.5)*(1-o)
        if e<=0: continue
        f=ar(215,62,900); L=Image.new("RGBA",(330,215)); ImageDraw.Draw(L).text((165,190+(1-e)*215),str(g),font=f,fill=COL[g],anchor="ms"); fr.paste(L,(x-165,425),L)
# ---------- barra lisa: grado 40 y 60 ----------
def _lisa():
    q,_=Perno(N,.60).dibuja(total=968,recto=968,rosca=230,aro=0); return sombra(q.transpose(Image.ROTATE_270),18,16,.6)
LISA=_lisa(); BAR=((40,5,216),(60,7,864))
def barras(fr,v):
    b=TA(29)-.12
    if not TB(0)-.1<=v<b+.35: return
    o=inq((v-b)/.35)
    for g,i,x in BAR:
        e=expo((v-TB(i)+.12)/.6)
        if e>0: q,m=LISA; fr.paste(q,(int(x-q.width/2),int(672-m+(1-e)*1300+o*1500)),q)
def barras_n(fr,v):
    b=TA(29)-.22
    if not TB(0)-.1<=v<b+.2: return
    o=inq((v-b)/.2); f=ar(120); L=Image.new("RGBA",(W,160)); d=ImageDraw.Draw(L); x=X0
    for tx,i,c in(("En",1,WHITE),("barra",2,ACC),("lisa",3,ACC)):
        e=expo((v-TB(i)+.07)/.42)*(1-o); d.text((x,122+(1-e)*150),tx,font=f,fill=c,anchor="ls"); x+=f.getlength(tx+" ")
    e=expo((v-TB(4)+.07)/.42)*(1-o); d.text((X0+ANCHO,122+(1-e)*150),"Grado",font=ar(84),fill=WHITE,anchor="rs"); fr.paste(L,(0,240),L)
    for g,i,x in BAR:
        e=expo((v-TB(i)+.07)/.5)*(1-o); L=Image.new("RGBA",(330,235)); ImageDraw.Draw(L).text((165,210+(1-e)*235),str(g),font=ar(240,62,900),fill=WHITE,anchor="ms"); fr.paste(L,(x-165,415),L)
# ---------- escena 3D ----------
CORTE=TA(6)-.06; FIN3=TA(9)-.08; t3=lambda v:v+OFF
_som=Image.fromarray((np.clip(1-np.arange(H)/1000,0,1)**.8*150).astype("uint8")[:,None].repeat(W,1))
def escena(v):
    a=v<CORTE; q=t3(v) if a else v-CORTE; n=int(q*FPS+.01); im=Image.open(D3/f"{'A' if a else 'B'}{min(n,62 if a else 32):04d}.jpg").convert("RGB").resize((W,H),Image.LANCZOS)
    return Image.composite(Image.new("RGB",(W,H),(8,9,11)),im,_som)
def cam(fr,v):   # acercamientos: (zoom, centro y, destino y)
    K=[(-9,1.0,960,960),(T(43)-.05,1.36,850,1090),(VEND+.12,1.0,960,960)]
    i=max(j for j,q in enumerate(K) if v>=q[0]); e=ease((v-K[i][0])/.16); A=K[max(i-1,0)]; B=K[i]; z,cy,dy=(A[n]+(B[n]-A[n])*e for n in(1,2,3)); z*=1+.012*min(2,v-max(B[0],0)) if v>B[0] else 1
    u=t3(v)-.62; sx=math.sin(u*90)*17*math.exp(-u*9) if 0<u<1 else 0
    return fr if abs(z-1)<.001 and abs(sx)<.3 else fr.transform((W,H),Image.AFFINE,(1/z,0,540-540/z,0,1/z,cy-(dy+sx)/z),Image.BICUBIC)
BG=Image.open(D/"fondo.png").convert("RGB")
_y=np.arange(H)[:,None,None]; _k=.74-.44*np.clip((_y-650)/750,0,1); BG=Image.fromarray((np.array(BG.convert("RGB"))*(1-_k)+np.array((17,18,20))*_k).astype("uint8")).convert(BG.mode)
def frame(t):
    v=t-OFF
    if v<FIN3: fr=cam(char(escena(v),t),v)
    else: fr=_taller(t,v)
    for a,b,l,y,mx,hot in TIT: titular(fr,v,a,b,l,y,mx,hot)
    numeros(fr,v); barras_n(fr,v); numero(fr,v); marca(fr,v); cierre(fr,v)
    return fr
def _taller(t,v):
    fr=BG.copy(); rain(fr,v,0); fotos(fr,v); formas(fr,v); grados(fr,v); barras(fr,v); fr=char(fr,t); rain(fr,v,1); fr=cam(fr,v)
    return fr
if len(sys.argv)>3:
    ts=[float(x) for x in sys.argv[3].split(",")]; o=Image.new("RGB",(360*len(ts),640))
    for i,t in enumerate(ts): o.paste(frame(t).resize((360,640),Image.LANCZOS),(360*i,0))
    o.save(OUT); sys.exit()
ev=[("golpe",.60),("logo",OFF+CORTE),*[("clink",1.45+.13*i) for i in range(4)],("lluvia",OFF+TA(9)+.25),("whoosh",OFF+TA(9)-.15),("whoosh",OFF+TA(13)-.2),("whoosh",OFF+TA(14)-.05),("whoosh",OFF+TA(16)),("recibe",OFF+TA(20)+.1),("recibe",OFF+TA(23)+.1),("recibe",OFF+TA(27)+.1),("whoosh",OFF+TB(0)-.15),("recibe",OFF+TB(5)+.05),("recibe",OFF+TB(7)+.05),("whoosh",OFF+T(25)-.2),("whoosh",OFF+T(43)-.2),("logo",OFF+VEND+.12)]+[("recibe",OFF+t+.12) for _,G in GR for t,_,_ in G]+[("clink",OFF+T(i)+.35) for i in(25,28,29,32)]
VOL=dict(envia=.5,recibe=.38,golpe=.8,lluvia=.55,whoosh=.35,clink=.16,logo=.75)
inp=[x for n,_ in ev for x in("-i",str(D/f"{n}.wav"))]; ms=lambda x:int(max(0,x)*1000)
af=f"[1:a]adelay={ms(OFF)},apad[v];[v]asplit[v1][v2];[2:a]atempo={MUS/DUR:.4f},aformat=channel_layouts=stereo,volume=0.42[m];[m][v2]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=250[mm];"+"".join(f"[{i+3}:a]volume={VOL[n]},adelay={ms(t)}[e{i}];" for i,(n,t) in enumerate(ev))+"[v1][mm]"+"".join(f"[e{i}]" for i in range(len(ev)))+f"amix=inputs={len(ev)+2}:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5,afade=t=out:st={DUR-.35}:d=0.35[a]"
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",str(N/"voz.wav"),"-i",str(N/"mus.wav"),*inp,"-filter_complex",af,"-map","0:v","-map","[a]","-t",str(DUR),"-c:v","libx264","-crf","18","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
from multiprocessing import Pool
def fb(i): return frame(i/FPS).convert("RGB").tobytes()
with Pool(4) as pool:
    for x in pool.imap(fb,range(int(DUR*FPS)),chunksize=6): p.stdin.write(x)
p.stdin.close(); sys.exit(p.wait())
