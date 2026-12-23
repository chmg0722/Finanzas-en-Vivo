"""Monta el anuncio vertical. Uso: python3 montar_anuncio.py DIR_PIEZAS salida.mp4 [t1,t2,... para solo fotos de prueba]"""
import json,sys,math,subprocess,pathlib
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D=pathlib.Path(sys.argv[1]); OUT=sys.argv[2]; HERE=pathlib.Path(__file__).parent
W,H,FPS,OFF=1080,1920,24,.45
RED,INK=(205,6,6),(24,26,27)
FD="/usr/share/fonts/opentype/inter/"; font=lambda s,w="ExtraBold":ImageFont.truetype(f"{FD}InterDisplay-{w}.otf",s)
CH=json.load(open(D/"chars.json")); WD=json.load(open(D/"words.json")); VEND=CH[-1][2]; DUR=round(VEND+OFF+2.5,2)
T=lambda i:WD[i][1]   # inicio (s) de la palabra i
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
SEG=[(0,"saludo"),(T(4)-.05,"principal"),(T(11)-.05,"senala"),(T(14)-.05,"principal"),(T(17)-.05,"senala"),(T(20)-.05,"principal"),(T(25)-.05,"senala"),(T(33)-.05,"pulgar"),(T(40)-.05,"saludo"),(VEND+.12,"pulgar")]
BEAT=.4225  # duración de un tiempo de la música
AX,AY=555,1284
def char(fr,t):
    v=t-OFF; i=max(j for j,(a,_) in enumerate(SEG) if v>=a or j==0); t0,pose=SEG[i]; d=v-t0
    m=mouth(math.floor((v+.03)*12)/12) if v<VEND else None
    if v<0 or(0<=v<VEND and m is None): m="cerrada"
    hand=None
    if pose=="saludo": q=math.sin(v*2*math.pi*1.7); hand=0 if q<-.75 else 1 if q<-.25 else None if q<.25 else 2 if q<.75 else 3
    blink=any(0<=v-b<.125 for b in(T(3)+.75,T(13)+.5,T(22),T(29),T(41)))
    s=sprite(pose,m,blink,hand)
    k=ease((v-T(8)+.1)/.3)*(1-ease((v-T(40)+.1)/.25)*(1-ease((v-VEND-.1)/.25))); sc=1-.31*k; ax=555-15*k; ay=1284+360-(0 if t>=.3 else 1700*(1-(t/.3)**2)); ay-=(9*abs(math.sin(math.pi*t/BEAT)) if t>.8 else 0)
    pop=.08*math.exp(-d*9)*math.cos(d*22) if i else (.20*math.exp(-(t-.3)*8)*math.cos((t-.3)*24) if t>=.3 else -.06)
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
            e=expo((v-T(i+q)+.07)/.42)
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
FOTO=dict(perno=producto("perno.jpg",24,1.0),corte=cubrir(O("corte.jpg"),(420,170,1198,668)),soldar=cubrir(O("soldar.jpg"),(230,330,909,840)),tarima=cubrir(O("tarima.jpg"),(180,60,873,520)),placas=cubrir(O("placas.jpg"),(560,420,1160,836)),barras=producto("barras.jpg"),allen=producto("allen.jpg"),tuerca=producto("tuerca.jpg"))
MK=Image.new("L",(FW*2,FH*2),0); ImageDraw.Draw(MK).rounded_rectangle((0,0,FW*2-1,FH*2-1),68,fill=255); MK=MK.resize((FW,FH),Image.LANCZOS)
SH=Image.new("L",(FW+160,FH+160),0); ImageDraw.Draw(SH).rounded_rectangle((80,95,FW+80,FH+95),34,fill=150); SH=SH.filter(ImageFilter.GaussianBlur(30))
def plano(u):   # plano técnico que se dibuja solo
    c=Image.new("RGB",(FW*2,FH*2),(20,58,104)); d=ImageDraw.Draw(c)
    for i in range(0,FW*2,50): d.line((i,0,i,FH*2),fill=(29,70,120) if i%250 else (40,84,138),width=2)
    for i in range(0,FH*2,50): d.line((0,i,FW*2,i),fill=(29,70,120) if i%250 else (40,84,138),width=2)
    p=lambda a,b:min(1,max(0,(u-a)/b)); LN=(236,243,250); x0,y0,x1,y1=440,180,1000,650
    pts=[(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)]; q=ease(p(.1,.5))*4
    for i in range(4):
        e=min(1,max(0,q-i))
        if e: (ax,ay),(bx,by)=pts[i],pts[i+1]; d.line((ax,ay,ax+(bx-ax)*e,ay+(by-ay)*e),fill=LN,width=9)
    for i,(cx,cy) in enumerate(((535,270),(905,270),(905,560),(535,560))):
        e=ease(p(.45+i*.07,.25))
        if e: d.arc((cx-46,cy-46,cx+46,cy+46),-90,-90+360*e,fill=LN,width=8); m=66*e; d.line((cx-m,cy,cx+m,cy),fill=(120,170,220),width=3); d.line((cx,cy-m,cx,cy+m),fill=(120,170,220),width=3)
    e=ease(p(.7,.3)); mx,my=(x0+x1)/2,(y0+y1)/2
    if e:
        dx,dy=(x1-x0)/2*e,(y1-y0)/2*e; d.line((mx-dx,130,mx+dx,130),fill=(255,196,84),width=5); d.line((1090,my-dy,1090,my+dy),fill=(255,196,84),width=5)
        for s_ in(-1,1): d.line((mx+s_*dx,105,mx+s_*dx,155),fill=(255,196,84),width=5); d.line((1065,my+s_*dy,1115,my+s_*dy),fill=(255,196,84),width=5)
        if e>.6: d.text((mx,72),"300 mm",font=ar(64,100,600),fill=(255,214,130),anchor="mm"); d.text((1240,my),"250 mm",font=ar(64,100,600),fill=(255,214,130),anchor="mm")
    return c.resize((FW,FH),Image.LANCZOS)
#  (entra, foto, inclinación); cada grupo sale junto
GR=[(T(14)-.10,[(T(8)-.10,"perno",-2.5),(T(11)-.10,"corte",2.2),(T(13)+.28,"soldar",-1.6)]),
    (T(20)-.10,[(T(14)-.02,"tarima",2.4),(T(17)-.02,"placas",-2.0)]),
    (T(25)-.12,[(T(20)-.02,"plano",-1.8)]),
    (T(40)-.16,[(T(33)-.02,"barras",2.3),(T(36)+.05,"allen",-2.2),(T(38)-.02,"tuerca",1.6)])]
def foto(fr,n,cx,cy,sc,rot,dim,z,u):
    if n=="plano": im=plano(u)
    else:
        s_=FOTO[n]; w,h=FW/z*1.12,FH/z*1.12; w,h=min(w,s_.width),min(h,s_.height); k=min(w/FW,h/FH); w,h=FW*k,FH*k
        x,y=(s_.width-w)/2,(s_.height-h)/2; im=s_.resize((FW,FH),Image.BICUBIC,box=(x,y,x+w,y+h))
    if dim>0: im=Image.blend(im,Image.new("RGB",im.size,(16,17,19)),dim)
    c=Image.new("RGBA",(FW+160,FH+160)); c.putalpha(SH); e=Image.new("RGBA",c.size); e.paste(im,(80,80),MK); c=Image.alpha_composite(c,e)
    r_=math.radians(rot); co,si=math.cos(r_)/sc,math.sin(r_)/sc; w=h=int(1160*sc); 
    c=c.transform((w,h),Image.AFFINE,(co,-si,c.width/2-(co-si)*w/2,si,co,c.height/2-(si+co)*h/2),Image.BICUBIC); fr.paste(c,(int(cx-w/2),int(cy-h/2)),c)
FY=815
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
def numero(fr,v):
    a,b=T(25)-.06,T(33)-.27
    if not a<=v<b+.2: return
    n=240; f=ar(n,62,900); cw=max(f.getlength(c) for c in "0123456789")+2; hw=f.getlength("-")+10; x=(W-(8*cw+hw))/2; o=inq((v-b)/.2); H2=int(n*.92)
    e=expo((v-a)/.45); t=ar(60,100,700); L=Image.new("RGBA",(W,90)); ImageDraw.Draw(L).text((X0+82,62+(1-e)*90-o*110),"WhatsApp",font=t,fill=WHITE,anchor="ls"); r_=30*back((v-a)/.35)*(1-o)
    if r_>2:
        q=Image.new("RGBA",(180,180)); qd=ImageDraw.Draw(q); c_=90; g=r_*3-4; qd.ellipse((c_-g,c_-g,c_+g,c_+g),fill=(37,211,102)); qd.polygon([(c_-g*.98,c_+g*.98),(c_-g*.9,c_+g*.25),(c_-g*.2,c_+g*.92)],fill=(37,211,102)); g*=.52
        qd.rounded_rectangle((c_-g*.95,c_-g*.62,c_+g*.95,c_-g*.28),6,fill="white"); qd.rounded_rectangle((c_-g*.95,c_+g*.12,c_+g*.35,c_+g*.46),6,fill="white"); q=q.resize((64,64),Image.LANCZOS); L.paste(q,(X0,9),q)
    fr.paste(L,(0,232),L); y=330
    for i,c in enumerate(NUM):
        w=hw if c=="-" else cw; box=Image.new("RGBA",(int(w)+2,H2)); d=ImageDraw.Draw(box); base=int(n*.80)
        if c=="-":
            e=expo((v-T(29)+.1)/.4)
            if e>0: d.text((w/2,base-o*H2*1.2),"-",font=f,fill=ACC,anchor="ms") if e>.3 else None
        else:
            t0=TN[i]-.10; e=expo((v-t0)/.75)
            if v>=t0:
                pos=(1-e)*(7+i%3); acc=np.zeros((H2,box.width),float); K=4; vel=.35*(1-e)
                for s_ in range(K):
                    p=pos+vel*s_/K; m=Image.new("L",box.size,0); md=ImageDraw.Draw(m); k0=math.floor(p)
                    for q in(k0,k0+1): md.text((w/2,base+(q-p)*-H2*-1-o*H2*1.2),str((int(c)-q)%10),font=f,fill=255,anchor="ms")
                    acc+=np.array(m)
                box=Image.new("RGBA",box.size,WHITE+(0,)); box.putalpha(Image.fromarray((acc/K).astype("uint8")))
        fr.paste(box,(int(x),y),box); x+=w
    e=expo((v-T(25)-.1)/1.6); d=ImageDraw.Draw(fr); 
    if o<.05: d.rounded_rectangle((X0,592,X0+ANCHO*e,602),5,fill=ACC)
# ---------- marca ----------
_M1=[(80,115),(112,78),(228,78),(322,177),(368,177),(460,95),(593,95),(593,765),(565,787),(565,978),(452,877),(452,330),(418,327),(347,398),(270,330),(233,340),(233,475),(380,625),(380,788),(80,527)]; _G1=[(636,98),(1131,98),(1131,236),(774,236),(774,638),(808,650),(942,516),(934,480),(863,480),(863,342),(1131,342),(1131,548),(660,981),(565,978),(565,787),(636,797)]
def emblema(h,col):
    k=h/903*3; im=Image.new("L",(int(1051*k)+6,int(903*k)+6)); d=ImageDraw.Draw(im)
    for q in(_M1,_G1): d.polygon([((x-80)*k+3,(y-78)*k+3) for x,y in q],fill=255)
    im=im.resize((im.width//3,im.height//3),Image.LANCZOS); o=Image.new("RGBA",im.size,col+(0,)); o.putalpha(im); return o
EM=emblema(190,(225,18,16)); 
def sube(fr,tx,x,y,f,col,e,o=0):
    h=int(f.size*1.3); L=Image.new("RGBA",(W,h)); ImageDraw.Draw(L).text((x,f.size+(1-e)*h-o*h*1.1),tx,font=f,fill=col,anchor="ls"); fr.paste(L,(0,int(y)),L)
def pone(fr,im,x,y,e):   # entra girando sobre su eje
    if e<=.02: return
    w=max(1,int(im.width*e)); q=im.resize((w,im.height),Image.BICUBIC); fr.paste(q,(int(x+(im.width-w)/2),int(y)),q)
def marca(fr,v):
    a,b=T(40)-.08,T(42)-.27
    if not a<=v<b+.2: return
    o=inq((v-b)/.2); e=expo((v-a)/.5)
    if o<.5: pone(fr,EM,X0,250,e)
    x=X0+EM.width+36; n=tam(["TORNILLOS"],400,88,900); n=int(n*(ANCHO-EM.width-36)/ANCHO); sube(fr,"TORNILLOS",x,238,ar(n,88,900),WHITE,expo((v-T(40)+.07)/.45),o); sube(fr,"MG",x,238+n*.92,ar(n,88,900),ACC,expo((v-T(41)+.07)/.45),o)
def cierre(fr,v):
    u=v-VEND-.12
    if u<0: return
    q=lambda a:expo((u-a)/.5); pone(fr,EM,X0,190,q(0)); x=X0+EM.width+36; n=int(tam(["TORNILLOS MG"],400,80,900)*(ANCHO-EM.width-36)/ANCHO)
    sube(fr,"TORNILLOS MG",x,200,ar(n,80,900),WHITE,q(.08)); sube(fr,"y Servicios Ferreteros",x+3,200+n*1.13,ar(52,88,600),MUTE,q(.16))
    d=ImageDraw.Draw(fr); e=q(.25)
    if e>.01: d.rounded_rectangle((X0,424,X0+ANCHO*e,430),3,fill=ACC)
    f=ar(tam(["8370-4751"],400,62,900),62,900); sube(fr,"8370-4751",X0-4,430,f,WHITE,q(.32)); yy=430+f.size
    sube(fr,"WhatsApp",X0,yy+22,ar(54,88,800),(60,222,120),q(.42)); g=ar(46,88,600); sube(fr,"tornillos-ferreteros.com",X0+ANCHO-g.getlength("tornillos-ferreteros.com"),yy+30,g,MUTE,q(.5))
TIT=[(0,T(4)-.27,[("¿Le falta",0),("un tornillo?",2)],185,190,(3,)),(T(4),T(8)-.27,[("A mí",4),("me sobran",6)],120,164,(7,)),
 (T(8),T(11)-.27,[("¿Pernos",8),("de anclaje?",9)],128,150,()),(T(11),T(14)-.27,[("Se los",11),("fabricamos",13)],128,150,(13,)),
 (T(14),T(17)-.27,[("¿Placas",14),("de acero?",15)],128,150,()),(T(17),T(20)-.27,[("A la",17),("medida",19)],128,150,(19,)),
 (T(20),T(25)-.27,[("Mándenos su plano",20),("por WhatsApp",23)],150,150,(22,)),
 (T(33),T(40)-.27,[("Se lo enviamos",34),("a todo Costa Rica",37)],150,150,(38,39)),
 (T(42),VEND,[("Donde no falta",42),("ni un tornillo",45)],230,190,(47,))]
import random; random.seed(8)
BO=[rgba(D/f"b{i}.png") for i in range(6)]; RAIN=[dict(im=random.choice(BO),x=random.uniform(20,1060),s=random.uniform(.55,1.05) if i%2 else random.uniform(.32,.5),d=random.uniform(0,.95),v=random.uniform(1500,2100),r=random.uniform(-260,260),a=random.uniform(0,360),front=i%2) for i in range(40)]
def rain(fr,v,front):
    for b in RAIN:
        u=v-T(4)-.12-b["d"]
        if b["front"]!=front or u<0 or u>1.6: continue
        y=-200+b["v"]*u*.55+1500*u*u
        if y>2150: continue
        n=int(300*b["s"]); q=b["im"].resize((n,n)).rotate(b["a"]+b["r"]*u,Image.BICUBIC)
        if front and b["s"]>.8: q=q.filter(ImageFilter.GaussianBlur(2))
        fr.paste(q,(int(b["x"]-n/2),int(y)),q)
def cam(fr,v):   # acercamientos: (zoom, centro y, destino y)
    K=[(-9,1.38,850,1090),(T(4)-.05,1.0,960,960),(T(40)-.05,1.36,850,1090),(VEND+.12,1.0,960,960)]
    i=max(j for j,q in enumerate(K) if v>=q[0]); e=ease((v-K[i][0])/.16); A=K[max(i-1,0)]; B=K[i]; z,cy,dy=(A[n]+(B[n]-A[n])*e for n in(1,2,3)); z*=1+.012*min(2,v-max(B[0],0)) if v>B[0] else 1
    sx=math.sin(v*90)*14*math.exp(-(v+OFF-.3)*9) if v+OFF>.3 else 0
    return fr if abs(z-1)<.001 and abs(sx)<.3 else fr.transform((W,H),Image.AFFINE,(1/z,0,540-540/z,0,1/z,cy-(dy+sx)/z),Image.BICUBIC)
BG=Image.open(D/"fondo.png").convert("RGB")
_y=np.arange(H)[:,None,None]; _k=.74-.44*np.clip((_y-650)/750,0,1); BG=Image.fromarray((np.array(BG.convert("RGB"))*(1-_k)+np.array((17,18,20))*_k).astype("uint8")).convert(BG.mode)
def frame(t):
    v=t-OFF; fr=BG.copy(); rain(fr,v,0); fotos(fr,v); fr=char(fr,t); rain(fr,v,1); fr=cam(fr,v)
    for a,b,l,y,mx,hot in TIT: titular(fr,v,a,b,l,y,mx,hot)
    numero(fr,v); marca(fr,v); cierre(fr,v)
    return fr
if len(sys.argv)>3:
    ts=[float(x) for x in sys.argv[3].split(",")]; o=Image.new("RGB",(360*len(ts),640))
    for i,t in enumerate(ts): o.paste(frame(t).resize((360,640),Image.LANCZOS),(360*i,0))
    o.save(OUT); sys.exit()
ev=[("golpe",.28),("lluvia",OFF+T(4)+.35),("whoosh",OFF+T(4)-.15),("whoosh",OFF+T(25)-.2),("whoosh",OFF+T(40)-.2),("logo",OFF+VEND+.12)]+[("recibe",OFF+t+.12) for _,G in GR for t,_,_ in G]+[("clink",OFF+T(i)+.35) for i in(25,28,29,32)]
VOL=dict(envia=.5,recibe=.38,golpe=.8,lluvia=.55,whoosh=.35,clink=.16,logo=.75)
inp=[x for n,_ in ev for x in("-i",str(D/f"{n}.wav"))]; ms=lambda x:int(max(0,x)*1000)
af=f"[1:a]adelay={ms(OFF)},apad[v];[v]asplit[v1][v2];[2:a]atempo={20/DUR:.4f},aformat=channel_layouts=stereo,volume=0.42[m];[m][v2]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=250[mm];"+"".join(f"[{i+3}:a]volume={VOL[n]},adelay={ms(t)}[e{i}];" for i,(n,t) in enumerate(ev))+"[v1][mm]"+"".join(f"[e{i}]" for i in range(len(ev)))+f"amix=inputs={len(ev)+2}:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5,afade=t=out:st={DUR-.35}:d=0.35[a]"
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",str(D/"voz.wav"),"-i",str(D/"mus.mp3"),*inp,"-filter_complex",af,"-map","0:v","-map","[a]","-t",str(DUR),"-c:v","libx264","-crf","18","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
from multiprocessing import Pool
def fb(i): return frame(i/FPS).convert("RGB").tobytes()
with Pool(4) as pool:
    for x in pool.imap(fb,range(int(DUR*FPS)),chunksize=6): p.stdin.write(x)
p.stdin.close(); sys.exit(p.wait())
