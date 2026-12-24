"""Trivia 3: el tornillo A325. Uso: python3 trivia_a325.py salida.mp4 | salida.png t1,t2,..."""
from cabezas import *
def heroe(fr,v,q): cabeza(fr,"A325",v+OFF,700+q*900,1000,.98)
def medio(fr,v):
    a,b=T(30),T(40)-.05   # la viga se une a la columna
    if a-.1<=v<b+.05:
        e=expo((v-a+.1)/.55); o=inq((v-b+.25)/.25); x=13*clip((v-a-.05)/.75)+14*clip((v-T(33))/1.05)+9*clip((v-T(36))/.7); toma(fr,"U",x,445,(1-e)*1100-o*1100)
        for i,j,tx,h in((30,35,"Une vigas y columnas",()),(35,36,"Edificios",(35,)),(36,38,"Puentes",(36,)),(38,40,"Naves industriales",(38,39))): titular(fr,v,T,T(i),(T(j) if j<40 else b)-.2,[(tx,i)],325,118,h)
    a,b=T(40),T(58)-.05
    if a-.1<=v<b+.05:
        e=expo((v-a+.1)/.55); o=inq((v-b+.25)/.25); z=ease((v-T(52))/.6); cabeza(fr,"A325",v-a+.1,540+(1-e)*1000-o*1100,770-10*z,.62+.13*z,desde=8)
        if v<T(49): p=1-inq((v-T(49)+.25)/.2); n=int(round(8000*ease((v-T(43))/1.0),-2)); txt(fr,f"+{n} kg",X0,315,ar(170,66,900),WHITE,expo((v-T(43)+.1)/.5)*p); txt(fr,"por cm²",X0+ANCHO,385,ar(76,88,700),MUTE,expo((v-T(41)+.1)/.5)*p,"rs")
        else: titular(fr,v,T,T(49),b-.2,[("¿Cómo se reconoce?",49)],325,118,(51,))
        u=v-T(54)
        if 0<u and v<b-.2: d=ImageDraw.Draw(fr); g=360*expo(u/.7); cx,cy=489,716; d.arc((cx-215,cy-95,cx+215,cy+95),-100,-100+g,fill=ACC,width=11)
clip=lambda x:min(1,max(0,x))
carga(HERE/"piezas-a325",3,([("¿Para qué sirve",0),("un tornillo A325?",3)],150,(5,)),("¿Para qué sirve el A325?",(4,)),["Estructuras de acero","Armar una silla","Colgar un cuadro"],0,[(30,"explica"),(40,"senala"),(49,"piensa"),(52,"pulgar")],medio,heroe,None,(33,38,44),[("golpe",31,.35),("clink",33,.2),("clink",34,.1),("clink",35,.1),("recibe",40),("recibe",49),("logo",54)])
if __name__=="__main__": produce(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None)
