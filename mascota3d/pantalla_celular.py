"""Pone en el celular de la mascota una pantalla de mensajes con los colores oficiales. Uso: python3 pantalla_celular.py ENTRADA.png SALIDA.png"""
import sys
import numpy as np
from PIL import Image,ImageDraw
from paleta import ROJO,GRIS,CLARO,ACERO
K=4; UW,UH=107*K,232*K; Q=((878.6,502),(989.6,514.2),(981.8,748.8),(870.2,739.8))   # esquinas de la pantalla en la pose "celular", con un pelo de margen
def interfaz():
    im=Image.new("RGB",(UW,UH),CLARO); d=ImageDraw.Draw(im); d.rectangle((0,0,UW,34*K),fill=ROJO); m=Image.open("logo-nuevo/logo-blanco.png").convert("RGBA"); a=np.asarray(m)[...,3]; w=m.width; mg=m.crop((int(w*.776),0,w,m.height)); mg=mg.crop(mg.getchannel("A").getbbox()); mg.thumbnail((40*K,24*K)); im.paste(mg,((UW-mg.width)//2,(34*K-mg.height)//2),mg)
    def globo(x,y,an,al,c,l,ren):
        d.rounded_rectangle((x*K,y*K,(x+an)*K,(y+al)*K),7*K,fill=c)
        for i,q in enumerate(ren): d.rounded_rectangle(((x+8)*K,(y+8+i*11)*K,(x+8+q)*K,(y+8+i*11+5)*K),2*K,fill=l)
    globo(7,44,70,32,"#ffffff",GRIS,(52,34)); globo(33,84,67,21,ROJO,"#ffffff",(49,)); globo(7,113,58,21,"#ffffff",GRIS,(40,)); globo(24,142,76,32,ROJO,"#ffffff",(58,37)); d.rounded_rectangle((7*K,206*K,(107-7)*K,222*K),8*K,fill="#ffffff"); d.ellipse((85*K,208*K,97*K,220*K),fill=ACERO); return im
def coef(des,ori):   # proyectiva: de la imagen final a la interfaz
    A=[]; [A.extend(([x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y])) for (x,y),(u,v) in zip(des,ori)]; return np.linalg.solve(np.array(A,float),np.array([c for p in ori for c in p],float))
def pon(im):
    a=np.array(im.convert("RGBA")).astype(float); H,W=a.shape[:2]; x0,y0,w,h=860,490,140,270; u=interfaz(); s=4
    q=u.transform((w*s,h*s),Image.PERSPECTIVE,coef([((x-x0)*s,(y-y0)*s) for x,y in Q],((0,0),(UW,0),(UW,UH),(0,UH))),Image.BICUBIC,fillcolor=CLARO).resize((w,h),Image.LANCZOS)
    z=a[y0:y0+h,x0:x0+w]; m=np.clip((z[...,2]-z[...,0]-12)/95,0,1)[...,None]; n=np.array(q).astype(float)*np.linspace(1,.94,h)[:,None,None]; z[...,:3]=z[...,:3]*(1-m)+n*m; g=z[...,:3].mean(-1,keepdims=True); f=np.clip((z[...,2:3]-z[...,0:1])/20,0,1)*(1-m); z[...,:3]=z[...,:3]*(1-f)+g*f; return Image.fromarray(np.clip(a,0,255).astype("uint8"),"RGBA")
if __name__=="__main__": pon(Image.open(sys.argv[1])).save(sys.argv[2])
