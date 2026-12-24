"""Base para los episodios de la mascota: personaje que habla, letras, logo, audio y exportación."""
import json,math,subprocess,pathlib,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
HERE=pathlib.Path(__file__).resolve().parent; D=HERE/"piezas"; W,H,FPS=1080,1920,24
rgba=lambda p:Image.open(p).convert("RGBA")
def borde(im):   # difumina la sombra del piso antes de llegar al borde de la pieza
    a=np.array(im).astype(float); h,w=a.shape[:2]; x=np.minimum(np.arange(w),w-1-np.arange(w))/230; y=(h-1-np.arange(h))/110
    e=np.clip(np.minimum(x[None,:],y[:,None]),0,1); e=e*e*(3-2*e); al=a[...,3]; k=np.clip((al-150)/70,0,1); a[...,3]=al*(k+(1-k)*e); return Image.fromarray(a.astype("uint8"),"RGBA")
P={p.stem:borde(rgba(p)) for p in (HERE/"transparente").glob("*.png")}
F=(400,375); M={m:rgba(D/f"m_{m}.png") for m in("cerrada","chica","media","abierta","o")}; BL=rgba(D/"parpadeo.png"); HAND=[rgba(D/f"mano_{i}.png") for i in range(4)]
_t=lambda n:rgba(D/f"t_{n}.png") if (D/f"t_{n}.png").exists() else None
MT={m:_t(m) for m in M}; BLT=_t("parpadeo"); TRISTES=("triste","susto")   # boca y ojos de las poses tristes
def soft(w,h,f=9):
    m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rectangle((f,f,w-f,h-f),fill=255); return m.filter(ImageFilter.GaussianBlur(f/2.2))
def put(base,crop,org,box,f=9):
    x0,y0,x1,y1=box; base.paste(crop.crop((x0-org[0],y0-org[1],x1-org[0],y1-org[1])),(x0,y0),soft(x1-x0,y1-y0,f))
MB,EB=(440,546,704,662),(420,378,726,560)
def boca(CH,v):
    for c,a,b in CH:
        if a<=v<b:
            c=c.lower(); return "abierta" if c in "aá" else "media" if c in "eé" else "o" if c in "oóuú" else "cerrada" if c in "mbp .,!?¡¿:" else "chica"
    return "cerrada"
cache={}
def sprite(pose,m,blink,hand):
    k=(pose,m,blink,hand)
    if k not in cache:
        s=P[pose].copy()
        if hand is not None: s.paste(HAND[hand].crop((0,8,392,452)),(0,408))
        tr=pose in TRISTES
        if blink and pose!="pulgar": put(s,BLT if tr else BL,F,EB)
        if m and tr: put(s,MT[m],F,(440,554,704,662) if blink else MB,3 if blink else 9)
        elif m: put(s,M[m],F,(440,554,704,662),3) if blink or pose=="pulgar" else put(s,M[m],F,MB)
        r,g,b,a=s.split(); z=Image.new("L",s.size,0); pm=Image.composite(s.convert("RGB"),Image.new("RGB",s.size),a); pm.putalpha(a); cache[k]=pm
    return cache[k]
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def back(x): x=min(1,max(0,x)); return 1+2.2*(x-1)**3+1.2*(x-1)**2
def mascota(fr,t,pose,m=None,blink=False,sc=.58,ax=540,ay=1644,pop=0,estira=0,beat=.42,extra=None):
    """ax, ay: posición de los pies. pop: segundos desde el cambio de pose. estira: 0 a 1, se alarga."""
    hand=None
    if pose=="saludo": q=math.sin(t*2*math.pi*1.7); hand=0 if q<-.75 else 1 if q<-.25 else None if q<.25 else 2 if q<.75 else 3
    s=sprite(pose,m,blink,hand)
    if extra: s=s.copy(); extra(s)
    p=.08*math.exp(-pop*9)*math.cos(pop*22); talk=.010 if m in("abierta","o") else 0; ay-=9*abs(math.sin(math.pi*t/beat))
    sy=sc*(1+.006*math.sin(t*3.4)-p+talk+.17*estira); sx=sc*(1-.004*math.sin(t*3.4)+p*.7-talk*.5-.09*estira); r=math.radians(1.3*math.sin(t*2.6)); c,n=math.cos(r),math.sin(r)
    A=(c/sx,n/sx,AX-(ax*c+ay*n)/sx,-n/sy,c/sy,AY-(-ax*n+ay*c)/sy); q=s.transform((W,H),Image.AFFINE,A,Image.BICUBIC); a=q.getchannel("A")
    return ImageChops.add(Image.composite(Image.new("RGB",(W,H)),fr,a),q.convert("RGB"))
AX,AY=555,1284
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
def titular(fr,v,T,a,b,lines,y,mx=150,hot=(),x0=X0):
    """T(i): segundo en que se dice la palabra i. lines: [(texto, índice de su primera palabra)]"""
    if not a-.05<=v<b+.2: return
    n=tam([l for l,_ in lines],mx); f=ar(n); lh=int(n*1.02); out=inq((v-b)/.2)
    for j,(l,i) in enumerate(lines):
        box=Image.new("RGBA",(W,int(n*1.3))); x=x0; base=int(n*.98)
        for q,w in enumerate(l.split()):
            e=expo((v-T(i+q)+.07)/.42)
            if e>0: shadow_text(box,(x,base+(1-e)*n*1.2-out*n*1.35),w,f,ACC if i+q in hot else WHITE)
            x+=f.getlength(w+" ")
        fr.paste(box,(0,int(y+j*lh)),box)
suave=lambda x:1-(1-min(1,max(0,x)))**4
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
def pega(fr,im,cx,cy,s=1,a=1,rot=0):
    if s<=.02 or a<=0: return
    q=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.BICUBIC) if abs(s-1)>.004 else im
    if rot: q=q.rotate(rot,Image.BICUBIC,expand=True)
    if a<1: q=q.copy(); q.putalpha(q.getchannel("A").point(lambda p:int(p*a)))
    fr.paste(q,(int(cx-q.width/2),int(cy-q.height/2)),q)
def pastilla(w,h,col,r=None,k=2):
    im=Image.new("RGBA",(w*k,h*k)); ImageDraw.Draw(im).rounded_rectangle((0,0,w*k-1,h*k-1),(r or h//2)*k,fill=col); return im.resize((w,h),Image.LANCZOS)
BG=Image.open(D/"fondo.png").convert("RGB")
_y=np.arange(H)[:,None,None]; _k=.74-.44*np.clip((_y-650)/750,0,1); BG=Image.fromarray((np.array(BG)*(1-_k)+np.array((17,18,20))*_k).astype("uint8"))
_FR=None
def _fb(i): return _FR(i/FPS).convert("RGB").tobytes()
def pon_pre(fr,A,ancho,x,y):
    """Pega una toma cuyo color ya viene multiplicado por la transparencia. Se escala canal por canal: como RGBA, Pillow multiplica otra vez y deja un filo punteado."""
    A=np.clip(A,0,255).astype("uint8"); h=int(A.shape[0]*ancho/A.shape[1]); C4=[]
    for i in range(4): c=Image.new("L",(W,H)); c.paste(Image.fromarray(A[...,i]).resize((ancho,h),Image.LANCZOS),(int(x),int(y))); C4.append(c)
    a=C4[3]; fr.paste(ImageChops.add(Image.composite(Image.new("RGB",(W,H)),fr,a),Image.merge("RGB",[ImageChops.darker(c,a) for c in C4[:3]])))
def exporta(frame,out,DUR,voz,OFF,mus,durmus,ev,VOL,prueba=None):
    """ev: [(sonido, segundo)] con archivos de piezas/"""
    global _FR
    if prueba:
        ts=[float(x) for x in prueba.split(",")]; o=Image.new("RGB",(360*len(ts),640))
        for i,t in enumerate(ts): o.paste(frame(t).resize((360,640),Image.LANCZOS),(360*i,0))
        o.save(out); return
    inp=[x for n,_ in ev for x in("-i",str(D/f"{n}.wav"))]; ms=lambda x:int(max(0,x)*1000)
    af=f"[1:a]adelay={ms(OFF)},apad[v];[v]asplit[v1][v2];[2:a]atempo={durmus/DUR:.4f},aformat=channel_layouts=stereo,volume=0.42[m];[m][v2]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=250[mm];"+"".join(f"[{i+3}:a]volume={VOL.get(n,.4)},adelay={ms(t)}[e{i}];" for i,(n,t) in enumerate(ev))+"[v1][mm]"+"".join(f"[e{i}]" for i in range(len(ev)))+f"amix=inputs={len(ev)+2}:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5,afade=t=out:st={DUR-.35}:d=0.35[a]"
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",str(voz),"-i",str(mus),*inp,"-filter_complex",af,"-map","0:v","-map","[a]","-t",str(DUR),"-c:v","libx264","-crf","18","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",out],stdin=subprocess.PIPE)
    from multiprocessing import get_context
    _FR=frame
    with get_context("fork").Pool(4) as pool:
        for x in pool.imap(_fb,range(int(DUR*FPS)),chunksize=6): p.stdin.write(x)
    p.stdin.close(); p.wait()
