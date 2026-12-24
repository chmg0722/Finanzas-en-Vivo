"""Piezas 3D de fechas. Uso: python fechas3d.py 2027|corazon|sombrero|casco|cruz|martillo|lapiz salida.png ancho muestras"""
from personaje import *
from bpy_extras.object_utils import world_to_camera_view
Q,OUT,AN,MU=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); bpy.ops.wm.read_factory_settings(use_empty=True)
zi=mat("zinc","#c3c9cf",.24,1); oro=mat("oro","#f2b233",.22,.95); rojo=mat("rojo","#d3121a",.26,.25,.5); neg=mat("negro","#2b2d30",.4,.4)
def hexag(r,z0,z1,m,b=.04): return prism([(r*math.cos(math.pi/3*j),r*math.sin(math.pi/3*j)) for j in range(6)],z0,z1,m,b)
def tornillo(l=2.0,r=.30,m=zi): old=set(bpy.data.objects); hexag(r*1.9,0,r*1.25,m); lathe([(r*2.05,-.05),(r*2.05,0),(0,0)],m); lathe([(0,-l*.35),(r*1.02,-l*.35),(r*1.02,0),(0,0)],m); thread(r*.95,-l,-l*.33,m,r*.42,r*.2); return old
def tuerca(r,h,m,hueco=.55):
    n=48; V=[];F=[]
    for z in(-h/2,h/2):
        for k in(0,1):
            for i in range(n): a=2*math.pi*i/n; q=(a%(math.pi/3))-math.pi/6; d=r*math.cos(math.pi/6)/math.cos(q) if k==0 else r*hueco; V.append((d*math.cos(a),d*math.sin(a),z))
    for i in range(n): j=(i+1)%n; F+=[(i,j,j+2*n,i+2*n),(j+n,i+n,i+3*n,j+3*n),(i+2*n,j+2*n,j+3*n,i+3*n),(j,i,i+n,j+n)]
    o=add(mesh(V,F),m,"tuerca",False); b=o.modifiers.new("b","BEVEL"); b.width=r*.07; b.segments=3; b.limit_method="ANGLE"; b.angle_limit=.6; return o
def cara(o): o.rotation_euler=(math.radians(82),0,math.radians(-8)); return o
if Q=="2027":
    import pathlib; f=bpy.data.fonts.load(str(pathlib.Path(__file__).resolve().parent/"fuentes/Archivo.ttf")); X=-1.98
    for i,c in enumerate("2027"):
        if c=="0": o=cara(tuerca(.80,.46,rojo,.52)); o.location=(-.66,0,2.60); o.rotation_euler=(math.radians(84),0,math.radians(-6)); continue
        u=bpy.data.curves.new("t","FONT"); u.body=c; u.font=f; u.size=2.1; u.align_x="CENTER"; u.extrude=.20; u.bevel_depth=.05; u.bevel_resolution=4; u.offset=.045; u.materials.append(oro); o=bpy.data.objects.new("t",u); bpy.context.collection.objects.link(o); o.rotation_euler=(math.radians(88),0,math.radians(-6)); o.location=((-2.05,0,.72,1.96)[i],0,1.88)
elif Q=="corazon":
    P=[]
    for i in range(80): t=2*math.pi*i/80; P.append((16*math.sin(t)**3/11,(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/11))
    o=prism(P[::-1],-.25,.25,rojo,.20,8); o.rotation_euler=(math.radians(88),0,math.radians(-6)); o.location=(0,.5,2.75)
    old=tornillo(2.3,.30); e=group(old,(-.95,-.55,3.25),(math.radians(8),math.radians(48),0)); o=cara(tuerca(.62,.42,oro,.50)); o.location=(1.02,-.75,2.0); o.rotation_euler=(math.radians(70),0,math.radians(-25))
elif Q=="sombrero":   # sombrero de vaquero
    cu=mat("paja","#e2bd7c",.75); texture(cu,(60,60,60),.35); ci=mat("cinta","#7d1015",.6); n=128; V=[];F=[]; pr=[(1.02,.0),(1.3,-.03),(1.75,-.02),(2.15,.06),(2.18,.10),(1.75,.03),(1.3,.03),(1.02,.10),(.98,.35),(.92,.70),(.80,.98),(.55,1.05),(.25,.94),(.001,.90)]
    for r,z in pr:
        for i in range(n): a=2*math.pi*i/n; w=max(0,r-1.02); x=r*math.cos(a); y=r*math.sin(a)*.86; zz=z+.42*w*abs(math.cos(a))**2.2-.10*w*abs(math.sin(a)); zz-=.16*math.exp(-(y/.22)**2)*(1 if r<.85 else 0)*(1 if z>.8 else 0)*0; zz-=.26*math.exp(-(x/.24)**2)*(1 if z>.88 and r<.9 else 0); V.append((x,y,zz))
    for j in range(len(pr)-1):
        for i in range(n): k=(i+1)%n; F.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    o=add(mesh(V,F),cu); q=o.modifiers.new("s","SUBSURF"); q.levels=q.render_levels=1; o.location=(0,0,2.6); V=lathe([(1.045,.10),(1.03,.32),(1.0,.32),(1.0,.10)],ci); V.scale=(1,.87,1); V.location=(0,0,2.6)
elif Q=="casco":
    helmet(mat("morado","#6a2fb0",.38,0,.35),mat("blanco","#fbfaf6",.35,0,.3),neg)
elif Q=="cruz":
    ma=mat("madera","#8a5630",.6); wood(ma) if False else texture(ma,(4,4,40),.4); ma2=mat("madera2","#7a4a28",.6); texture(ma2,(40,4,4),.4); old=set(bpy.data.objects); box((0,0,2.6),(.42,.34,4.3),ma,.04); box((0,-.30,3.45),(2.5,.30,.42),ma2,.04); k=set(bpy.data.objects); tornillo(1.0,.13,neg); group(k,(0,-.45,3.45),(math.radians(90),0,0)); group(old,(0,0,0),(0,0,math.radians(-10)))
elif Q=="martillo":
    ma=mat("madera","#a86b39",.5); texture(ma,(30,30,3),.3); old=set(bpy.data.objects); tube([(0,0,0),(0,0,1.0),(0,0,2.2),(0,0,3.1)],.15,ma,[1.25,1.0,.85,1.0]); lathe([(0,-.95),(.30,-.95),(.33,-.90),(.33,-.62),(.24,-.52),(.24,.25),(0,.25)],zi).rotation_euler=(0,math.radians(90),0); h=bpy.data.objects[-1] if False else None
    for o in list(bpy.data.objects):
        if o not in old and abs(o.rotation_euler.y-math.radians(90))<.01: o.location=(.0,0,3.0)
    for s in(-1,1): tube([(.15,.10*s,3.02),(.55,.13*s,3.02),(.95,.17*s,2.90),(1.18,.20*s,2.66)],.13,zi,[1.2,1.0,.75,.35])
    group(old,(.55,0,.75),(0,math.radians(-24),0)); k=tornillo(1.7,.24); group(k,(-1.25,-.6,2.0),(0,math.radians(18),0))
elif Q=="lapiz":   # lápiz con cabeza de tornillo
    am=mat("amarillo","#f7b416",.35,0,.3); ma=mat("madera","#e6b780",.6); old=set(bpy.data.objects); hexag(.42,-1.7,1.5,am,.05); lathe([(.41,-1.7),(.13,-2.45),(0,-2.45)],ma); lathe([(.135,-2.44),(0,-2.80)],neg); lathe([(0,1.5),(.44,1.5),(.44,1.95),(0,1.95)],zi); hexag(.62,1.95,2.45,zi,.06); group(old,(0,0,2.7),(math.radians(6),math.radians(32),0))
scene(AN,int(AN*4/3),MU,True); s=bpy.context.scene; r=s.render
for o in list(bpy.data.objects):
    if o.is_shadow_catcher: bpy.data.objects.remove(o)
if Q=="casco": s.camera.data.lens=104; look_at(s.camera,(0,0,4.4))
if Q in("2027","corazon"): s.camera.data.lens=68
r.filepath=OUT; r.image_settings.color_mode="RGBA"; bpy.ops.render.render(write_still=True)
