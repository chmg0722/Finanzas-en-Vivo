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
def put(base,crop,org,box):
    x0,y0,x1,y1=box; base.paste(crop.crop((x0-org[0],y0-org[1],x1-org[0],y1-org[1])),(x0,y0),soft(x1-x0,y1-y0))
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
        if m: put(s,M[m],F,MB)
        r,g,b,a=s.split(); z=Image.new("L",s.size,0); pm=Image.composite(s.convert("RGB"),Image.new("RGB",s.size),a); pm.putalpha(a); cache[k]=pm
    return cache[k]
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def back(x): x=min(1,max(0,x)); return 1+2.2*(x-1)**3+1.2*(x-1)**2
SEG=[(0,"saludo"),(T(4)-.05,"principal"),(T(8)-.05,"senala"),(T(20)-.05,"principal"),(T(25)-.05,"senala"),(T(33)-.05,"pulgar"),(T(40)-.05,"saludo"),(VEND+.12,"pulgar")]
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
    k=ease((v-T(8)+.1)/.3)*(1-ease((v-T(20)+.1)/.3)); sc=1-.28*k; ax=555-215*k; ay=1284+360-(0 if t>=.3 else 1700*(1-(t/.3)**2)); ay-=(9*abs(math.sin(math.pi*t/BEAT)) if t>.8 else 0)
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
C1=card(940,250,Image.open(D/"perno.jpg").convert("RGB"),22,True); C2=card(940,310,Image.open(D/"tarima.jpg").convert("RGB").crop((0,95,1012,430)))
def show(fr,im,cx,cy,s,a=1):
    if s<=.02 or a<=0: return
    q=im if abs(s-1)<.004 else im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.BICUBIC)
    if a<1: q=q.copy(); q.putalpha(q.getchannel("A").point(lambda v:int(v*a)))
    fr.paste(q,(int(cx-q.width/2),int(cy-q.height/2)),q)
def pill(words,fs,bg,fg,hi=None,act=-1):
    f=font(fs); L=[[]]
    for i,w in enumerate(words):
        if w=="|": L.append([]); continue
        L[-1].append((i,w))
    sp=f.getlength(" "); ws=[sum(f.getlength(w) for _,w in l)+sp*(len(l)-1) for l in L]; lh=int(fs*1.16); bw,bh=int(max(ws))+84,lh*len(L)+44
    im=Image.new("RGBA",(bw,bh)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,bw-1,bh-1),24,fill=bg)
    for r,l in enumerate(L):
        x=(bw-ws[r])/2
        for i,w in l: d.text((x,22+r*lh+lh/2),w,font=f,fill=hi if i==act and hi else fg,anchor="lm"); x+=f.getlength(w)+sp
    return im
G=[("¿Le falta | un tornillo?",0),("¡A mí | me sobran!",4),("¿Pernos de anclaje?",8),("¡Se los fabricamos!",11),("¿Placas de acero?",14),("¡A la medida!",17),("Mándenos su plano | por WhatsApp",20),(None,25),("¡Y se lo enviamos",33),("a todo Costa Rica!",37),("Tornillos MG",40),("¡donde no falta | ni un tornillo!",42)]
CAP=[]
for j,(tx,i) in enumerate(G):
    if tx is None: continue
    n=i; ts=[]
    for w in tx.split():
        if w=="|": ts.append(99)
        else: ts.append(T(n)); n+=1
    CAP.append((T(i),T(G[j+1][1])-.02 if j+1<len(G) else VEND+.12,tx,ts,j in(0,1,11)))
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
    K=[(-9,1.38,850,1090),(T(4)-.05,1.0,960,960),(T(20)-.05,1.24,900,1040),(T(25)-.05,1.0,960,960),(T(33)-.05,1.12,900,1000),(T(40)-.05,1.36,850,1090),(VEND+.12,1.0,960,960)]
    i=max(j for j,q in enumerate(K) if v>=q[0]); e=ease((v-K[i][0])/.16); A=K[max(i-1,0)]; B=K[i]; z,cy,dy=(A[n]+(B[n]-A[n])*e for n in(1,2,3)); z*=1+.012*min(2,v-max(B[0],0)) if v>B[0] else 1
    sx=math.sin(v*90)*14*math.exp(-(v+OFF-.3)*9) if v+OFF>.3 else 0
    return fr if abs(z-1)<.001 and abs(sx)<.3 else fr.transform((W,H),Image.AFFINE,(1/z,0,540-540/z,0,1/z,cy-(dy+sx)/z),Image.BICUBIC)
def wa():
    im=Image.new("RGBA",(900,230)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,899,229),28,fill=RED); d.text((450,58),"WhatsApp",font=font(54,"Bold"),fill="white",anchor="mm"); d.text((450,148),"8370-4751",font=font(136,"Black"),fill="white",anchor="mm"); return im
def final():
    im=Image.new("RGBA",(960,300)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,959,299),30,fill="white"); 
    M_=[(80,115),(112,78),(228,78),(322,177),(368,177),(460,95),(593,95),(593,765),(565,787),(565,978),(452,877),(452,330),(418,327),(347,398),(270,330),(233,340),(233,475),(380,625),(380,788),(80,527)]; G=[(636,98),(1131,98),(1131,236),(774,236),(774,638),(808,650),(942,516),(934,480),(863,480),(863,342),(1131,342),(1131,548),(660,981),(565,978),(565,787),(636,797)]
    big=Image.new("RGBA",(1100,960)); e=ImageDraw.Draw(big)
    for q in(M_,G): e.polygon([(x-60,y-50) for x,y in q],fill=RED)
    big=big.resize((252,220),Image.LANCZOS); im.paste(big,(34,42),big)
    d.text((310,78),"TORNILLOS MG",font=font(76,"Black"),fill=INK,anchor="lm"); d.text((312,140),"y Servicios Ferreteros",font=font(42,"SemiBold"),fill=INK,anchor="lm"); d.text((312,202),"WhatsApp 8370-4751",font=font(50),fill=RED,anchor="lm"); d.text((312,254),"tornillos-ferreteros.com",font=font(38,"SemiBold"),fill=INK,anchor="lm"); return im
WA,FIN=wa(),final(); BG=Image.open(D/"fondo.png").convert("RGB")
def frame(t):
    v=t-OFF; fr=BG.copy(); rain(fr,v,0); fr=char(fr,t); rain(fr,v,1); fr=cam(fr,v)
    for a,b,C,cy in((T(8)+.05,T(14)-.1,C1,660),(T(14)+.05,T(20)-.1,C2,680)):
        if a<v<b+.12: show(fr,C,540,cy,back((v-a)/.25)*max(1-ease((v-b)/.12),.01))
    for a,b,tx,ts,big in CAP:
        if a<=v<b:
            act=max([i for i,x in enumerate(ts) if x<=v] or[0]); show(fr,pill(tx.split(),104 if big else 84,(255,255,255,255),INK,RED,act),540,335 if tx.startswith("¡A mí") else 395,.8+.2*back((v-a)/.16))
    if T(25)-.02<=v<T(33)-.02: show(fr,WA,540,365,(.8+.2*back((v-T(25))/.22))*(1+.012*math.sin(v*2*math.pi/BEAT)))
    if v>=VEND+.12: show(fr,FIN,540,345,.8+.2*back((v-VEND-.12)/.25))
    return fr
if len(sys.argv)>3:
    ts=[float(x) for x in sys.argv[3].split(",")]; o=Image.new("RGB",(360*len(ts),640))
    for i,t in enumerate(ts): o.paste(frame(t).resize((360,640),Image.LANCZOS),(360*i,0))
    o.save(OUT); sys.exit()
ev=[("golpe",.28),("lluvia",OFF+T(4)+.35),("whoosh",OFF+T(4)-.15),("whoosh",OFF+T(8)-.15),("clink",OFF+T(8)+.08),("clink",OFF+T(14)+.08),("whoosh",OFF+T(20)-.15),("clink",OFF+T(25)),("whoosh",OFF+T(33)-.15),("whoosh",OFF+T(40)-.15),("logo",OFF+VEND+.12)]
VOL=dict(golpe=.8,lluvia=.55,whoosh=.35,clink=.4,logo=.75)
inp=[x for n,_ in ev for x in("-i",str(D/f"{n}.wav"))]; ms=lambda x:int(max(0,x)*1000)
af=f"[1:a]adelay={ms(OFF)},apad[v];[v]asplit[v1][v2];[2:a]atempo={20/DUR:.4f},aformat=channel_layouts=stereo,volume=0.42[m];[m][v2]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=250[mm];"+"".join(f"[{i+3}:a]volume={VOL[n]},adelay={ms(t)}[e{i}];" for i,(n,t) in enumerate(ev))+"[v1][mm]"+"".join(f"[e{i}]" for i in range(len(ev)))+f"amix=inputs={len(ev)+2}:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5,afade=t=out:st={DUR-.35}:d=0.35[a]"
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",str(D/"voz.wav"),"-i",str(D/"mus.mp3"),*inp,"-filter_complex",af,"-map","0:v","-map","[a]","-t",str(DUR),"-c:v","libx264","-crf","18","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close(); sys.exit(p.wait())
