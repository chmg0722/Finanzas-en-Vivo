"""Trivia 2: para qué sirve la arandela. Uso: python3 trivia_arandela.py salida.mp4 | salida.png t1,t2,..."""
from trivia import *
N=HERE/"piezas-arandela"; ROJO=(255,72,64); VERDET=(60,222,120)
def pre(p):
    a=np.array(rgba(p)).astype("float32"); a[...,:3]*=a[...,3:]/255; return a
GI=[rgba(p) for p in sorted((N/"gira").glob("G*.png"))]; CO=[pre(p) for p in sorted((N/"compara").glob("C*.png"))]
def heroe(fr,v,q):
    u=max(0,v+OFF); i=min(len(GI)-1,int(u*FPS)); s=.80*(.9+.1*suave(u/.7))*(1+.015*math.sin(v*2.2)); pega(fr,GI[i],690+q*1000,965+8*math.sin(v*2.6),s)
def letrero(fr,tx,cx,col,e):   # rótulo centrado de cada lado
    if e<=.01: return
    f=ar(62,88,800); h=int(f.size*1.35); L=Image.new("RGBA",(W,h)); ImageDraw.Draw(L).text((cx,f.size+(1-e)*h),tx,font=f,fill=col,anchor="ms"); fr.paste(L,(0,345),L)
def pieza(fr,m,s,dx,y):   # m: imagen premultiplicada
    im=Image.fromarray(np.clip(m,0,255).astype("uint8"),"RGBA"); im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    L=Image.new("RGBA",(W,H)); L.paste(im,(int(540-im.width/2+dx),y)); r,gg,bb,al=L.split(); fr.paste(ImageChops.add(Image.composite(Image.new("RGB",(W,H)),fr,al),Image.merge("RGB",(r,gg,bb))))
def compara(fr,v):
    a,b=T(26),T(46)
    if not a-.1<=v<b+.1: return
    e=expo((v-a+.1)/.55); o=inq((v-b+.2)/.25); x=11*min(1,max(0,(v-a)/.55))+29*ease((v-T(32))/1.75) if v<T(39)+1 else 40
    x=min(x,len(CO)-1.001); i=int(x); z=x-i; m=CO[i]*(1-z)+CO[i+1]*z
    c=ease((v-T(40)+.12)/.35); lz=1-.62*c; ld=.38+.62*c; g=np.arange(m.shape[1]); k=np.clip((g-(m.shape[1]/2-60))/120,0,1); m=m.copy(); m[...,:3]*=(lz*(1-k)+ld*k)[None,:,None]
    pieza(fr,m,.90,(1-e)*1100-o*1100,415)
    letrero(fr,"Sin arandela",306,ROJO if c<.5 else (150,154,159),expo((v-a+.08)/.45)*(1-o)); letrero(fr,"Con arandela",774,VERDET,expo((v-T(40)+.08)/.45)*(1-o))
# ---------- en la playa: tacón y chancleta (toma P: 0-8 cae el tacón, 9-22 se hunde, 23-31 cae la chancleta)
PL=[pre(p) for p in sorted((N/"playa").glob("P*.png"))]
for m in PL: m[:70]*=np.linspace(0,1,70)[:,None,None]   # entran sin corte arriba
def playa(fr,v):
    a,b=T(46),T(59)
    if not a-.05<=v<b+.1: return
    e=expo((v-a+.02)/.55); o=inq((v-b+.25)/.25); r=lambda p,q:min(1,max(0,(v-p)/q)); x=8*r(T(52)-.30,.33)+14*ease(r(T(54)-.05,.62))+9*r(T(56)-.12,.38); x=min(x,len(PL)-1.001); i=int(x); z=x-i; m=PL[i]*(1-z)+PL[i+1]*z
    pieza(fr,m,.90,(1-e)*1100-o*1100,430); letrero(fr,"Se hunde",306,ROJO,expo((v-T(54)+.08)/.45)*(1-o)); letrero(fr,"¡No se hunde!",774,VERDET,expo((v-T(57)-.22)/.45)*(1-o))
def medio(fr,v): compara(fr,v); playa(fr,v)
carga(N,2,([("¿Para qué sirve",0),("la arandela?",3)],150,(4,)),("¿Para qué sirve la arandela?",(4,)),["De adorno","Para que siempre sobre una","Para repartir la fuerza"],2,[(26,"explica"),(40,"pulgar"),(46,"explica"),(56,"celebra")],medio,heroe,None,(29,43,50),[("clink",26,.45),("golpe",37,.1),("recibe",40),("whoosh",46,-.1),("golpe",54,.05),("recibe",56,.1)])
if __name__=="__main__": produce(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None)
