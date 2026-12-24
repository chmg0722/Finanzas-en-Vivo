"""Anuncio de tornillos estructurales A325 y A490. Uso: python3 anuncio_estructural.py salida.mp4 | salida.png t1,t2,..."""
from cabezas import *
from telefono import numero,cierre_tel
N=EST; Wd=json.load(open(N/"words.json")); CH=json.load(open(N/"chars.json")); VEND=CH[-1][2]+.1; DUR=round(VEND+3.75,2); MUS=30.92; BEAT=.4225*.9425*DUR/MUS; C.update(W=Wd,CH=CH,sig=56,es=4)
BGO=Image.fromarray((np.array(BG).astype(float)*np.array((.42,.42,.43))).astype("uint8"))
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
        e2=expo((v-T(i)+.05)/.5)*(1-o); rotulo(fr,m,x,318,ar(150,70,900),ACC,e2,"ms")
    txt(fr,"ASTM F3125",540,528,ar(50,88,600),MUTE,expo((v-T(12))/.5)*(1-o),"ms")
def juego(fr,v):
    a,b=T(13),T(23)-.08
    if not a-.1<=v<b+.3: return
    e=expo((v-a+.1)/.55); o=inq((v-b)/.3); toma(fr,"U",13*clip((v-a)/.8)+14*clip((v-T(14))/1.2)+9*clip((v-T(17))/.9),485,(1-e)*1100-o*1150)
    titular(fr,v,T,T(13),T(17)-.18,[("¡Los tenemos",13),("en stock!",15)],240,132,(16,)); titular(fr,v,T,T(17),b-.15,[("Con su tuerca",17),("y su arandela",20)],245,116,(19,22))
FW,FH=800,600
MK=Image.new("L",(FW*2,FH*2),0); ImageDraw.Draw(MK).rounded_rectangle((0,0,FW*2-1,FH*2-1),68,fill=255); MK=MK.resize((FW,FH),Image.LANCZOS); SH=Image.new("L",(FW+160,FH+160),0); ImageDraw.Draw(SH).rounded_rectangle((80,95,FW+80,FH+95),34,fill=150); SH=SH.filter(ImageFilter.GaussianBlur(30))
def tarjeta(im):
    k=max(FW/im.width,FH/im.height); im=im.convert("RGB").resize((int(im.width*k)+1,int(im.height*k)+1),Image.LANCZOS); x,y=(im.width-FW)//2,(im.height-FH)//2; c=Image.new("RGBA",(FW+160,FH+160)); c.putalpha(SH); e=Image.new("RGBA",c.size); e.paste(im.crop((x,y,x+FW,y+FH)),(80,80),MK); return Image.alpha_composite(c,e)
def plano():
    c=Image.new("RGB",(FW,FH),(250,250,250)); d=ImageDraw.Draw(c); LN=TINTA; AM=ACC   # plano en papel: líneas negras y medidas en rojo
    for i in range(0,FW,25): d.line((i,0,i,FH),fill=CLARO if i%125 else MUTE)
    for i in range(0,FH,25): d.line((0,i,FW,i),fill=CLARO if i%125 else MUTE)
    d.polygon([(120,215),(200,215),(200,345),(120,345)],outline=LN,width=5); d.line((120,258,200,258),fill=LN,width=3); d.line((120,302,200,302),fill=LN,width=3); d.rectangle((200,245,660,315),outline=LN,width=5)
    for x in range(470,656,12): d.line((x,247,x+6,313),fill=ACERO,width=2)
    for a,b,y,tx in((200,660,150,"L según plano"),(464,660,400,"Rosca")): d.line((a,y,b,y),fill=AM,width=3); [d.line((q,y-14,q,y+14),fill=AM,width=3) for q in(a,b)]; d.text(((a+b)/2,y-28 if y<200 else y+34),tx,font=ar(38,100,700),fill=ACC,anchor="mm")
    d.text((400,505),"Pieza especial",font=ar(44,100,700),fill=LN,anchor="mm"); return c
corte=Image.open(D/"corte.jpg"); FO=[tarjeta(foto_marca(corte.crop((420,170,1198,668)),(0,0,362,235))),tarjeta(foto_marca(Image.open(HERE/"piezas-pernos/roscado.jpg").crop((620,255,1152,654)))),tarjeta(plano())]
def especial(fr,v):   # detrás de la mascota
    b=T(33)-.05
    if not T(23)-.1<=v<b+.3: return
    o=inq((v-b)/.3); G=((T(25)-.05,0,2.2),(T(29)-.05,1,-2.0),(T(32)-.12,2,1.4))
    for j,(t,n,r) in enumerate(G):
        if v<t: continue
        e=expo((v-t)/.6); enc=sum(expo((v-q)/.55) for q,_,_ in G[j+1:]); pega(fr,FO[n],540+(1-e)*(-160 if r<0 else 160)-o*1250,860+(1-e)*1250-enc*42,(1-.07*enc)*.94,1,r+enc*2.4)
def textos(fr,v):
    titular(fr,v,T,0,T(4)-.2,[("¿Qué sostiene",0),("este edificio?",2)],258,160,(3,)); titular(fr,v,T,T(4),T(6)-.22,[("¡Tornillos",4),("estructurales!",5)],250,170,(5,))
    titular(fr,v,T,T(23),T(27)-.18,[("¿Necesita una",23),("pieza especial?",25)],262,140,(25,26)); titular(fr,v,T,T(27),T(33)-.2,[("¡Se la fabricamos",27),("según su plano!",30)],262,140,(29,))
    titular(fr,v,T,T(33),T(38)-.25,[("Mándenos su lista",33),("por WhatsApp",36)],380,140,(35,)); titular(fr,v,T,T(48),T(56)-.25,[("Se lo enviamos",49),("a todo Costa Rica",52)],380,140,(54,55))
    titular(fr,v,T,T(58),VEND,[("Donde no falta",58),("ni un tornillo",61)],272,165,(63,))
    a,b=T(56)-.12,T(58)-.32
    if a<=v<b+.25: pon_logo(fr,285-ease((v-b)/.25)*40,ease((v-a)/.7),suave((v-T(57)+.1)/.6),1-ease((v-b)/.25))
SEG=[(0,"senala"),(T(4)-.05,"celebra"),(T(6)-.05,"senala"),(T(13)-.05,"explica"),(T(17)-.05,"pulgar"),(T(23)-.05,"piensa"),(T(27)-.05,"principal"),(T(32)-.05,"pulgar"),(T(33)-.05,"celular"),(T(38)-.05,"senala"),(T(48)-.05,"pulgar"),(T(56)-.05,"saludo"),(VEND+.12,"pulgar")]
PAR=[T(3)+.5,T(8),T(15),T(26),T(35),T(41),T(46),T(59)]
def persona(fr,t,v):
    i=max(j for j,(a,_) in enumerate(SEG) if v>=a or j==0); t0,pose=SEG[i]; m=boca(CH,v) if 0<=v<VEND else "cerrada"; q=ease((v-T(6)+.12)/.4); e=back((t-.12)/.42)
    z=ease((v-T(56)+.05)/.25)*(1-ease((v-VEND-.1)/.25)); sc=.55+.03*q+.30*z; ax=215+325*q+15*z; ay=(2130+(1-e)*700)*(1-q)+1650*q+250*z
    return mascota(fr,t,pose,m,pose!="pulgar" and any(0<=v-b<.125 for b in PAR),sc,ax,ay,v-t0 if i else 9,0,BEAT)
def frame(t):
    v=t-OFF; k=ease((v-T(6)+.12)/.3); fr=(BGO if k==0 else BG if k==1 else Image.blend(BGO,BG,k)).copy(); edificio(fr,v); especial(fr,v); juego_f=v<T(23)+.3
    if juego_f: cabezas_(fr,v); juego(fr,v)
    fr=persona(fr,t,v); fiesta(fr,v); textos(fr,v); numero(fr,v,(T(38),T(41),T(42),T(45)),T(48)-.55); cierre_tel(fr,v,VEND); return fr
s=lambda n,i,d=0:(n,OFF+T(i)+d)
EV=[("whoosh",.02),*[("clink",.35+.22*i) for i in range(8)],s("logo",4,-.05),s("lluvia",4,.15),s("golpe",6,.1),s("golpe",10,.1),s("whoosh",13,-.15),s("clink",15,.2),s("golpe",16,.05),s("recibe",19),s("recibe",22),s("whoosh",23,-.12),s("recibe",25),s("recibe",29),s("recibe",32),s("whoosh",33,-.15),s("whoosh",38,-.2),s("clink",38,.35),s("clink",41,.35),s("clink",42,.35),s("clink",45,.35),s("whoosh",48,-.2),s("whoosh",56,-.2),("logo",OFF+VEND+.12)]
if __name__=="__main__": exporta(frame,sys.argv[1],DUR,N/"voz.wav",OFF,HERE/"piezas-pernos/mus.wav",MUS,EV,dict(recibe=.38,golpe=.6,lluvia=.5,whoosh=.35,clink=.18,logo=.7),sys.argv[2] if len(sys.argv)>2 else None)
