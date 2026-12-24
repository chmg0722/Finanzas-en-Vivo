"""Plantilla de los episodios de trivia. Cada episodio llama a carga(...) con su parte del medio y luego a produce(...)."""
from animador import *
import random
clip=lambda x:min(1,max(0,x))
OFF=.10; MUS=34.53
C={}   # datos del episodio
T=lambda i:C["W"][i][1]
def carga(N,num,titulo,corta,ops,ok,seg,medio,heroe,estira=None,parpadeos=(),sonidos=()):
    """titulo: ([(renglón, índice)], tamaño, resaltadas), corta: (pregunta en una línea, resaltadas), ops: 3 textos, ok: 0-2, seg: poses del medio, medio/heroe: funciones (fr,v)"""
    W=json.load(open(N/"words.json")); CH=json.load(open(N/"chars.json")); f=lambda p,d=0:next(i for i in range(d,len(W)) if W[i][0].startswith(p))
    m=dict(A=f("¿A,"),B=f("¿B,"),C=f("¿O"),tres=f("Tres"),dos=f("dos"),uno=f("uno"),es=f("¡Es")); m["ex"]=m["es"]+3; m["at"]=f("¿Le"); m["sig"]=f("sígame")-1; C.update(m,W=W,CH=CH,N=N,num=num,titulo=titulo,corta=corta,ops=ops,ok=ok,medio=medio,heroe=heroe,estira=estira,blink=parpadeos,sonidos=sonidos)
    C["VEND"]=CH[-1][2]+.1; C["DUR"]=round(C["VEND"]+3.06,2); C["BEAT"]=.4225*.9425*C["DUR"]/MUS
    C["SEG"]=[(0,"piensa"),(T(m["es"])-.06,"celebra")]+[(T(i)-.05,p) for i,p in seg]+[(T(m["at"])-.05,"celular"),(T(m["sig"])-.05,"lentes")]
    o=[x for x in "ABC" if x!="ABC"[ok]]; BU[:]=[burbuja("ABC"[ok],VERDE),burbuja(o[0],ACERO),burbuja(o[1],WHITE,TINTA),corazon()]   # la correcta sale más
    C["OPS"]={(i,e):opcion("ABC"[i],t,e,1) for i,t in enumerate(ops) for e in(0,1,2)}
LEN=rgba(HERE/"piezas-trivia/lentes_solos.png")
def lentes(v):
    e=min(1,max(0,(v-T(C["sig"]+4)+.1)/.42)); y=-560*(1-e*e) if e<1 else -10*abs(math.sin((v-T(C["sig"]+4)-.32)*14))*math.exp(-(v-T(C["sig"]+4)-.32)*7)
    def f(s):
        if v<T(C["sig"]+4)-.1: return
        q=Image.new("RGBA",s.size); q.paste(LEN,(0,int(y))); s.alpha_composite(q)
    return f
def personaje(fr,t,v):
    i=max(j for j,(a,_) in enumerate(C["SEG"]) if v>=a or j==0); t0,pose=C["SEG"][i]; m=boca(C["CH"],v) if 0<=v<C["VEND"] else "cerrada"
    q=ease((v-T(C["A"])+.15)/.4); c=ease((v-T(C["tres"])+.2)/.4)*(1-ease((v-T(C["es"])+.1)/.3)); e=back((t-.05)/.42)
    sc=.62-.04*q; ax=235+305*q-150*c; ay=(2160+(1-e)*700)*(1-q)+1650*q
    z=ease((v-T(C["sig"])+.05)/.25)*(1-ease((v-C["VEND"]-.05)/.3)); sc+=.30*z; ay+=250*z; ax+=15*z
    u=v-T(C["estira"])+.05 if C["estira"] else 9; est=(ease(u/.35) if u<.45 else math.exp(-(u-.45)*6)*math.cos((u-.45)*20)) if 0<u<1.2 else 0
    bl=pose not in("lentes",) and any(0<=v-b<.125 for b in[T(C["A"])-.5,T(C["tres"])-.5,T(C["at"]+4)]+[T(i) for i in C["blink"]])
    return mascota(fr,t,pose,m,bl,sc,ax,ay,v-t0 if i else 9,est,C["BEAT"],lentes(v) if pose=="lentes" else None)
# ---------- encabezado del programa
def encabezado(fr,v):
    e=suave((v+.05)/.6)*(1-inq((v-T(C["sig"])+.15)/.2))
    if e<=.01: return
    f=ar(44,92,800); a="¿Le falta un tornillo?"; w=int(f.getlength(a))+56; L=Image.new("RGBA",(W,80)); p=pastilla(w,72,ACC); L.paste(p,(X0,4),p); d=ImageDraw.Draw(L); d.text((X0+28,40),a,font=f,fill=WHITE,anchor="lm"); d.text((X0+w+24,40),C.get("etiqueta") or f"Trivia {C['num']}",font=ar(44,92,600),fill=MUTE,anchor="lm")
    L.putalpha(L.getchannel("A").point(lambda q:int(q*e))); fr.paste(L,(0,int(236-(1-e)*50)),L)
def opcion(l,tx,est,al):
    w,h=ANCHO,132; im=pastilla(w,h,{0:TINTA+(236,),1:VERDE+(255,),2:TINTA+(236,)}[est],30); d=ImageDraw.Draw(im); b=pastilla(96,96,(255,255,255,255) if est!=2 else ACERO+(255,),24); im.alpha_composite(b,(18,18)); d.text((66,68),l,font=ar(70,80,900),fill=VERDE if est==1 else TINTA,anchor="mm"); d.text((144,68),tx,font=ar(62,90,700),fill=WHITE if est!=2 else (150,151,153),anchor="lm")
    if est==1: d.line([(w-108,68),(w-84,92),(w-42,42)],fill=WHITE,width=13,joint="curve")
    return im
def opciones(fr,v):
    if not T(C["A"])-.2<=v<T(C["ex"])+.2: return
    o=inq((v-T(C["ex"])+.1)/.3); r=v>=T(C["es"]+1)
    for i in range(3):
        e=expo((v-T(C["ABC"[i]])+.08)/.5)
        if e<=0: continue
        est=0 if not r else 1 if i==C["ok"] else 2; p=1+(.06*math.exp(-(v-T(C["es"]+1))*7)*math.cos((v-T(C["es"]+1))*18) if r and i==C["ok"] else 0); pega(fr,C["OPS"][i,est],540+(1-e)*1000-o*1150,532+i*150,p)
def cuenta(fr,v):
    for n,i,b in((3,C["tres"],T(C["dos"])),(2,C["dos"],T(C["uno"])),(1,C["uno"],T(C["es"]))):
        if T(i)-.03<=v<b-.03:
            u=v-T(i)+.03; k=2; R=150; im=Image.new("RGBA",(R*2*k,R*2*k)); d=ImageDraw.Draw(im); d.ellipse((6,6,R*2*k-6,R*2*k-6),fill=ACC); d.arc((30,30,R*2*k-30,R*2*k-30),-90,-90+360*(1-u/(b-T(i))),fill=WHITE,width=20); im=im.resize((R*2,R*2),Image.LANCZOS); ImageDraw.Draw(im).text((R,R+4),str(n),font=ar(200,70,900),fill=WHITE,anchor="mm"); pega(fr,im,840,1210,.7+.3*back(u/.22))
random.seed(5); BO=[neutro(rgba(D/f"b{i}.png")) for i in range(6)]; LL=[(random.choice(BO),random.uniform(30,1050),random.uniform(.28,.7),random.uniform(0,.5),random.uniform(0,360),random.uniform(-300,300)) for _ in range(26)]
def fiesta(fr,v):
    for im,x,s,d,a,g in LL:
        u=v-T(C["es"])-d
        if not 0<u<1.5: continue
        y=-150+900*u+1300*u*u
        if y<2050: pega(fr,im,x,y,s,1,a+g*u)
def rotulo(fr,tx,x,y,f,col,e,an="ls",y0=None):
    """Texto blanco sobre un bloque de color (rojo: mal, verde: bien, acero: a medias). x: borde del texto según an (l, m o r)"""
    if e<=.01: return
    h=int(f.size*1.5); w=f.getlength(tx); x0=x if an[0]=="l" else x-w/2 if an[0]=="m" else x-w; L=Image.new("RGBA",(W,h)); b=f.size*1.06; bloque(L,x0,x0+w,b,f,tx,ease(e*1.25),col); d=ImageDraw.Draw(L); d.text((x0,b+(1-e)*f.size*.6),tx,font=f,fill=WHITE+(int(255*ease(e*1.3)),),anchor="ls")
    if e<.5: k=ease(e*2); L.putalpha(L.getchannel("A").point(lambda p:int(p*k)))   # sale desvaneciéndose, sin dejar una raya
    fr.paste(L,(0,int(y-f.size*.06)),L)
def txt(fr,s,x,y,f,col,e,anchor="ls"):
    if e<=.01: return
    h=int(f.size*1.35); L=Image.new("RGBA",(W,h)); ImageDraw.Draw(L).text((x,f.size+(1-e)*h),s,font=f,fill=col,anchor=anchor); fr.paste(L,(0,int(y)),L)
def burbuja(l,c,lt=WHITE):
    k=2; im=Image.new("RGBA",(300,240)); d=ImageDraw.Draw(im); d.rounded_rectangle((4,4,296,184),70,fill=c); d.polygon([(60,170),(130,170),(56,232)],fill=c); d.text((150,96),l,font=ar(130,85,900),fill=lt,anchor="mm"); return im.resize((150,120),Image.LANCZOS)
def corazon():
    im=Image.new("RGBA",(240,240)); d=ImageDraw.Draw(im); d.ellipse((20,30,130,140),fill=ACC); d.ellipse((110,30,220,140),fill=ACC); d.polygon([(28,110),(212,110),(120,220)],fill=ACC); return im.resize((96,96),Image.LANCZOS)
BU=[]
def comenta(fr,v):
    if not T(C["at"])<=v<T(C["sig"])+.3: return
    o=1-ease((v-T(C["sig"])+.1)/.3)
    for i in range(9):
        a=T(C["at"]+1)+.24*i; u=v-a
        if u<=0: continue
        k=(0,3,1,0,3,2,3,0,3)[i]; pega(fr,BU[k],(905,700,960,790,860,640,930,740,880)[i]+26*math.sin(i*2.1+u*2),1120-290*(1-math.exp(-u*1.3)),back(u/.3),max(0,min(1,(1.5-u)/.5))*o)
def equis(e):
    k=2; im=Image.new("RGBA",(320*k,320*k)); d=ImageDraw.Draw(im); g=30*k
    for co,gg in((WHITE,g+9*k*2),(ACC,g)):   # roja con filo blanco, para que se vea sobre cualquier fondo
        for (a,b,c,f),p in(((40,40,280,280),clip(e*2)),((280,40,40,280),clip(e*2-1))):
            if p>0: x1,y1=(a+(c-a)*p)*k,(b+(f-b)*p)*k; d.line((a*k,b*k,x1,y1),fill=co,width=gg); [d.ellipse((x-gg/2,y-gg/2,x+gg/2,y+gg/2),fill=co) for x,y in((a*k,b*k),(x1,y1))]
    return im.resize((320,320),Image.LANCZOS)
def cierre(fr,v):
    u=v-C["VEND"]-.08
    if u<0: return
    q=lambda a,d=1.0:suave((u-a)/d); pon_logo(fr,272,ease(u/.6),q(.2,.6)); d=ImageDraw.Draw(fr); e=ease((u-.35)/.7)
    if e>.01: d.rounded_rectangle((X0,546,X0+ANCHO*e,552),3,fill=ACC)
    fin=C.get("fin","Síganos para la próxima trivia"); txt(fr,fin,X0,580,ar(tam([fin],90,88,800),88,800),WHITE,q(.5,.9)); txt(fr,"WhatsApp 8370-4751",X0,704,ar(46,88,800),WHITE,q(.8,.9)); txt(fr,"tornillos-ferreteros.com",X0+ANCHO,712,ar(38,88,600),MUTE,q(1.0,.9),"rs")
def frame(t):
    v=t-OFF; fr=BG.copy(); k=C; q=ease((v-T(k["A"])+.2)/.35)
    if q<1: k["heroe"](fr,v,q)
    comenta(fr,v); fr=personaje(fr,t,v); fiesta(fr,v); encabezado(fr,v); opciones(fr,v); cuenta(fr,v)
    if T(k["ex"])-.1<=v<T(k["at"])+.1: k["medio"](fr,v)
    tl=k["titulo"]; hot=tl[2]
    if v<T(k["A"])-.05: titular(fr,v,T,0,T(k["A"])-.3,tl[0],325,tl[1],hot)
    elif v<T(k["ex"]): c=k["corta"]; titular(fr,v,lambda i:T(k["A"])-.1,T(k["A"])-.1,T(k["ex"])-.25,[(c[0],0)],325,120,c[1])
    a,s=k["at"],k["sig"]
    titular(fr,v,T,T(a),T(s)-.2,[("¿Le atinó?",a),("Cuénteme en los",a+2),("comentarios",a+5)],325,130,(a+5,))
    titular(fr,v,T,T(s),T(s+2)-.12,[("¡Y sígame!",s)],272,190,(s+1,)); titular(fr,v,T,T(s+2),k["VEND"],[("Aquí no falta",s+3),("ni un tornillo",s+6)],272,165,(s+8,))
    cierre(fr,v); return fr
def produce(out,prueba=None):
    k=C; s=lambda n,i,d=0:(n,OFF+T(i)+d); a=k["at"]
    ev=[("whoosh",.02),*[s("recibe",k[x]) for x in "ABC"],*[s("clink",k[x]) for x in("tres","dos","uno")],s("logo",k["es"]+1,-.05),s("lluvia",k["es"],.15),s("whoosh",k["ex"],-.15),*[s(*x) for x in k["sonidos"]],s("whoosh",a,-.15),*[s("recibe",a+1,.48*i) for i in range(4)],s("golpe",k["sig"]+4,.32),("logo",OFF+k["VEND"]+.08)]
    exporta(frame,out,k["DUR"],k["N"]/"voz.wav",OFF,k["N"]/"mus.wav",MUS,ev,dict(recibe=.38,golpe=.7,lluvia=.5,whoosh=.35,clink=.45,logo=.6),prueba)
