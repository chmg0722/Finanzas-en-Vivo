"""Monta el anuncio vertical. Uso: python3 montar_anuncio.py DIR_PIEZAS salida.mp4 [t1,t2,... para solo fotos de prueba]"""
import json,sys,math,subprocess,pathlib
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D=pathlib.Path(sys.argv[1]); OUT=sys.argv[2]; HERE=pathlib.Path(__file__).parent
W,H,FPS,OFF,DUR=1080,1920,24,.25,17.6
RED,INK=(205,6,6),(24,26,27)
FD="/usr/share/fonts/opentype/inter/"; font=lambda s,w="ExtraBold":ImageFont.truetype(f"{FD}InterDisplay-{w}.otf",s)
al=json.load(open(D/"al.json")); CH=list(zip(al["characters"],al["character_start_times_seconds"],al["character_end_times_seconds"]))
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
SEG=[(0,"saludo"),(2.6,"principal"),(7.3,"senala"),(12.95,"pulgar")]
AX,AY=555,1284
def char(fr,t):
    v=t-OFF; i=max(j for j,(a,_) in enumerate(SEG) if v>=a or j==0); t0,pose=SEG[i]; d=v-t0
    m=mouth(math.floor((v+.03)*12)/12) if v<15.42 else None
    if v<0 or(0<=v<15.42 and m is None): m="cerrada"
    hand=None
    if pose=="saludo": q=math.sin(v*2*math.pi*1.7); hand=0 if q<-.75 else 1 if q<-.25 else None if q<.25 else 2 if q<.75 else 3
    blink=any(0<=v-b<.125 for b in(1.15,3.5,5.75,8.4,10.6,12.3))
    s=sprite(pose,m,blink,hand)
    k=ease((v-2.45)/.35)*(1-ease((v-7.1)/.35)); sc=1-.28*k; ax=555-215*k; ay=1284+360
    pop=.07*math.exp(-d*9)*math.cos(d*22) if i or d>0 else 0
    talk=.010 if m in("abierta","o") else 0
    sy=sc*(1+.006*math.sin(t*3.4)-pop+talk); sx=sc*(1-.004*math.sin(t*3.4)+pop*.7-talk*.5); r=math.radians(1.3*math.sin(t*2.6)+(1.2 if pose=="senala" else 0)); c,n=math.cos(r),math.sin(r)
    A=(c/sx,n/sx,AX-(ax*c+ay*n)/sx,-n/sy,c/sy,AY-(-ax*n+ay*c)/sy)
    q=s.transform((W,H),Image.AFFINE,A,Image.BICUBIC); a=q.getchannel("A"); from PIL import ImageChops
    bg=Image.composite(Image.new("RGB",(W,H)),fr,a); return ImageChops.add(bg,q.convert("RGB"))
def card(w,h,img,pad=0,fit=False):
    c=Image.new("RGBA",(w+60,h+60)); sh=Image.new("RGBA",c.size); ImageDraw.Draw(sh).rounded_rectangle((30,38,30+w,38+h),26,fill=(0,0,0,90)); c=sh.filter(ImageFilter.GaussianBlur(12))
    b=Image.new("RGB",(w,h),"white"); r=(min if fit else max)((w-2*pad)/img.width,(h-2*pad)/img.height); i=img.resize((round(img.width*r),round(img.height*r)),Image.LANCZOS); b.paste(i,((w-i.width)//2,(h-i.height)//2))
    mk=Image.new("L",(w,h),0); ImageDraw.Draw(mk).rounded_rectangle((0,0,w-1,h-1),26,fill=255); c.paste(b,(30,30),mk); return c
C1=card(900,230,Image.open(D/"perno.jpg").convert("RGB"),22,True); C2=card(400,400,Image.open(D/"tarima.jpg").convert("RGB").crop((250,130,660+250-0,520)))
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
CAP=[(0,1.2,"¿Le falta | un tornillo?",(0,.22,9,.50,.59)),(1.23,2.58,"¡Aquí lo tenemos!",(1.23,1.78,1.9)),(2.62,3.97,"En Tornillos MG",(2.62,2.84,3.41)),(3.99,5.44,"fabricamos | pernos de anclaje",(3.99,9,4.62,4.93,5.02)),(5.46,7.3,"y placas de acero | a la medida",(5.46,5.55,5.94,6.05,99,6.46,6.51,6.61)),(7.35,8.48,"Mándenos | las medidas",(7.35,99,7.87,8.03)),(8.5,9.76,"o el plano | por WhatsApp",(8.5,8.56,8.65,99,8.93,9.12)),(12.98,14.1,"¡Y se lo enviamos",(12.98,13.32,13.43,13.53)),(14.12,15.6,"a todo Costa Rica!",(14.0,14.12,14.42,14.7))]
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
    v=t-OFF; z=1+.045*t/DUR; fr=BG.transform((W,H),Image.AFFINE,(1/z,0,540-540/z,0,1/z,1644-1644/z),Image.BICUBIC); fr=char(fr,t)
    e=1-ease((v-7.05)/.2)
    if 4.4<v<7.3: show(fr,C1,540,665,back((v-4.4)/.3)*max(e,.01))
    if 5.5<v<7.3: show(fr,C2,800,1040,back((v-5.5)/.3)*max(e,.01))
    for a,b,tx,ts in CAP:
        if a<=v<b+.02 or(a==0 and v<0): 
            act=max([i for i,x in enumerate(ts) if x<=v] or[0]); show(fr,pill(tx.split(),82,(255,255,255,255),INK,RED,act),540,400,.9+.1*back((v-a)/.15) if v>=0 else .9)
    if 9.78<=v<12.96: show(fr,WA,540,385,.85+.15*back((v-9.78)/.25))
    if v>=15.62: show(fr,FIN,540,370,.85+.15*back((v-15.62)/.25))
    return fr
if len(sys.argv)>3:
    ts=[float(x) for x in sys.argv[3].split(",")]; o=Image.new("RGB",(360*len(ts),640))
    for i,t in enumerate(ts): o.paste(frame(t).resize((360,640),Image.LANCZOS),(360*i,0))
    o.save(OUT); sys.exit()
af="[1:a]adelay=250|250,apad[v];[v]asplit[v1][v2];[2:a]volume=0.20[m];[m][v2]sidechaincompress=threshold=0.05:ratio=4:release=300[mm];[v1][mm]amix=inputs=2:normalize=0,loudnorm=I=-15:TP=-1.5,afade=t=out:st=%.2f:d=0.9[a]"%(DUR-.9)
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",str(D/"voz.mp3"),"-i",str(D/"mus.mp3"),"-filter_complex",af,"-map","0:v","-map","[a]","-t",str(DUR),"-c:v","libx264","-crf","18","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close(); sys.exit(p.wait())
