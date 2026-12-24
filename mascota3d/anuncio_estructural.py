"""Anuncio de tornillos estructurales A325 y A490. Uso: python3 anuncio_estructural.py salida.mp4 | salida.png t1,t2,..."""
from cabezas import *
from telefono import numero,cierre_tel
N=EST; Wd=json.load(open(N/"words.json")); CH=json.load(open(N/"chars.json")); VEND=CH[-1][2]+.1; DUR=round(VEND+3.75,2); MUS=30.92; BEAT=.4225*.9425*DUR/MUS; C.update(W=Wd,CH=CH,sig=57,es=4)
BGO=Image.fromarray((np.array(BG).astype(float)*np.array((.40,.43,.50))).astype("uint8"))
def edificio(fr,v):
    b=T(6)-.12; o=inq((v-b+.05)/.35)
    if v<b+.3: toma(fr,"E",9+(v+OFF)*FPS*.62,590+(-6*max(0,v)),-o*1150,1080)
def cabezas_(fr,v):
    a,b=T(6),T(13)-.08
    if not a-.1<=v<b+.3: return
    o=inq((v-b)/.3)
    for m,i,x in(("A325",6,300),("A490",10,780)):
        e=expo((v-T(i)+.12)/.55); 
        if e>0: cabeza(fr,m,v-T(i)+.12,x-20,780-(1-e)*900-o*0+o*1200,.60,desde=8)
        e2=expo((v-T(i)+.05)/.5)*(1-o); txt(fr,m,x,318,ar(178,68,900),WHITE if i==6 else ACC,e2,"ms")
    txt(fr,"ASTM F3125",540,528,ar(50,88,600),MUTE,expo((v-T(12))/.5)*(1-o),"ms")
def juego(fr,v):
    a,b=T(13),T(24)-.08
    if not a-.1<=v<b+.3: return
    e=expo((v-a+.1)/.55); o=inq((v-b)/.3); toma(fr,"U",13*clip((v-a)/.8)+14*clip((v-T(15))/1.5)+9*clip((v-T(18))/.9),485,(1-e)*1100-o*1150)
    titular(fr,v,T,T(13),T(18)-.18,[("Se los conseguimos",13),("bajo pedido",16)],245,116,(16,17)); titular(fr,v,T,T(18),b-.15,[("Con su tuerca",18),("y su arandela",21)],245,116,(20,23))
FW,FH=800,600
MK=Image.new("L",(FW*2,FH*2),0); ImageDraw.Draw(MK).rounded_rectangle((0,0,FW*2-1,FH*2-1),68,fill=255); MK=MK.resize((FW,FH),Image.LANCZOS); SH=Image.new("L",(FW+160,FH+160),0); ImageDraw.Draw(SH).rounded_rectangle((80,95,FW+80,FH+95),34,fill=150); SH=SH.filter(ImageFilter.GaussianBlur(30))
def tarjeta(im):
    k=max(FW/im.width,FH/im.height); im=im.convert("RGB").resize((int(im.width*k)+1,int(im.height*k)+1),Image.LANCZOS); x,y=(im.width-FW)//2,(im.height-FH)//2; c=Image.new("RGBA",(FW+160,FH+160)); c.putalpha(SH); e=Image.new("RGBA",c.size); e.paste(im.crop((x,y,x+FW,y+FH)),(80,80),MK); return Image.alpha_composite(c,e)
def plano():
    c=Image.new("RGB",(FW,FH),(20,58,104)); d=ImageDraw.Draw(c); LN=(236,243,250); AM=(255,196,84)
    for i in range(0,FW,25): d.line((i,0,i,FH),fill=(29,70,120) if i%125 else (40,84,138))
    for i in range(0,FH,25): d.line((0,i,FW,i),fill=(29,70,120) if i%125 else (40,84,138))
    d.polygon([(120,215),(200,215),(200,345),(120,345)],outline=LN,width=5); d.line((120,258,200,258),fill=LN,width=3); d.line((120,302,200,302),fill=LN,width=3); d.rectangle((200,245,660,315),outline=LN,width=5)
    for x in range(470,656,12): d.line((x,247,x+6,313),fill=(150,190,232),width=2)
    for a,b,y,tx in((200,660,150,"L según plano"),(464,660,400,"Rosca")): d.line((a,y,b,y),fill=AM,width=3); [d.line((q,y-14,q,y+14),fill=AM,width=3) for q in(a,b)]; d.text(((a+b)/2,y-28 if y<200 else y+34),tx,font=ar(38,100,600),fill=(255,214,130),anchor="mm")
    d.text((400,505),"Pieza especial",font=ar(44,100,700),fill=LN,anchor="mm"); return c
corte=Image.open(D/"corte.jpg"); FO=[tarjeta(corte.crop((420,170,1198,668))),tarjeta(Image.open(HERE/"piezas-pernos/roscado.jpg").crop((620,255,1152,654))),tarjeta(plano())]
def especial(fr,v):   # detrás de la mascota
    b=T(34)-.05
    if not T(24)-.1<=v<b+.3: return
    o=inq((v-b)/.3); G=((T(26)-.05,0,2.2),(T(30)-.05,1,-2.0),(T(33)-.12,2,1.4))
    for j,(t,n,r) in enumerate(G):
        if v<t: continue
        e=expo((v-t)/.6); enc=sum(expo((v-q)/.55) for q,_,_ in G[j+1:]); pega(fr,FO[n],540+(1-e)*(-160 if r<0 else 160)-o*1250,860+(1-e)*1250-enc*42,(1-.07*enc)*.94,1,r+enc*2.4)
def textos(fr,v):
    titular(fr,v,T,0,T(4)-.2,[("¿Qué sostiene",0),("este edificio?",2)],258,160,(3,)); titular(fr,v,T,T(4),T(6)-.22,[("¡Tornillos",4),("estructurales!",5)],250,170,(5,))
    titular(fr,v,T,T(24),T(28)-.18,[("¿Necesita una",24),("pieza especial?",26)],262,140,(26,27)); titular(fr,v,T,T(28),T(34)-.2,[("¡Se la fabricamos",28),("según su plano!",31)],262,140,(30,))
    titular(fr,v,T,T(34),T(39)-.25,[("Mándenos su lista",34),("por WhatsApp",37)],380,140,(36,)); titular(fr,v,T,T(49),T(57)-.25,[("Se lo enviamos",50),("a todo Costa Rica",53)],380,140,(55,56))
    titular(fr,v,T,T(59),VEND,[("Donde no falta",59),("ni un tornillo",62)],272,165,(64,))
    a,b=T(57)-.12,T(59)-.32
    if a<=v<b+.25: pon_logo(fr,285-ease((v-b)/.25)*40,ease((v-a)/.7),suave((v-T(58)+.1)/.6),1-ease((v-b)/.25))
SEG=[(0,"senala"),(T(4)-.05,"celebra"),(T(6)-.05,"senala"),(T(13)-.05,"explica"),(T(18)-.05,"pulgar"),(T(24)-.05,"piensa"),(T(28)-.05,"principal"),(T(33)-.05,"pulgar"),(T(34)-.05,"celular"),(T(39)-.05,"senala"),(T(49)-.05,"pulgar"),(T(57)-.05,"saludo"),(VEND+.12,"pulgar")]
PAR=[T(3)+.5,T(8),T(15),T(27),T(36),T(42),T(47),T(60)]
def persona(fr,t,v):
    i=max(j for j,(a,_) in enumerate(SEG) if v>=a or j==0); t0,pose=SEG[i]; m=boca(CH,v) if 0<=v<VEND else "cerrada"; q=ease((v-T(6)+.12)/.4); e=back((t-.12)/.42)
    z=ease((v-T(57)+.05)/.25)*(1-ease((v-VEND-.1)/.25)); sc=.55+.03*q+.30*z; ax=215+325*q+15*z; ay=(2130+(1-e)*700)*(1-q)+1650*q+250*z
    return mascota(fr,t,pose,m,pose!="pulgar" and any(0<=v-b<.125 for b in PAR),sc,ax,ay,v-t0 if i else 9,0,BEAT)
def frame(t):
    v=t-OFF; k=ease((v-T(6)+.12)/.3); fr=(BGO if k==0 else BG if k==1 else Image.blend(BGO,BG,k)).copy(); edificio(fr,v); especial(fr,v); juego_f=v<T(24)+.3
    if juego_f: cabezas_(fr,v); juego(fr,v)
    fr=persona(fr,t,v); fiesta(fr,v); textos(fr,v); numero(fr,v,(T(39),T(42),T(43),T(46)),T(49)-.55); cierre_tel(fr,v,VEND); return fr
s=lambda n,i,d=0:(n,OFF+T(i)+d)
EV=[("whoosh",.02),*[("clink",.35+.22*i) for i in range(8)],s("logo",4,-.05),s("lluvia",4,.15),s("golpe",6,.1),s("golpe",10,.1),s("whoosh",13,-.15),s("clink",15,.2),s("clink",16,.1),s("clink",17),s("recibe",20),s("recibe",23),s("whoosh",24,-.12),s("recibe",26),s("recibe",30),s("recibe",33),s("whoosh",34,-.15),s("whoosh",39,-.2),s("clink",39,.35),s("clink",42,.35),s("clink",43,.35),s("clink",46,.35),s("whoosh",49,-.2),s("whoosh",57,-.2),("logo",OFF+VEND+.12)]
if __name__=="__main__": exporta(frame,sys.argv[1],DUR,N/"voz.wav",OFF,HERE/"piezas-pernos/mus.wav",MUS,EV,dict(recibe=.38,golpe=.6,lluvia=.5,whoosh=.35,clink=.18,logo=.7),sys.argv[2] if len(sys.argv)>2 else None)
