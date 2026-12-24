"""Cabeza de tornillo girando. Uso: python cabeza3d.py CARPETA inicio fin paso ancho muestras [marca, por defecto 8.8] [negro]
Con "negro" sale en acabado negro y sin las letras MG (tornillos de norma que se venden, no se fabrican)."""
import sys,pathlib
from personaje import *
O,a,b,p,w,sm=sys.argv[1],*map(int,sys.argv[2:7]); H=pathlib.Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
m=mat("acero","#77787b",.44,.40); texture(m,(30,30,30),.10,(.24,.42)); NE=len(sys.argv)>8
if NE: m=mat("negro","#3a3d41",.42,.25); texture(m,(30,30,30),.08,(.34,.50))
hi=mat("marca","#ffffff",.4,.0)
C=1.5; W=C*math.cos(math.pi/6); hexa=[(C*math.cos(math.pi/3*i+math.pi/6),C*math.sin(math.pi/3*i+math.pi/6)) for i in range(6)]
prism(hexa,0,.95,m,.10,8); lathe([(0,.95),(1.24,.95),(1.20,1.0),(0,1.0)],m); lathe([(1.30,-.07),(1.30,.0),(.7,.0)],m); lathe([(.74,-.9),(.74,0)],m); thread(.74,-4.6,-.9,m,.25,.11)
F=bpy.data.fonts.load(str(H/"fuentes/Archivo.ttf")); M=bpy.data.fonts.load(str(H/"fuentes/Montserrat-SemiBold.ttf"))
def txt(t,s,y,f):
    c=bpy.data.curves.new("t","FONT"); c.body=t; c.font=f; c.size=s; c.align_x="CENTER"; c.align_y="CENTER"; c.extrude=.09; c.bevel_depth=.016; c.bevel_resolution=3; c.offset=.006; c.materials.append(hi); o=bpy.data.objects.new("t",c); bpy.context.collection.objects.link(o); o.location=(0,y,1.03)
MA=sys.argv[7] if len(sys.argv)>7 else "8.8"; txt(MA,1.18 if len(MA)<4 else .80,0 if NE else -.16,M)
if not NE:   # el MG del logo oficial, en relieve
    k=.56/1051; c=bpy.data.curves.new("mg","CURVE"); c.dimensions="2D"; c.fill_mode="BOTH"; c.extrude=.09; c.bevel_depth=.012; c.bevel_resolution=3; q=c.splines.new("POLY"); q.points.add(len(MG_)-1); q.use_cyclic_u=True
    for i,(x,y) in enumerate(MG_): q.points[i].co=((x-605)*k,(542-y)*k,0,1)
    c.materials.append(hi); o=bpy.data.objects.new("mg",c); bpy.context.collection.objects.link(o); o.location=(0,.66,1.03)
g=bpy.data.objects.new("g",None); bpy.context.collection.objects.link(g)
for o in list(bpy.data.objects):
    if o.parent is None and o is not g: o.parent=g
scene(w,w,sm,True); s=bpy.context.scene
for o in list(bpy.data.objects):
    if o.is_shadow_catcher: bpy.data.objects.remove(o)
c=s.camera; c.location=(0,-13,2.6); c.data.lens=80; c.data.sensor_height=24; look_at(c,(0,0,2.6))
if True:   # luz ancha y rasante para que el metal no quede plano
    d=bpy.data.lights.new("r","AREA"); d.energy=900 if NE else 170; d.shape="RECTANGLE"; d.size,d.size_y=7,2.5; q=bpy.data.objects.new("r",d); bpy.context.collection.objects.link(q); q.location=(-3.5,-7,8.5); look_at(q,(0,-1,2.6))
for f in range(a,b+1,p):
    u=min(1,f/20); e=1-(1-u)**3; g.rotation_mode="XYZ"; g.rotation_euler=(math.radians(90-14*(1)),math.radians(0),math.radians(-200*(1-e)-20+5*f/30)); g.location=(0,0,2.6)
    s.render.filepath=f"{O}/c{f:03d}.png"; s.render.image_settings.color_mode="RGBA"; bpy.ops.render.render(write_still=True)
