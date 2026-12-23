"""Perno de anclaje armado con las piezas de la foto real. Recto, en L o en J según el ángulo."""
import math,numpy as np
from PIL import Image,ImageFilter
D0,R0=147,147   # medidas nativas: diámetro y radio del doblez
class Perno:
    def __init__(s,carpeta,k):
        s.k=k; e=lambda n:Image.open(carpeta/f"{n}.webp").convert("RGBA")
        z=lambda im:im.resize((max(1,round(im.width*k)),max(1,round(im.height*k))),Image.LANCZOS)
        s.v=z(e("vast-g")); s.h=z(e("hilo-g")); s.s=z(e("sola-g")); s.a=z(e("anillo-g")); s.tip={g:z(e(f"tip{g}")) for g in(36,55,105)}
        s.D=s.v.height; s.R=R0*k; s.av=np.array(s.v).astype("f4")
    def dibuja(s,total,recto,phi=0,rosca=0,aro=1,punta=None):
        """total y recto en píxeles; devuelve (imagen, y del eje). El doblez sube."""
        k,D,R=s.k,s.D,s.R; nut=s.a.height//2+2; arr=int(max(nut,2*R+D/2+4,(total-recto)+D)) if phi>0 else nut; eje=arr; HH=arr+nut
        im=Image.new("RGBA",(int(max(total,recto+R+D))+8,HH)); y=eje-D//2
        largo=total if phi<=.001 else recto; x0=int(14*k) if rosca else 0; x=x0
        while x<largo:
            n=int(min(s.v.width,largo-x)); 
            if n<1: break
            im.paste(s.v.crop((0,0,n,D)),(x,y)); x+=n
        if phi>.001:
            Wd=im.width-int(recto); yy,xx=np.mgrid[0:HH,0:Wd].astype("f4"); xx+=.5; yy+=.5; cy=eje-R; dx,dy=xx,yy-cy
            rho=np.hypot(dx,dy); th=np.arctan2(dx,dy); th=np.where(th<-.01,th+2*np.pi,th); en=(th<=phi)&(th>=0)
            u1,v1=th*R,rho-(R-D/2)                       # arco
            c,n=math.cos(phi),math.sin(phi); px,py=n*R,c*R; rx,ry=dx-px,dy-py; l=max(0,total-recto-R*phi)
            u2=rx*c-ry*n; v2=rx*n+ry*c+D/2               # tramo final
            leg=(u2>=0)&(u2<=l+1); av=s.av; out=np.zeros((HH,Wd,4),"f4")
            for u,vv,m in((u1,v1,en),(u2+R*phi,v2,leg)):
                cov=np.clip(np.minimum(vv,D-vv)+.5,0,1)*m
                if m is leg: cov*=np.clip(l+.5-u2,0,1)
                a=np.clip(vv-.5,0,D-1.001); b=np.clip(u+30,0,av.shape[1]-2); i=a.astype(int); j=b.astype(int); f=(a-i)[...,None]; g=(b-j)[...,None]; i2=np.minimum(i+1,D-1)
                q=(av[i,j]*(1-g)+av[i,j+1]*g)*(1-f)+(av[i2,j]*(1-g)+av[i2,j+1]*g)*f; q[...,3]=255*cov
                out=np.where((cov>out[...,3]/255)[...,None],q,out)
            t=Image.fromarray(out.astype("uint8"),"RGBA"); im.alpha_composite(t,(int(recto),0))
        yt=eje-s.s.height//2
        if rosca:
            im.paste((0,0,0,0),(0,0,int(min(rosca,s.s.width)),HH)); im.alpha_composite(s.s.crop((0,0,int(min(rosca,s.s.width)),s.s.height)),(0,yt)); x=s.s.width-1
            while x<rosca:
                n=int(min(s.h.width,rosca-x)); 
                if n<1: break
                im.paste((0,0,0,0),(x,0,x+n,HH)); im.alpha_composite(s.h.crop((0,0,n,s.h.height)),(x,yt)); x+=n
        if punta: im.alpha_composite(s.tip[punta],(0,yt))
        if aro>0:
            q=s.a.copy(); q.putalpha(q.getchannel("A").point(lambda p:int(p*min(1,aro*3)))); xa=int(163*k-(1-aro)*0+(1-aro)*-90*k); im.alpha_composite(q,(max(0,xa),eje-s.a.height//2))
        return im,eje
def sombra(im,r=16,dy=18,al=.6):
    m=r*3; c=Image.new("RGBA",(im.width+2*m,im.height+2*m)); a=Image.new("L",c.size); a.paste(im.getchannel("A"),(m,m+dy)); a=a.filter(ImageFilter.GaussianBlur(r)).point(lambda p:int(p*al)); c.putalpha(a); c.alpha_composite(im,(m,m)); return c,m
