"""Piezas para animar: bocas, parpadeo, saludo y fondo 9:16. Uso: python piezas_video.py DIR grupo"""
import sys,copy,bpy
from personaje import *
D,g=sys.argv[1:3]; W,H=1080,1440
def shot(pose,out,box=None,sm=28):
    build(pose); scene(W,H,sm,True); r=bpy.context.scene.render
    if box:
        x0,y0,x1,y1=box; r.use_border=True; r.use_crop_to_border=True; r.border_min_x=x0/W; r.border_max_x=x1/W; r.border_min_y=1-y1/H; r.border_max_y=1-y0/H
    r.image_settings.color_mode="RGBA"; r.filepath=f"{D}/{out}.png"; bpy.ops.render.render(write_still=True)
F=(400,375,740,665)
if g=="bocas":
    for m in("cerrada","chica","media","abierta","o"): shot(dict(POSES["principal"],m=m),"m_"+m,F)
    shot(dict(POSES["principal"],m="cerrada",blink=True),"parpadeo",F)
if g=="mano":
    for i,q in enumerate((-1,-.5,.5,1)):
        p=copy.deepcopy(POSES["saludo"]); p["L"]["wr"]=(-1.72+.10*q,-.5,2.62-.02*abs(q)); p["L"]["dir"]=(-.2+.42*q,-.05,1); shot(p,f"mano_{i}",(0,400,400,860))
if g=="fondo":
    bpy.ops.wm.read_factory_settings(use_empty=True); scene(1080,1920,24,False); c=bpy.context.scene.camera.data; c.sensor_height=32*1920/1440; c.shift_y=120/1920
    bpy.context.scene.render.filepath=D+"/fondo.png"; bpy.ops.render.render(write_still=True)
