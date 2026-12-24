"""Navidad: gorro (G), arbolito de tuercas que se arma (A) y tamales (M). Uso: python navidad3d.py G|A|M CARPETA inicio fin ancho muestras"""
import json,random
from personaje import *
from bpy_extras.object_utils import world_to_camera_view
TO,OUT,I0,I1,AN,MU=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7]); bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(7)
C=lambda:bpy.context.scene
def vacio(): g=bpy.data.objects.new("g",None); bpy.context.collection.objects.link(g); return g
def pelusa(o,f=.05,esc=.09):
    t=bpy.data.textures.new("t","CLOUDS"); t.noise_scale=esc; t.noise_depth=2; s=o.modifiers.new("s","SUBSURF"); s.levels=s.render_levels=2; d=o.modifiers.new("d","DISPLACE"); d.texture=t; d.strength=f; d.mid_level=.35; d.texture_coords="LOCAL"
def tuerca(r,h,m,hueco=.52):   # hexagonal con agujero, eje z
    n=48; V=[]; F=[]
    for z in(-h/2,h/2):
        for k in(0,1):
            for i in range(n): a=2*math.pi*i/n; q=(a%(math.pi/3))-math.pi/6; R_=r*math.cos(math.pi/6)/math.cos(q) if k==0 else r*hueco; V.append((R_*math.cos(a),R_*math.sin(a),z))
    for i in range(n):
        j=(i+1)%n; F+=[(i,j,j+2*n,i+2*n),(j+n,i+n,i+3*n,j+3*n),(i+2*n,j+2*n,j+3*n,i+3*n),(j,i,i+n,j+n)]
    o=add(mesh(V,F),m,"tuerca",False); b=o.modifiers.new("b","BEVEL"); b.width=r*.07; b.segments=2; b.limit_method="ANGLE"; b.angle_limit=.6; return o
def emite(n,h,e): m=mat(n,h,.4); q=m.node_tree.nodes["Principled BSDF"].inputs; q["Emission Color"].default_value=srgb(h); q["Emission Strength"].default_value=e; return m
if TO=="G":
    roja=mat("tela","#ea1820",.8,0,0,.0); texture(roja,(60,60,60),.10,(.75,.95)); blanca=mat("felpa","#f7f4ee",.95,0,0,.25)
    old=set(bpy.data.objects); helmet(*[mat(n,"#888888") for n in "abc"]); group(old,(0,0,.42),(0,0,0),.95); casco=[o for o in bpy.data.objects if o not in old]
    Z=float(sys.argv[7]) if len(sys.argv)>7 else 0
    old=set(bpy.data.objects)
    bpy.ops.mesh.primitive_torus_add(major_radius=.80,minor_radius=.17,major_segments=96,minor_segments=24); q=bpy.context.object; q.data.materials.append(blanca); bpy.ops.object.shade_smooth(); pelusa(q)
    tube([(0,0,-.05),(0,0,.25),(.04,0,.62),(.22,-.02,.98),(.58,-.05,1.16),(.98,-.12,1.02),(1.22,-.18,.66),(1.30,-.2,.40)],.80,roja,[1.0,.97,.80,.60,.44,.30,.18,.10],False)
    p=ball((1.31,-.21,.24),.23,blanca); pelusa(p,.07)
    group(old,(.34,.10,5.13),(math.radians(2),math.radians(13),0)); G_=[o for o in bpy.data.objects if o not in old and o.parent is None]
    print("CASCO",[(o.name,[round(x,2) for x in o.matrix_world.translation]) for o in casco][:3])
elif TO=="A":
    ver=mat("verde","#0f7a3a",.30,.75,.25); ver2=mat("verde2","#0a5c2c",.32,.75,.25); osc=mat("fondo","#05311a",.7); oro=mat("oro","#f2b233",.22,.95); rojo=mat("rojo","#d3121a",.28,.35,.4); zi=mat("zinc","#c3c9cf",.26,1); luz=emite("luz","#ffd98a",9)
    NI=8; PZ=[]; LU=[]; base=1.02; alt=3.0
    for k in range(NI):
        u=k/(NI-1); r=1.30*(1-u)+.20*u; z=base+alt*u; n=max(5,round(2*math.pi*r/.40)); g=vacio(); g.location=(0,0,0); s=.235 if k<NI-1 else .19
        for i in range(n):
            a=2*math.pi*(i+.5*(k%2))/n-math.pi/2; o=tuerca(s,.15,ver if (i+k)%3 else ver2); o.location=(r*math.cos(a),r*math.sin(a),z); d=Vector((math.cos(a),math.sin(a),.36)); o.rotation_euler=d.to_track_quat("Z","Y").to_euler(); o.parent=g
            q=(i*3+k*2)%7; c=Vector(o.location)+d.normalized()*.06
            if q in(0,3): b=ball(c,.085,luz); b.parent=g; LU.append((k,b))
            elif q==5: b=prism([(.135*math.cos(math.pi/3*j),.135*math.sin(math.pi/3*j)) for j in range(6)],0,.13,oro if k%2 else rojo,.02); b=b if not isinstance(b,(list,tuple)) else b[0]; b.location=c; b.rotation_euler=o.rotation_euler; b.parent=g
        q=lathe([(0,.0),(r*.86,.0),(max(.02,r*.86-.40),.52),(0,.52)],osc,64); q.location=(0,0,z-.24); q.parent=g; PZ.append((g,2+k*2.6))
    g=vacio(); P=[]
    for i in range(10): a=math.pi/2+math.pi*i/5; q=.42 if i%2==0 else .18; P.append((q*math.cos(a),q*math.sin(a)))
    s=prism(P,-.08,.08,oro,.03); s=s if not isinstance(s,(list,tuple)) else s[0]; s.rotation_euler=(math.radians(90),0,math.radians(-8)); s.location=(0,0,base+alt+.50); s.parent=g; PZ.append((g,2+NI*2.6+1))
    tr=lathe([(0,.12),(.30,.12),(.30,1.0),(0,1.0)],zi,48); thread(.27,.14,.95,zi,.13,.06); lathe([(0,0),(.95,0),(.95,.10),(0,.10)],zi,96); q=tuerca(.52,.26,zi,.5); q.location=(0,0,.23)
    def pon(f):
        for g,t in PZ:
            q=min(1,max(0,(f-t)/6)); g.location.z=5*(1-(1-(1-q)**2)) if q<1 else .10*math.exp(-(f-t-6)*.55)*abs(math.sin((f-t-6)*1.1)); 
            for o in g.children_recursive: o.hide_render=f<t
else:
    hoja=mat("hoja","#8fae4a",.55,0,.15); texture(hoja,(3,40,3),.35,(.45,.65)); hoja2=mat("hoja2","#7a9a3c",.55,0,.15); texture(hoja2,(3,40,3),.35,(.45,.65)); hilo=mat("hilo","#fffaf0",.8)
    def tamal(z,m,rz):
        o=box((0,0,z),(2.5,1.62,.56),m,.17); return o
    old=set(bpy.data.objects); tamal(.32,hoja,0); tamal(.90,hoja2,0)
    def vuelta(P): tube([p for p in P for _ in(0,1,2)],.036,hilo)   # puntos repetidos: esquinas ceñidas
    for x in(-.55,.55): vuelta([(x,-.80,.02),(x,-.835,.32),(x,-.835,.90),(x,-.80,1.17),(x,-.60,1.20),(x,.60,1.20),(x,.80,1.17),(x,.835,.9)])
    vuelta([(-1.24,0,.02),(-1.275,0,.32),(-1.275,0,.90),(-1.24,0,1.17),(-1.0,0,1.205),(1.0,0,1.205),(1.24,0,1.17),(1.275,0,.90),(1.275,0,.32),(1.24,0,.02)])
    for sx in(-1,1): tube([(.55,0,1.25),(.55+.18*sx,-.16,1.44),(.55+.46*sx,-.26,1.50),(.55+.44*sx,-.02,1.34),(.55,0,1.25)],.03,hilo); tube([(.55,0,1.25),(.55+.12*sx,-.3,1.27),(.55+.3*sx,-.62,1.24)],.03,hilo)
    ball((.55,-.02,1.27),.075,hilo); group(old,(0,0,1.4),(math.radians(20),0,math.radians(24)))
scene(AN,int(AN*4/3),MU,True); s=C(); r=s.render; cam=s.camera
if TO!="A":
    for o in list(bpy.data.objects):
        if o.is_shadow_catcher: bpy.data.objects.remove(o)
if TO=="G":   # lienzo más alto: 400 px extra arriba (con ancho 1080)
    k=(1440+400)/1440; r.resolution_y=int(AN*4/3*k); cam.data.sensor_height=32*k; cam.data.shift_y=(400/2)/(1440+400)
    for o in casco: o.is_holdout=True
    bpy.context.view_layer.update(); top=max((o.matrix_world@Vector(c)).z for o in casco if o.type=="MESH" for c in o.bound_box); print("TOPE",top)
elif TO=="A":
    r.use_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.12,.92,.05,1
    pon(99); bpy.context.view_layer.update(); L=[]
    for k,b in LU:
        p=b.matrix_world.translation; v=world_to_camera_view(s,cam,p)
        if p.y<.25: L.append([k,v.x*1080,(1-v.y)*1440])
    json.dump(L,open(OUT+"/luces.json","w"))
r.image_settings.color_mode="RGBA"
for f in range(I0,I1+1):
    if TO=="A": pon(f)
    r.filepath=f"{OUT}/{TO}{f:03d}.png"; bpy.ops.render.render(write_still=True); print("LISTO",TO,f,flush=True)
