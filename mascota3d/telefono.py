"""Número de WhatsApp que rueda suave y cierre con logo y teléfono, para los anuncios."""
from animador import *
NUM="8370-4751"
def numero(fr,v,hs,fin):
    """hs: segundos de ochenta, setenta, cuarenta y cincuenta; fin: cuándo se va"""
    TN=[hs[0],hs[0]+.32,hs[1],hs[1]+.2,None,hs[2],hs[2]+.3,hs[3]-.45,hs[3]-.2]; a,b=hs[0]-.06,fin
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
            e=suave((v-hs[2]+.2)/.7)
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
    e=ease((v-hs[0]+.1)/(TN[8]-hs[0]+.9)); d=ImageDraw.Draw(fr); 
    if o<.05 and e>.02: d.rounded_rectangle((X0,712,X0+ANCHO*e,722),5,fill=ACC)
def cierre_tel(fr,v,vend):
    u=v-vend-.12
    if u<0: return
    q=lambda a,d=1.0:suave((u-a)/d); pon_logo(fr,272,ease(u/.7),q(.25,.7)); d=ImageDraw.Draw(fr); e=ease((u-.5)/.9)
    if e>.01: d.rounded_rectangle((X0,546,X0+ANCHO*e,552),3,fill=ACC)
    f=ar(tam(["8370-4751"],400,62,900),62,900); sube(fr,"8370-4751",X0-4,552,f,WHITE,q(.75,1.2)); yy=552+f.size
    sube(fr,"WhatsApp",X0,yy+22,ar(54,88,800),(60,222,120),q(1.2,1.1)); g=ar(46,88,600); sube(fr,"tornillos-ferreteros.com",X0+ANCHO-g.getlength("tornillos-ferreteros.com"),yy+30,g,MUTE,q(1.55,1.1))
