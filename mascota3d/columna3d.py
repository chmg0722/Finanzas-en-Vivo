"""Columna amarrada al concreto con pernos de anclaje. Uso: python columna3d.py CARPETA A|B inicio fin paso [ancho] [muestras]"""
import bpy,sys,math,mathutils
from mathutils import Vector
OUT,TOMA,I0,I1,PASO=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]); AN=int(sys.argv[6]) if len(sys.argv)>6 else 720; MU=int(sys.argv[7]) if len(sys.argv)>7 else 24
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(n,c,met=0,ro=.5,bump=0,esc=30,var=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N["Principled BSDF"]; b.inputs["Base Color"].default_value=(*c,1); b.inputs["Metallic"].default_value=met; b.inputs["Roughness"].default_value=ro
    if bump or var:
        co=N.new("ShaderNodeTexCoord"); t=N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=esc; t.inputs["Detail"].default_value=8; L.new(co.outputs["Object"],t.inputs["Vector"])
        if bump: u=N.new("ShaderNodeBump"); u.inputs["Strength"].default_value=bump; u.inputs["Distance"].default_value=.03; L.new(t.outputs[0],u.inputs["Height"]); L.new(u.outputs[0],b.inputs["Normal"])
        if var: r=N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7; r.color_ramp.elements[0].color=(*[x*(1-var) for x in c],1); r.color_ramp.elements[1].color=(*[min(1,x*(1+var)) for x in c],1); L.new(t.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs["Base Color"])
    return m
ZINC=mat("zinc",(.62,.66,.70),1,.27,.05,60,.10); ACERO=mat("acero",(.050,.056,.064),.35,.42,.10,14,.25); PLACA=mat("placa",(.17,.18,.20),.85,.38,.12,18,.25); ROJO=mat("rojo",(.62,.008,.006),0,.35); CONC=mat("conc",(.36,.35,.33),0,.9,.35,9,.18)
# cara cortada: piedra dentro del concreto
CORTE=bpy.data.materials.new("corte"); CORTE.use_nodes=True; N,L=CORTE.node_tree.nodes,CORTE.node_tree.links; b=N["Principled BSDF"]; b.inputs["Roughness"].default_value=.85; co=N.new("ShaderNodeTexCoord"); v=N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value=6.5; L.new(co.outputs["Object"],v.inputs["Vector"])
r=N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position=.36; r.color_ramp.elements[1].position=.44; r.color_ramp.elements[0].color=(1,1,1,1); r.color_ramp.elements[1].color=(0,0,0,1); L.new(v.outputs["Distance"],r.inputs[0])
h=N.new("ShaderNodeSeparateColor"); L.new(v.outputs["Color"],h.inputs[0]); r2=N.new("ShaderNodeValToRGB"); r2.color_ramp.elements[0].color=(.15,.145,.14,1); r2.color_ramp.elements[1].color=(.50,.47,.43,1); L.new(h.outputs[0],r2.inputs[0]); mx=N.new("ShaderNodeMix"); mx.data_type="RGBA"; L.new(r.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(.30,.29,.275,1); L.new(r2.outputs[0],mx.inputs[7]); L.new(mx.outputs[2],b.inputs["Base Color"])
def ob(n,V,F,m,suave=True):
    me=bpy.data.meshes.new(n); me.from_pydata(V,[],F); me.update(); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); me.materials.append(m)
    if suave: me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    return o
def caja(c,s,m,bis=.02):
    x,y,z=[q/2 for q in s]; V=[(a*x,b_*y,d*z) for a in(-1,1) for b_ in(-1,1) for d in(-1,1)]; o=ob("caja",V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,False); o.location=c
    if bis: q=o.modifiers.new("b","BEVEL"); q.width=bis; q.segments=3
    return o
def hexa(r,h,agujero,m,bis=.035):   # tuerca
    V=[];F=[]; n=6
    for z in(-h/2,h/2):
        for i in range(n): a=math.pi/3*i; V.append((r*math.cos(a),r*math.sin(a),z))
    F=[(0,5,4,3,2,1),(6,7,8,9,10,11)]+[(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)]; o=ob("tuerca",V,F,m,False); q=o.modifiers.new("b","BEVEL"); q.width=bis; q.segments=3; return o
def cil(r,h,m,c=(0,0,0),n=64,bis=.012):
    V=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for z in(-h/2,h/2) for i in range(n)]; o=ob("cil",V,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m,False); o.location=c; q=o.modifiers.new("b","BEVEL"); q.width=bis; q.segments=2; q.limit_method="ANGLE"; return o
RB=.145; PT=.062
def rosca(z0,z1,c,m,pinta=None):
    n=72; k=9; nz=int((z1-z0)/PT*k); V=[];F=[];M=[]
    for j in range(nz+1):
        z=z0+(z1-z0)*j/nz
        for i in range(n):
            f=(z/PT-i/n)%1; t=abs(2*f-1); R=RB*(1-.17*min(1,max(0,(t-.12)/.76))); R=min(R,RB*.80+(z1-z)*1.1); V.append((R*math.cos(2*math.pi*i/n),R*math.sin(2*math.pi*i/n),z))
    for j in range(nz):
        for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)); M.append(1 if pinta and z0+(z1-z0)*j/nz>z1-pinta else 0)
    F.append(tuple(nz*n+i for i in range(n))); M.append(1 if pinta else 0); o=ob("rosca",V,F,m); o.data.materials.append(ROJO); o.data.polygons.foreach_set("material_index",M); o.location=c; return o
def tubo(P,r,m,n=40):
    V=[];F=[]
    for j,p in enumerate(P):
        t=(P[min(j+1,len(P)-1)]-P[max(j-1,0)]).normalized(); a=Vector((0,1,0)); b_=t.cross(a).normalized()
        for i in range(n): q=2*math.pi*i/n; V.append(p+a*(r*math.cos(q))+b_*(r*math.sin(q)))
    for j in range(len(P)-1):
        for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    F+= [tuple(range(n-1,-1,-1)),tuple((len(P)-1)*n+i for i in range(n))]; return ob("tubo",V,F,m)
# ---- concreto (cortado por el eje de los pernos de adelante) y pernos en L
YC=-1.0; bl=caja((0,YC+1.75,-2.5),(3.7,3.5,5.0),CONC,.03); bl.data.materials.append(CORTE); bl.data.polygons[2 if False else 0].material_index=0
for p in bl.data.polygons:
    if p.normal.y<-.9: p.material_index=1
XS=1.05; TZ=.72; tu=[]
for sx in(-1,1):
    for y in(YC,1.0):
        rosca(-.55,TZ,(sx*XS,y,0),ZINC,.13); R=.36; zb=-2.55
        P=[Vector((sx*XS,y,z)) for z in(-.5,-1.2,zb+R)]+[Vector((sx*(XS-R+R*math.cos(q)),y,zb+R-R*math.sin(q))) for q in [math.pi/2*i/14 for i in range(1,15)]]+[Vector((sx*(XS-R-.5),y,zb))]; tubo(P,RB*.98,ZINC)
        w=cil(.33,.05,ZINC,(sx*XS,y,0)); t=hexa(.29,.25,0,ZINC); tu.append((w,t,sx,y))
pl=bpy.data.objects.new("grupo",None); sc.collection.objects.link(pl)
for o in(caja((0,0,.09),(2.95,2.95,.18),PLACA,.018),caja((0,-.62,4.2),(1.5,.13,8.1),ACERO,.02),caja((0,.62,4.2),(1.5,.13,8.1),ACERO,.02),caja((0,0,4.2),(.10,1.2,8.1),ACERO,.0)): o.parent=pl
for y in(-.70,.70): o=caja((0,y,.215),(1.5,.09,.09),PLACA,.03); o.parent=pl
# ---- luz
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.020,.022,.026,1); w.node_tree.nodes["Background"].inputs[1].default_value=1
def area(p,a,e,t,c=(1,1,1)):
    d=bpy.data.lights.new("l","AREA"); d.energy=e; d.shape="RECTANGLE"; d.size,d.size_y=t; d.color=c; o=bpy.data.objects.new("l",d); o.location=p; o.rotation_euler=(Vector(a)-Vector(p)).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(o)
area((-5,-6,5),(0,0,0),620,(3,5),(1,.96,.90)); area((5.5,-3,2.5),(0,0,.3),380,(1.2,6),(.82,.90,1)); area((3.5,5,5),(0,0,1.5),900,(4,4),(1,.25,.18)); area((0,-7,-1.5),(0,-1,-1.8),130,(6,2))
fo=ob("fondo",[(-30,14,-20),(30,14,-20),(30,14,30),(-30,14,30)],[(0,1,2,3)],mat("fondo",(.035,.037,.041),0,.9))
cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); sc.camera=co
# ---- animación (24 fps)
FPS=24; e3=lambda x:1-(1-min(1,max(0,x)))**3; ss=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x)))
def pon(f):
    t=f/FPS
    if TOMA=="A":
        u=min(1,t/.62); z=3.4*(1-u*u) if u<1 else .07*abs(math.sin((t-.62)*17))*math.exp(-(t-.62)*9); pl.location.z=z
        for i,(w_,n_,sx,y) in enumerate(tu):
            q=e3((t-.85-.13*i)/.75); h=1.9*(1-q); w_.location=(sx*XS,y,max(.205,.205+h*.8)); n_.location=(sx*XS,y,.355+h); n_.rotation_euler.z=-h*9+.25+i
            w_.hide_render=n_.hide_render=t<.80+.13*i
        k=ss(t/3.2); p=Vector((3.2-1.3*k,-12.6+1.5*k,2.7-.5*k)); a=Vector((0,-.6,-.42)); cam.lens=50; cam.dof.use_dof=False
    else:
        pl.location.z=0
        for i,(w_,n_,sx,y) in enumerate(tu):
            h=(.19*(1-ss(t/1.15)) if (sx<0 and y<0) else 0); w_.location=(sx*XS,y,.205); n_.location=(sx*XS,y,.355+h); n_.rotation_euler.z=.25+i-h*15
        k=t/1.6; c=Vector((-XS,YC,.42)); p=c+Vector((-1.25+.75*k,-3.0,.95-.12*k)); a=c+Vector((.12,0,-.02)); cam.lens=62; cam.dof.use_dof=True; cam.dof.focus_distance=(c-p).length-.2; cam.dof.aperture_fstop=1.1
    co.location=p; co.rotation_euler=(a-p).to_track_quat("-Z","Y").to_euler()
r_=sc.render; r_.engine="CYCLES"; r_.resolution_x=AN; r_.resolution_y=AN*16//9; r_.resolution_percentage=100; r_.fps=FPS; r_.use_persistent_data=True
cy=sc.cycles; cy.device="CPU"; cy.samples=MU; cy.use_denoising=True; cy.max_bounces=5; cy.adaptive_threshold=.04; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=.55
# desenfoque de movimiento con cuadros clave
for f in range(I0-1,I1+2):
    pon(f)
    for o in [co,pl]+[x for q in tu for x in q[:2]]:
        o.keyframe_insert("location",frame=f); o.keyframe_insert("rotation_euler",frame=f); 
        if o not in(co,pl): o.keyframe_insert("hide_render",frame=f)
r_.use_motion_blur=True; r_.motion_blur_shutter=.45
pon(I0)
import time
for f in range(I0,I1+1,PASO):
    q=time.time(); sc.frame_set(f); r_.filepath=f"{OUT}/{TOMA}{f:04d}.png"; bpy.ops.render.render(write_still=True); print("LISTO",f,round(time.time()-q,1),flush=True)
