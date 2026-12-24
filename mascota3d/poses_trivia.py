"""Poses de influencer y accesorios. Uso: python poses_trivia.py POSE salida.png ancho muestras [boca|parpadeo: solo ese recorte de la cara]"""
import sys,copy
from personaje import *
import personaje as pj
X=dict(
 piensa=dict(face="feliz",look=(-.13,.15),brows=(-.03,.08),m="cerrada",L=HIP(-1),R=dict(el=(1.62,-.55,2.05),wr=(1.18,-1.25,2.50),dir=(-.35,-.05,.95),palm=(-.6,.7,0),h="senala")),
 celebra=dict(face="hablando",look=(0,.03),brows=(.07,.07),L=dict(el=(-1.45,-.2,2.45),wr=(-1.72,-.5,2.95),dir=(-.25,-.05,1),h="abierta"),R=dict(el=(1.45,-.2,2.45),wr=(1.72,-.5,2.95),dir=(.25,-.05,1),h="abierta")),
 explica=dict(face="feliz",look=(.10,.04),brows=(.03,.03),L=HIP(-1),R=dict(el=(1.42,-.3,2.1),wr=(1.78,-.75,2.45),dir=(.55,-.25,.8),palm=(-.2,-.9,.3),h="abierta")),
 celular=dict(face="feliz",look=(.16,-.05),brows=(.02,.02),L=HIP(-1),R=dict(el=(1.42,-.3,2.02),wr=(1.62,-.85,2.38),dir=(0,-.12,1),palm=(-.1,-1,0),h="puno")),
 triste=dict(face="feliz",triste=True,m="cerrada",look=(-.02,-.13),brows=(-.01,-.01),tilt=.11,L=dict(el=(-1.22,.02,2.12),wr=(-1.30,-.22,1.62),dir=(-.05,-.1,-1),palm=(.6,-.6,0),h="abierta"),R=dict(el=(1.22,.02,2.12),wr=(1.30,-.22,1.62),dir=(.05,-.1,-1),palm=(-.6,-.6,0),h="abierta")),
 susto=dict(face="feliz",triste=True,m="o",look=(0,.02),brows=(.10,.10),tilt=.07,L=dict(el=(-1.62,-.35,2.20),wr=(-1.50,-1.05,2.66),dir=(.10,-.05,1),palm=(1,.2,0),h="abierta"),R=dict(el=(1.62,-.35,2.20),wr=(1.50,-1.05,2.66),dir=(-.10,-.05,1),palm=(-1,.2,0),h="abierta")),
 lentes=dict(face="feliz",look=(0,0),brows=(.10,.10),L=HIP(-1),R=copy.deepcopy(POSES["pulgar"]["R"])))
def celular():
    neg=mat("cel","#141518",.25,.3); pan=mat("pantalla","#2a6df0",.2); e=pan.node_tree.nodes["Principled BSDF"].inputs; e["Emission Color"].default_value=srgb("#3d86ff"); e["Emission Strength"].default_value=.9
    old=set(bpy.data.objects); box((0,0,0),(.62,.07,1.16),neg,.06); box((0,-.04,0),(.55,.012,1.06),pan,.02); group(old,(1.60,-1.24,3.12),(math.radians(-8),math.radians(6),math.radians(14)))
def lentes():
    neg=mat("lente","#08090b",.08,.0,.6); old=set(bpy.data.objects); y=YF-.20
    for sx in(-1,1):
        pts=[(-.35,.28),(.37,.28),(.37,-.06),(.25,-.31),(-.20,-.33),(-.34,-.12)]; pts=[(p*sx,q) for p,q in pts]; pts=pts if sx>0 else pts[::-1]
        V=[(.40*sx+p,y+d,3.50+q) for d in(-.035,.035) for p,q in pts]; n=len(pts); me=mesh(V,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[((i+1)%n,i,i+n,(i+1)%n+n) for i in range(n)]); o=add(me,neg,"lente",False); b=o.modifiers.new("b","BEVEL"); b.width=.03; b.segments=4
        tube([(.74*sx,y,3.70),(.94*sx,y+.10,3.70),(1.05*sx,y+.45,3.67)],.03,neg)
    tube([(-.12,y-.01,3.68),(0,y-.03,3.71),(.12,y-.01,3.68)],.034,neg); group(old,(0,0,.42),(0,0,0),.95)
if __name__=="__main__":
    n,out,w,sm=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); rec=sys.argv[5] if len(sys.argv)>5 else ""
    if rec: X[n].update({"blink":True} if rec=="parpadeo" else {"m":rec})
    solo=n=="solo_lentes"; build(X["lentes" if solo else n])
    if solo:
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        lentes()
    if n=="celular": celular()
    scene(w,int(w*4/3),sm,True); r=bpy.context.scene.render
    if solo:
        for o in list(bpy.data.objects):
            if o.is_shadow_catcher: bpy.data.objects.remove(o)
    if rec: k=w/1080; H_=int(w*4/3); r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x=400*k/w,740*k/w; r.border_min_y,r.border_max_y=1-666*k/H_,1-375*k/H_
    r.filepath=out; r.image_settings.color_mode="RGBA"; bpy.ops.render.render(write_still=True)
