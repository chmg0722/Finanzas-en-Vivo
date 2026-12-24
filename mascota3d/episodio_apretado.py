"""Episodio 3: "Me apretaron de más". Uso: python3 episodio_apretado.py salida.mp4 | salida.png t1,t2,..."""
from trivia import *
N=HERE/"piezas-apretado"; ROJO=(255,72,64); VERDET=(60,222,120); AMAR=(255,190,60)
Wd=json.load(open(N/"words.json")); CH=json.load(open(N/"chars.json"))
C.update(W=Wd,CH=CH,N=N,sig=58,etiqueta="Drama de taller",fin="Síganos, que viene más"); VEND=C["VEND"]=CH[-1][2]+.1; DUR=round(VEND+3.06,2); BEAT=.5454
def pre(p): a=np.array(rgba(p)).astype("float32"); a[...,:3]*=a[...,3:]/255; return a
S={k:[pre(p) for p in sorted((N/"tomas").glob(k+"*.png"))] for k in "TKL"}
clip=lambda x:min(1,max(0,x))
BGA=BG; BGD=Image.fromarray((np.array(BG).astype(float)*np.array((.55,.62,.86))).astype("uint8"))   # luz fría para el drama
def pieza(fr,k,x,y=415,dx=0,al=1):
    L=S[k]; x=min(max(0,2*x+.5)//1,len(L)-1.001) if k=="T" else min(max(0,x),len(L)-1.001); i=int(x); z=x-i; m=(L[i]*(1-z)+L[i+1]*z)*al; im=Image.fromarray(np.clip(m,0,255).astype("uint8"),"RGBA"); s=972/im.width; im=im.resize((972,int(im.height*s)),Image.LANCZOS)
    q=Image.new("RGBA",(W,H)); q.paste(im,(int(54+dx),y)); r,g,b,a=q.split(); fr.paste(ImageChops.add(Image.composite(Image.new("RGB",(W,H)),fr,a),Image.merge("RGB",(r,g,b))))
def rot(fr,tx,x,y,col,e,sz=62,an="ls"): txt(fr,tx,x,y,ar(sz,88,800),col,e,an)
def vueltas(fr,v):   # la llave da tres vueltas
    a,b=T(4),T(20)+.55
    if not a-.15<=v<b+.05: return
    e=expo((v-a+.12)/.55); o=inq((v-b+.25)/.25); f=11*clip((v-T(4)-.15)/.95)+12*clip((v-T(8)-.10)/.95)+18*clip((v-T(15)-.05)/1.75); t=v-T(15); tiem=5*clip(t/.8)*(1-clip((t-1.9)/.3))*math.sin(v*75) if t>0 else 0
    pieza(fr,"T",f,425,(1-e)*1100-o*1100+tiem)
    def par(tx,i,tx2,j,col,fin):
        if v<T(i)-.1 or v>=fin: return
        q=1-inq((v-fin+.2)/.2); rot(fr,tx,X0,345,WHITE,expo((v-T(i)+.08)/.45)*q,66); rot(fr,tx2,X0+ANCHO,345,col,expo((v-T(j)+.08)/.45)*q,66,"rs")
    titular(fr,v,T,T(12),T(15)-.25,[("Y entonces dijo...",12)],330,110)
    par("Primera vuelta",4,"Todo bien",6,VERDET,T(8)-.05); par("Segunda vuelta",8,"Aguanto...",10,AMAR,T(12)-.05)
    if T(15)-.1<=v<b: titular(fr,v,T,T(15),b-.2,[("¡Una más, por si acaso!",15)],330,130,(15,16))
def linea(fr,x0,x1,y,e,col):   # raya punteada del largo original
    d=ImageDraw.Draw(fr); x=x0
    while x<x0+(x1-x0)*e: d.line((x,y,min(x+18,x1),y),fill=col,width=5); x+=32
def equis(e):
    k=2; im=Image.new("RGBA",(320*k,320*k)); d=ImageDraw.Draw(im); g=30*k
    for (a,b,c,f),p in(((40,40,280,280),clip(e*2)),((280,40,40,280),clip(e*2-1))):
        if p>0: x1,y1=(a+(c-a)*p)*k,(b+(f-b)*p)*k; d.line((a*k,b*k,x1,y1),fill=ACC,width=g*2//2); [d.ellipse((x-g/2,y-g/2,x+g/2,y+g/2),fill=ACC) for x,y in((a*k,b*k),(x1,y1))]
    return im.resize((320,320),Image.LANCZOS)
def visto():
    k=2; im=Image.new("RGBA",(150*k,150*k)); d=ImageDraw.Draw(im); d.ellipse((4,4,296,296),fill=VERDE); d.line([(76,154),(128,206),(222,98)],fill=WHITE,width=30,joint="curve"); return im.resize((150,150),Image.LANCZOS)
VIS=visto()
def compara(fr,v):   # nuevo contra estirado
    a,b=T(21)-.12,T(38)
    if not a<=v<b: return
    e=expo((v-a)/.5); o=inq((v-b+.25)/.25); dx=(1-e)*1100-o*1100; pieza(fr,"K",15*ease((v-T(22)-.05)/.75),425,dx); q=1-o
    rot(fr,"Nuevo",XN,345,WHITE,expo((v-T(23)+.08)/.45)*q,62,"ms"); rot(fr,"Estirado",XE,345,ROJO,expo((v-T(22)+.08)/.45)*q,62,"ms")
    if v>T(23) and q>.5: linea(fr,XN-110,XE+150,YL,expo((v-T(23))/.7),(235,238,240))
    if v>T(35)-.1: pega(fr,equis(clip((v-T(35)+.1)/.32)),XE,690,1,q)
    if v>T(36): pega(fr,VIS,XN+130,560,back((v-T(36))/.3),q)
XN,XE,YL=313,767,848
def torque(fr,v):
    a,b=T(40),T(47)
    if v>=T(38)-.05 and v<a+.1: titular(fr,v,T,T(38),a-.2,[("¿La solución?",38)],380,170,(39,))
    if not a-.12<=v<b: return
    e=expo((v-a+.1)/.55); o=inq((v-b+.25)/.25); tc=T(45)+.10; pieza(fr,"L",12*ease((v-T(42)-.1)/(tc-T(42)-.1)) if v<tc else 13,440,(1-e)*1100-o*1100)
    if v<T(46)-.05: titular(fr,v,T,T(40),T(46)-.2,[("Llave de torque",40)],325,132,(42,))
    else: titular(fr,v,T,T(46),b-.2,[("¡Pare!",46)],315,190,(46,))
    u=v-tc
    if 0<u<b-tc-.2:
        d=ImageDraw.Draw(fr); r0=70+130*(1-math.exp(-u*9))
        if u<.45: [d.line((265+r0*math.cos(q),610+r0*math.sin(q),265+(r0+55)*math.cos(q),610+(r0+55)*math.sin(q)),fill=AMAR,width=int(10*(1-u/.45))+1) for q in[i*math.pi/6 for i in range(12)]]
        pega(fr,CLI,650,745,back(u/.25))
def _cl():
    f=ar(84,88,900); w=int(f.getlength("¡Clic!"))+80; im=pastilla(w,128,AMAR+(255,)); ImageDraw.Draw(im).text((w/2,66),"¡Clic!",font=f,fill=(30,26,18),anchor="mm"); return im
CLI=_cl()
def avion():
    k=2; im=Image.new("RGBA",(200*k,180*k)); d=ImageDraw.Draw(im); p=lambda L:[(x*k,y*k) for x,y in L]; d.polygon(p([(10,86),(192,8),(120,172),(88,112)]),fill=WHITE); d.polygon(p([(192,8),(88,112),(84,160)]),fill=(186,192,198)); return im.resize((130,117),Image.LANCZOS)
AV=avion()
def comparte(fr,v):
    if not T(47)-.05<=v<T(58)+.2: return
    titular(fr,v,T,T(47),T(55)-.18,[("¿Conoce a alguien",47),("que aprieta",50),("por si acaso?",52)],325,140,(52,53,54)); titular(fr,v,T,T(55),T(58)-.15,[("¡Mándele",55),("este video!",56)],325,180,(55,))
    for i in range(5):
        u=v-T(55)-.24*i
        if 0<u<1.5: pega(fr,AV,770+260*u+30*math.sin(i*2.3),1110-(330+60*(i%3))*u,back(u/.25)*(.75+.12*(i%3)),clip((T(58)+.1-v)/.25))
SEG=[(0,"triste"),(T(4)-.05,"principal"),(T(8)-.05,"explica"),(T(12)-.05,"piensa"),(T(15)+.25,"susto"),(T(23)-.05,"triste"),(T(31)-.05,"senala"),(T(38)-.05,"celebra"),(T(40)-.05,"explica"),(T(46)-.05,"pulgar"),(T(47)-.05,"piensa"),(T(55)-.05,"celular"),(T(58)-.05,"lentes")]
PAR=[1.7,T(6),T(10)+.3,T(13),T(26),T(29)+.1,T(33),T(36),T(42),T(44),T(50),T(56)]
def persona(fr,t,v):
    i=max(j for j,(a,_) in enumerate(SEG) if v>=a or j==0); t0,pose=SEG[i]; m=boca(CH,v) if 0<=v<VEND else "cerrada"
    if pose=="susto" and m=="cerrada": m="o"
    sc=.58; ax,ay=540,1650
    z=.12*back((v-1.30)/.16)+.14*back((v-1.80)/.16) if v>1.30 else 0; z*=1-ease((v-T(4)+.15)/.3); zl=.02*clip(v/1.3)*(1-ease((v-T(4)+.15)/.3))   # acercamiento de telenovela
    s2=ease((v-T(58)+.05)/.25)*(1-ease((v-VEND-.05)/.3)); sc+=z+zl+.30*s2; ay+=1000*z+250*s2; ax+=15*s2
    u=v-T(21)+.12; est=0 if u<0 else (1.75*ease(u/.45) if u<.55 else 1.15+.6*math.exp(-(u-.55)*5)*math.cos((u-.55)*17)); est*=1-back((v-T(38)+.05)/.3) if v>T(38)-.05 else 1   # queda largo hasta la solución
    tem=0 if not T(15)+.25<=v<T(21) else 7*math.sin(v*80)*clip((T(21)-v)/.3)
    bl=pose not in("lentes","susto","pulgar") and any(0<=v-b<.125 for b in PAR)
    return mascota(fr,t,pose,m,bl,sc,ax+tem,ay,v-t0 if i else 9,est,BEAT,lentes(v) if pose=="lentes" else None)
def frame(t):
    v=t-OFF; k=ease((v-T(38)+.15)/.4); fr=(BGD if k==0 else BGA if k==1 else Image.blend(BGD,BGA,k)).copy()
    if v<T(38): compara(fr,v)
    comparte(fr,v) if v>=T(55) else None
    fr=persona(fr,t,v); encabezado(fr,v); vueltas(fr,v)
    torque(fr,v)
    if v<T(55): comparte(fr,v)
    titular(fr,v,lambda i:T(i)-.12,-.2,T(4)-.3,[("Me apretaron",0),("de más",2)],325,205,(2,3)); s=58
    titular(fr,v,T,T(s),T(s+2)-.12,[("¡Y sígame!",s)],272,190,(s+1,)); titular(fr,v,T,T(s+2),VEND,[("Aquí no falta",s+3),("ni un tornillo",s+6)],272,165,(s+8,))
    cierre(fr,v); return fr
s=lambda n,i,d=0:(n,OFF+T(i)+d)
EV=[("drama",OFF+1.22),s("whoosh",4,-.2),s("matraca",4,.15),s("matraca",8,.10),s("matraca",15,.02),s("rechina",15,.75),s("golpe",20,.05),s("drama",21,-.1),s("recibe",23),s("golpe",35,.1),s("recibe",36),s("whoosh",38,-.12),s("logo",38,.05),s("whoosh",40,-.15),s("matraca",43,-.35),s("clic",45,.10),s("whoosh",47,-.12),s("envia",55),s("envia",56,.2),s("golpe",62,.32),("logo",OFF+VEND+.08)]
VOL=dict(drama=.55,matraca=.34,rechina=.40,clic=.95,recibe=.38,golpe=.6,whoosh=.35,logo=.5,envia=.35)
if __name__=="__main__": exporta(frame,sys.argv[1],DUR,N/"voz.wav",OFF,N/"mus.wav",DUR,EV,VOL,sys.argv[2] if len(sys.argv)>2 else None)
