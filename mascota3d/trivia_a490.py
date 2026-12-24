"""Trivia 4: el tornillo A490. Uso: python3 trivia_a490.py salida.mp4 | salida.png t1,t2,..."""
from cabezas import *
clip=lambda x:min(1,max(0,x)); ROJO=(255,72,64); AMAR=(255,190,60)
def heroe(fr,v,q): cabeza(fr,"A325",v+OFF-1.9,290+q*900,1010,.60*expo((v-T(7))/.5)+.001); cabeza(fr,"A490",v+OFF,(700 if v<T(7)-.1 else 700+70*ease((v-T(7)+.1)/.4))+q*900,1030,.80)
def barra(fr,m,kg,mx,y,i,j,col,o):
    e=expo((v_-T(i)+.1)/.55)*(1-o)
    if e<=.01: return
    g=ease((v_-T(j)+.05)/.95)*(1-o); cabeza(fr,m,v_-T(i)+.1,X0+92-(1-e)*400,y+100,.34,1,8); txt(fr,m,X0+210,y-10,ar(76,88,800),WHITE,e); n=int(round(kg*g,-2)); txt(fr,f"{n:,}".replace(",","\u2009")+" kg",X0+ANCHO,y-22,ar(104,70,900),col,e,"rs"); d=ImageDraw.Draw(fr); w=ANCHO-210; d.rounded_rectangle((X0+210,y+118,X0+210+w*e,y+172),27,fill=(48,52,57)); 
    if g*kg/mx*w>54: d.rounded_rectangle((X0+210,y+118,X0+210+w*g*kg/mx,y+172),27,fill=col)
def _mas():
    f=ar(84,88,900); w=int(f.getlength("+25 %"))+70; im=pastilla(w,124,VERDE+(255,)); ImageDraw.Draw(im).text((w/2,64),"+25 %",font=f,fill=WHITE,anchor="mm"); return im
MAS=_mas()
def medio(fr,v):
    global v_; v_=v; a,b=T(31),T(50)-.05
    if a-.1<=v<b+.05:
        o=inq((v-b+.25)/.25); barra(fr,"A325",8400,10500,365,33,35,(150,196,235),o); barra(fr,"A490",10500,10500,605,44,46,ACC,o); txt(fr,"por cm²",X0+210,800,ar(58,88,600),MUTE,expo((v-T(40)+.1)/.5)*(1-o)); u=v-T(49)-.25
        if u>0: pega(fr,MAS,868,868,back(u/.3),1-o)
    a,b=T(50),T(62)-.05
    if a-.1<=v<b+.05:
        e=expo((v-T(52)+.1)/.55); o=inq((v-b+.25)/.25); 
        if e>0: toma(fr,"Z",15*clip((v-T(52)-.1)/1.25),535,(1-e)*1100-o*1100,740)
        titular(fr,v,T,T(50),T(52)-.18,[("Pero ¡ojo!",50)],400,200,(51,)); titular(fr,v,T,T(52),T(57)-.18,[("No se galvaniza",52),("en caliente",55)],310,118,(52,55,56)); titular(fr,v,T,T(57),b-.2,[("Se puede volver",58),("quebradizo",61)],310,118,(61,))
        if v>T(56): pega(fr,equis(clip((v-T(56))/.32)),540-o*1100,745,.72,1)
carga(HERE/"piezas-a490",4,([("¿Cuánto más",0),("aguanta un A490",2),("que un A325?",7)],128,(4,)),("¿Cuánto más aguanta el A490?",(4,)),["Lo mismo","Un 25 % más","El doble"],1,[(31,"explica"),(43,"senala"),(50,"triste"),(57,"susto")],medio,heroe,None,(33,41,47,54),[("recibe",32),("recibe",44),("logo",49,.2),("golpe",50,.1),("whoosh",52,-.1),("golpe",56,.1)])
if __name__=="__main__": produce(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None)
