"""Cabezas marcadas y tomas estructurales, compartidas por las trivias A325 y A490 y el anuncio."""
from trivia import *
EST=HERE/"piezas-estructural"
def _luz(im):
    a=np.array(im).astype(float)
    if (a[:,-1,3]>20).any(): g=np.clip((im.width-1-np.arange(im.width))/170,0,1); a[...,3]*=(g*g*(3-2*g))[None,:]   # el vástago sale del cuadro: se desvanece
    a[...,:3]=np.clip((a[...,:3]/255)**1.12*1.55,0,1)*255; return neutro(Image.fromarray(a.astype("uint8"),"RGBA"))
CAB={m:[_luz(rgba(p)).resize((860,860),Image.LANCZOS) for p in sorted((EST/m).glob("c*.png"))] for m in("A325","A490")}
# los tornillos que caen en la celebración también van en negro
import trivia as _t
def _negro(im): a=np.array(im).astype(float); a[...,:3]=np.clip((a[...,:3].mean(-1,keepdims=True)/255)**1.7*105,0,255); return Image.fromarray(a.astype('uint8'),'RGBA')
_ND={id(b):_negro(b) for b in _t.BO}; _t.LL[:]=[(_ND[id(b)],*r) for b,*r in _t.LL]
def cabeza(fr,m,u,x,y,s,a=1,desde=0): L=CAB[m]; pega(fr,L[min(len(L)-1,desde+int(max(0,u)*FPS*.9))],x,y,s*(1+.015*math.sin(u*2.2)),a)
def pre(p): a=neutro(np.array(rgba(p)).astype("float32")); a[...,:3]*=a[...,3:]/255; return a   # el acero, en gris
TOMA={k:[pre(p) for p in sorted((EST/"tomas").glob(k+"*.png"))] for k in "UZE"}
def _bordes(m,ar,ab,de):   # la columna y la viga se desvanecen en los bordes del cuadro
    h,w=m.shape[:2]; y,x=np.arange(h),np.arange(w); g=np.minimum(1,np.minimum(y/ar,(h-1-y)/ab))[:,None]*np.minimum(1,(w-1-x)/de)[None,:]; m*=(g*g*(3-2*g))[...,None]
for m in TOMA["U"]: _bordes(m,90,90,120)
for m in TOMA["E"]: _bordes(m,110,1e-6,1e-6)
for m in TOMA["Z"]: _bordes(m,80,1e-6,1e-6)
def toma(fr,k,x,y=415,dx=0,s=972):
    L=TOMA[k]; pon_pre(fr,L[int(min(max(0,x),len(L)-1)+.5)],s,(W-s)/2+dx,y)
