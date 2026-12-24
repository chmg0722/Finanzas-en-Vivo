"""Trivia 1: qué significa 8.8. Uso: python3 trivia_8_8.py salida.mp4 [t1,t2,... fotos de prueba]"""
from animador import *
import random
N=HERE/"piezas-trivia"; CH=json.load(open(N/"chars.json")); WD=json.load(open(N/"words.json")); T=lambda i:WD[i][1]
OFF=.10; VEND=CH[-1][2]+.1; DUR=round(VEND+3.06,2); MUS=34.53; BEAT=.4225*.9425*DUR/MUS
CAB=[neutro(rgba(p)) for p in sorted(N.glob("cabeza/c*.png"))]
def _luz(im): a=np.array(im).astype(float); a[...,:3]=np.clip((a[...,:3]/255)**1.12*1.55,0,1)*255; return Image.fromarray(a.astype("uint8"),"RGBA")
CAB=[_luz(c) for c in CAB]; LEN=rgba(N/"lentes_solos.png")
#  (desde, pose)
SEG=[(0,"piensa"),(T(29)-.06,"celebra"),(T(32)-.05,"explica"),(T(46)-.05,"principal"),(T(59)-.05,"celular"),(T(65)-.05,"lentes")]
def lentes(v):
    e=min(1,max(0,(v-T(69)+.1)/.42)); y=-560*(1-e*e) if e<1 else -10*abs(math.sin((v-T(69)-.32)*14))*math.exp(-(v-T(69)-.32)*7)
    def f(s):
        if v<T(69)-.1: return
        q=Image.new("RGBA",s.size); q.paste(LEN,(0,int(y))); s.alpha_composite(q)
    return f
def personaje(fr,t,v):
    i=max(j for j,(a,_) in enumerate(SEG) if v>=a or j==0); t0,pose=SEG[i]; m=boca(CH,v) if 0<=v<VEND else "cerrada"
    q=ease((v-T(13)+.15)/.4); c=ease((v-T(26)+.2)/.4)*(1-ease((v-T(29)+.1)/.3)); e=back((t-.05)/.42)
    sc=.62-.04*q; ax=235+305*q-150*c; ay=(2160+(1-e)*700)*(1-q)+1650*q
    z=ease((v-T(65)+.05)/.25)*(1-ease((v-VEND-.05)/.3)); sc+=.30*z; ay+=250*z; ax+=15*z
    u=v-T(58)+.05; est=(ease(u/.35) if u<.45 else math.exp(-(u-.45)*6)*math.cos((u-.45)*20)) if 0<u<1.2 else 0
    bl=pose not in("lentes",) and any(0<=v-b<.125 for b in(T(12)+.1,T(24),T(41),T(52),T(63)))
    return mascota(fr,t,pose,m,bl,sc,ax,ay,v-t0 if i else 9,est,BEAT,lentes(v) if pose=="lentes" else None)
# ---------- encabezado del programa
def encabezado(fr,v):
    e=suave((v+.05)/.6)*(1-inq((v-T(65)+.15)/.2))
    if e<=.01: return
    f=ar(44,92,800); a="¿Le falta un tornillo?"; w=int(f.getlength(a))+56; L=Image.new("RGBA",(W,80)); p=pastilla(w,72,ACC); L.paste(p,(X0,4),p); d=ImageDraw.Draw(L); d.text((X0+28,40),a,font=f,fill=WHITE,anchor="lm"); d.text((X0+w+24,40),"Trivia 1",font=ar(44,92,600),fill=MUTE,anchor="lm")
    L.putalpha(L.getchannel("A").point(lambda q:int(q*e))); fr.paste(L,(0,int(236-(1-e)*50)),L)
def cabeza(fr,v):
    o=ease((v-T(13)+.2)/.35)
    if o>=1: return
    i=min(len(CAB)-1,int(max(0,v+OFF)*FPS*.9)); s=.98*(.94+.06*suave((v+OFF)/.7))*(1+.02*math.sin(v*2.2)); pega(fr,CAB[i],700+o*900,1000,s,1)
OP=[("A","El tamaño",13),("B","La resistencia",16),("C","Lo que cuesta en dólares",19)]
def opcion(l,tx,est,al):
    w,h=ANCHO,132; im=pastilla(w,h,{0:TINTA+(236,),1:VERDE+(255,),2:TINTA+(236,)}[est],30); d=ImageDraw.Draw(im); b=pastilla(96,96,(255,255,255,255) if est!=2 else ACERO+(255,),24); im.alpha_composite(b,(18,18)); d.text((66,68),l,font=ar(70,80,900),fill=VERDE if est==1 else TINTA,anchor="mm"); d.text((144,68),tx,font=ar(62,90,700),fill=WHITE if est!=2 else (150,151,153),anchor="lm")
    if est==1: d.line([(w-108,68),(w-84,92),(w-42,42)],fill=WHITE,width=13,joint="curve")
    return im
OPS={(i,e):opcion(l,t,e,1) for i,(l,t,_) in enumerate(OP) for e in(0,1,2)}
def opciones(fr,v):
    if not T(13)-.2<=v<T(32)+.2: return
    o=inq((v-T(32)+.1)/.3); r=v>=T(30)
    for i,(_,_,w) in enumerate(OP):
        e=expo((v-T(w)+.08)/.5)
        if e<=0: continue
        est=0 if not r else 1 if i==1 else 2; p=1+(.06*math.exp(-(v-T(30))*7)*math.cos((v-T(30))*18) if r and i==1 else 0); pega(fr,OPS[i,est],540+(1-e)*1000-o*1150,532+i*150,p)
def cuenta(fr,v):
    for n,i,b in((3,26,T(27)),(2,27,T(28)),(1,28,T(29))):
        if T(i)-.03<=v<b-.03:
            u=v-T(i)+.03; k=2; R=150; im=Image.new("RGBA",(R*2*k,R*2*k)); d=ImageDraw.Draw(im); d.ellipse((6,6,R*2*k-6,R*2*k-6),fill=ACC); d.arc((30,30,R*2*k-30,R*2*k-30),-90,-90+360*(1-u/(b-T(i))),fill=WHITE,width=20); im=im.resize((R*2,R*2),Image.LANCZOS); ImageDraw.Draw(im).text((R,R+4),str(n),font=ar(200,70,900),fill=WHITE,anchor="mm"); pega(fr,im,840,1210,.7+.3*back(u/.22))
random.seed(5); BO=[neutro(rgba(D/f"b{i}.png")) for i in range(6)]; LL=[(random.choice(BO),random.uniform(30,1050),random.uniform(.28,.7),random.uniform(0,.5),random.uniform(0,360),random.uniform(-300,300)) for _ in range(26)]
def fiesta(fr,v):
    for im,x,s,d,a,g in LL:
        u=v-T(29)-d
        if not 0<u<1.5: continue
        y=-150+900*u+1300*u*u
        if y<2050: pega(fr,im,x,y,s,1,a+g*u)
def ochos(fr,v):   # 8.8 grande: el bloque rojo se corre a la cifra que se explica
    if not T(32)-.1<=v<T(59): return
    e=expo((v-T(32)+.08)/.5)*(1-inq((v-T(59)+.25)/.2)); f=ar(250,72,900); L=Image.new("RGBA",(W,260)); d=ImageDraw.Draw(L); x=X0; b=225+(1-e)*260; k=ease((v-T(46)+.05)/.25); mix=lambda a,c,q:tuple(int(a[i]+(c[i]-a[i])*q) for i in range(3)); G=(140,141,143); w,p=f.getlength("8"),f.getlength("."); g=38; x2=x+w+p+g*2; xb=x+(x2-x)*k; bloque(L,xb,xb+w,b,f,"8",e)
    for c,xc,col in(("8",x,mix(WHITE,G,k)),(".",x+w+g,G),("8",x2,mix(G,WHITE,k))): d.text((xc,b),c,font=f,fill=col,anchor="ls")
    fr.paste(L,(0,318),L)
def carro(k=4):
    w,h=112,64; im=Image.new("RGBA",(w*k,h*k)); d=ImageDraw.Draw(im); s=lambda *q:[a*k for a in q]; C=CLARO+(255,)
    d.polygon(s(24,30,38,8,74,8,90,30),fill=C); d.rounded_rectangle(s(4,27,108,50),9*k,fill=C); d.polygon(s(33,28,42,13,55,13,55,28),fill=(40,44,49,255)); d.polygon(s(59,28,59,13,71,13,82,28),fill=(40,44,49,255))
    for c in(28,84): d.ellipse(s(c-13,37,c+13,63),fill=(24,26,29,255)); d.ellipse(s(c-6,44,c+6,56),fill=C)
    return im.resize((w,h),Image.LANCZOS)
CAR=carro()
def txt(fr,s,x,y,f,col,e,anchor="ls"):
    if e<=.01: return
    h=int(f.size*1.35); L=Image.new("RGBA",(W,h)); ImageDraw.Draw(L).text((x,f.size+(1-e)*h),s,font=f,fill=col,anchor=anchor); fr.paste(L,(0,int(y)),L)
def primero(fr,v):
    if not T(35)-.1<=v<T(46): return
    o=1-inq((v-T(46)+.2)/.2); e=expo((v-T(40)+.1)/.5)*o; n=int(round(8000*ease((v-T(40)+.05)/.75),-2)); txt(fr,f"{n} kg",X0+ANCHO,345,ar(168,66,900),WHITE,e,"rs"); txt(fr,"en cada centímetro cuadrado",X0,585,ar(66,90,700),MUTE,expo((v-T(36)+.08)/.45)*o)
    for i in range(8):
        a=T(43)+.09*i; q=back((v-a)/.25) if v>a else 0
        if q>0: pega(fr,CAR,X0+56+(i%4)*(ANCHO-112)/3,745+(i//4)*105,1.25*q*o)
def segundo(fr,v):
    if not T(48)-.1<=v<T(59): return
    o=1-inq((v-T(59)+.25)/.2); g=ease((v-T(49)+.05)/1.05); e=expo((v-T(49)+.1)/.5)*o; txt(fr,f"{int(round(80*g))} %",X0+ANCHO,345,ar(190,66,900),WHITE,e,"rs"); txt(fr,"de la carga máxima",X0,585,ar(66,90,700),MUTE,expo((v-T(52)+.08)/.45)*o)
    a=expo((v-T(48)+.08)/.5)*o
    if a>.02:
        im=Image.new("RGBA",(ANCHO*2,150)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,20,ANCHO*2-1,130),55,fill=MUTE+(int(255*a),)); wd=ANCHO*2*.8*g
        if wd>110: d.rounded_rectangle((0,20,wd,130),55,fill=ACC+(int(255*a),))
        im=im.resize((ANCHO,75),Image.LANCZOS); fr.paste(im,(X0,715),im); d=ImageDraw.Draw(fr); q=expo((v-T(55))/.4)*o
        if q>.05: x=X0+ANCHO*.8; d.line((x,725,x,780),fill=TINTA,width=6); d.line((x,782,x,782+26*q),fill=WHITE,width=6)
        txt(fr,"aquí empieza a estirarse",X0+ANCHO,790,ar(60,90,800),WHITE,q,"rs")
def burbuja(l,c,lt=WHITE):
    k=2; im=Image.new("RGBA",(300,240)); d=ImageDraw.Draw(im); d.rounded_rectangle((4,4,296,184),70,fill=c); d.polygon([(60,170),(130,170),(56,232)],fill=c); d.text((150,96),l,font=ar(130,85,900),fill=lt,anchor="mm"); return im.resize((150,120),Image.LANCZOS)
def corazon():
    im=Image.new("RGBA",(240,240)); d=ImageDraw.Draw(im); d.ellipse((20,30,130,140),fill=ACC); d.ellipse((110,30,220,140),fill=ACC); d.polygon([(28,110),(212,110),(120,220)],fill=ACC); return im.resize((96,96),Image.LANCZOS)
BU=[burbuja("B",VERDE),burbuja("A",ACERO),burbuja("C",WHITE,TINTA),corazon()]
def comenta(fr,v):
    if not T(59)<=v<T(65)+.3: return
    o=1-ease((v-T(65)+.1)/.3)
    for i in range(9):
        a=T(60)+.24*i; u=v-a
        if u<=0: continue
        k=(0,3,1,0,3,2,3,0,3)[i]; pega(fr,BU[k],(905,700,960,790,860,640,930,740,880)[i]+26*math.sin(i*2.1+u*2),1120-290*(1-math.exp(-u*1.3)),back(u/.3),max(0,min(1,(1.5-u)/.5))*o)
def cierre(fr,v):
    u=v-VEND-.08
    if u<0: return
    q=lambda a,d=1.0:suave((u-a)/d); pon_logo(fr,272,ease(u/.6),q(.2,.6)); d=ImageDraw.Draw(fr); e=ease((u-.35)/.7)
    if e>.01: d.rounded_rectangle((X0,546,X0+ANCHO*e,552),3,fill=ACC)
    txt(fr,"Síganos para la próxima trivia",X0,580,ar(tam(["Síganos para la próxima trivia"],90,88,800),88,800),WHITE,q(.5,.9)); txt(fr,"WhatsApp 8370-4751",X0,704,ar(46,88,800),WHITE,q(.8,.9)); txt(fr,"tornillos-ferreteros.com",X0+ANCHO,712,ar(38,88,600),MUTE,q(1.0,.9),"rs")
def frame(t):
    v=t-OFF; fr=BG.copy(); cabeza(fr,v); comenta(fr,v); fr=personaje(fr,t,v); fiesta(fr,v); encabezado(fr,v); opciones(fr,v); cuenta(fr,v); ochos(fr,v); primero(fr,v); segundo(fr,v)
    if v<T(13)-.05:
        Q=lambda i:{0:T(1),1:T(2),2:T(3),3:T(4)}[i]; titular(fr,v,Q,0,T(13)-.3,[("¿Qué significa",0),("el 8.8?",2)],325,150,(3,))
    elif v<T(32): titular(fr,v,lambda i:T(13)-.1,T(13)-.1,T(32)-.25,[("¿Qué significa el 8.8?",0)],325,120,(3,))
    titular(fr,v,T,T(59),T(65)-.2,[("¿Le atinó?",59),("Cuénteme en los",61),("comentarios",64)],325,130,(64,))
    titular(fr,v,T,T(65),T(67)-.12,[("¡Y sígame!",65)],272,190,(66,)); titular(fr,v,T,T(67),VEND,[("Aquí no falta",68),("ni un tornillo",71)],272,165,(73,))
    cierre(fr,v); return fr
ev=[("whoosh",.02),("recibe",OFF+T(4)),*[("recibe",OFF+T(i)) for i in(13,16,19)],*[("clink",OFF+T(i)) for i in(26,27,28)],("logo",OFF+T(30)-.05),("lluvia",OFF+T(29)+.15),("whoosh",OFF+T(32)-.15),("whoosh",OFF+T(46)-.15),*[("recibe",OFF+T(43)+.18*i) for i in range(4)],("whoosh",OFF+T(58)),("whoosh",OFF+T(59)-.15),*[("recibe",OFF+T(60)+.48*i) for i in range(4)],("golpe",OFF+T(69)+.32),("logo",OFF+VEND+.08)]
if __name__=="__main__": exporta(frame,sys.argv[1],DUR,N/"voz.wav",OFF,N/"mus.wav",MUS,ev,dict(recibe=.38,golpe=.7,lluvia=.5,whoosh=.35,clink=.45,logo=.6),sys.argv[2] if len(sys.argv)>2 else None)
