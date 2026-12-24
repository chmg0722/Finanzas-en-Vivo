"""Mascota 3D de Tornillos MG. Uso: python personaje.py POSE salida.png [ancho] [muestras] [transparente 0/1]"""
import bpy, math, sys
from mathutils import Vector
R=.86                       # radio del cuerpo
def srgb(h): 
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)]; return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)+(1,)
def mat(n,h,rough=.4,metal=0,coat=0,sss=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value=srgb(h); b["Roughness"].default_value=rough; b["Metallic"].default_value=metal; b["Coat Weight"].default_value=coat; b["Coat Roughness"].default_value=.08
    if sss: b["Subsurface Weight"].default_value=sss; b["Subsurface Scale"].default_value=.05
    return m
def add(me,m,name="o",smooth=True):
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if m: me.materials.append(m)
    if smooth and hasattr(me,"polygons"):
        for p in me.polygons: p.use_smooth=True
    return o
def mesh(v,f): me=bpy.data.meshes.new("m"); me.from_pydata(v,[],f); me.update(); return me
def ball(c,s,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,location=c,rotation=rot); o=bpy.context.object; o.scale=s if hasattr(s,"__len__") else (s,)*3
    bpy.ops.object.shade_smooth(); 
    if m: o.data.materials.append(m)
    return o
def tube(pts,r,m,radii=None,caps=True):
    cu=bpy.data.curves.new("t","CURVE"); cu.dimensions="3D"; cu.bevel_depth=r; cu.bevel_resolution=8; cu.resolution_u=16; cu.use_fill_caps=True
    s=cu.splines.new("NURBS"); s.points.add(len(pts)-1); s.use_endpoint_u=True; s.order_u=min(4,len(pts))
    for i,p in enumerate(pts): s.points[i].co=(*p,1); s.points[i].radius=radii[i] if radii else 1
    o=add(cu,m)
    if caps: b=[ball(pts[i],r*(radii[i] if radii else 1),m) for i in(0,-1)]
    return [o]+b if caps else [o]
def on(x,z,off=0):          # punto (x,z) proyectado sobre el frente del cuerpo
    a=x/R; r=R+off; return (r*math.sin(a),-r*math.cos(a),z)
def patch(top,bot,x0,x1,off,m,n=48,k=14):   # parche curvo entre dos curvas
    v=[];f=[]
    for i in range(n+1):
        x=x0+(x1-x0)*i/n; a,b=top(x),bot(x)
        for j in range(k+1): v.append(on(x,a+(b-a)*j/k,off))
    for i in range(n):
        for j in range(k): q=i*(k+1)+j; f.append((q,q+1,q+k+2,q+k+1))
    return add(mesh(v,f),m)
def lathe(prof,m,n=96,rf=None):
    v=[];f=[]
    for r,z in prof:
        for i in range(n):
            a=2*math.pi*i/n; q=rf(r,z,a) if rf else r; v.append((q*math.sin(a),-q*math.cos(a),z))
    for j in range(len(prof)-1):
        for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    f+= [tuple(range(n))[::-1],tuple((len(prof)-1)*n+i for i in range(n))]
    return add(mesh(v,f),m)
def fuse(objs,m,vox=.018,it=8):  # une piezas en una sola forma suave
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.convert(target="MESH"); bpy.ops.object.join(); o=bpy.context.object
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    a=o.modifiers.new("r","REMESH"); a.mode="VOXEL"; a.voxel_size=vox; a.use_smooth_shade=True
    s=o.modifiers.new("s","SMOOTH"); s.factor=.5; s.iterations=it
    o.data.materials.clear(); o.data.materials.append(m); return o


YF=-1.0                     # plano de la cara
def on(x,z,off=0): return (x,YF-off,z)
def texture(m,scale,bump,rough=None):   # cepillado / cuero
    nt=m.node_tree; n=nt.nodes; L=nt.links; p=n["Principled BSDF"]
    tc=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=scale; no=n.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=1; no.inputs["Detail"].default_value=4
    L.new(tc.outputs["Object"],mp.inputs[0]); L.new(mp.outputs[0],no.inputs["Vector"])
    bp=n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=bump; bp.inputs["Distance"].default_value=.01; L.new(no.outputs[0],bp.inputs["Height"]); L.new(bp.outputs[0],p.inputs["Normal"])
    if rough:
        r=n.new("ShaderNodeMapRange"); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value,r.inputs[4].default_value=rough; L.new(no.outputs[0],r.inputs[0]); L.new(r.outputs[0],p.inputs["Roughness"])
def box(c,s,m,bev=.03,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=rot); o=bpy.context.object; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=5; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def prism(P,z0,z1,m,bev=.03,seg=5):
    n=len(P); v=[(x,y,z) for z in(z0,z1) for x,y in P]; f=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    o=add(mesh(v,f),m); b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=seg; b.limit_method="ANGLE"; o.modifiers.new("w","WEIGHTED_NORMAL"); return o
def group(before,loc,rot=(0,0,0),sc=1):
    e=bpy.data.objects.new("grupo",None); bpy.context.collection.objects.link(e)
    for o in list(bpy.data.objects):
        if o not in before and o is not e and o.parent is None: o.parent=e
    e.location=loc; e.rotation_euler=rot; e.scale=(sc,)*3; return e
def thread(r0,z0,z1,m,pitch=.25,amp=.12,n=160):
    prof=[(r0*.55,z0),(r0*.8,z0+.03),(r0*.93,z0+.09)]; N=int((z1-z0)*170); prof+=[(r0,z0+.12+(z1-z0-.12)*i/N) for i in range(N+1)]
    def rf(r,z,a):
        if z<z0+.11: return r
        env=min(1,(z-z0-.1)/.12); t=((z/pitch)-a/(2*math.pi))%1; q=1-abs(2*t-1); q=min(1,max(0,(q-.15)/.6)); return r+amp*env*q*q*(3-2*q)
    return lathe(prof,m,n,rf)
MG_=[(80,119),(108,78),(231,78),(345,196),(461,78),(592,78),(592,766),(621,799),(642,774),(642,78),(1131,78),(1131,231),(774,231),(774,652),(975,461),(958,443),(872,443),(872,317),(1131,317),(1131,508),(621,1006),(456,854),(456,286),(344,396),(223,286),(223,466),(379,599),(379,779),(80,512)]  # emblema del logo nuevo (diciembre)

def helmet(red,white,dark):
    old=set(bpy.data.objects); AX,AY,AZ=1.60,1.46,1.02; n=192; K=56; v=[];f=[]
    st=lambda e0,e1,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-e0)/(e1-e0))))
    for j in range(K+1):
        ph=j/K*math.pi/2*.995
        for i in range(n):
            a=2*math.pi*i/n; x=AX*math.cos(ph)*math.sin(a); y=-AY*math.cos(ph)*math.cos(a); z=AZ*math.sin(ph)**.92
            h=.085*(1-st(.46,.56,abs(x)))+.05*(st(.76,.82,abs(x))-st(.98,1.04,abs(x))); h*=st(.16,.34,z)
            nv=Vector((x/AX**2,y/AY**2,z/AZ**2)).normalized(); v.append((x+nv.x*h,y+nv.y*h,z+nv.z*h))
    for j in range(K):
        for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    f.append(tuple(K*n+i for i in range(n))); dome=add(mesh(v,f),red)
    # ala con visera al frente
    v=[];f=[]; pr=[(-.10,.02),(.0,.05),(.5,.0),(.93,-.055),(1,-.085),(.96,-.115),(.5,-.06),(0,-.03),(-.10,-.02)]
    for t,z in pr:
        for i in range(n):
            a=2*math.pi*i/n; w=.13+.30*max(0,math.cos(a))**1.6; r=t*w if t>0 else t; v.append(((AX+r)*math.sin(a),-(AY+r)*math.cos(a),z-.05*max(0,math.cos(a))**2*max(0,t)))
    for j in range(len(pr)):
        for i in range(n): k=(j+1)%len(pr); f.append((j*n+i,j*n+(i+1)%n,k*n+(i+1)%n,k*n+i))
    add(mesh(v,f),red)
    # emblema MG adaptado a la curva
    bpy.context.view_layer.update(); k=.76/1051; cu=bpy.data.curves.new("mg","CURVE"); cu.dimensions="2D"; cu.fill_mode="BOTH"; cu.extrude=.03
    for P in(MG_,):
        s=cu.splines.new("POLY"); s.points.add(len(P)-1); s.use_cyclic_u=True
        for i,(px,py) in enumerate(P): s.points[i].co=((px-605)*k,(530-py)*k,0,1)
    o=add(cu,white,smooth=False); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.convert(target="MESH"); o=bpy.context.object
    m=o.modifiers.new("r","REMESH"); m.mode="VOXEL"; m.voxel_size=.0065; bpy.ops.object.modifier_apply(modifier="r")
    for q in o.data.vertices:
        x,h,d=q.co; z=.42+h*.93; ok,hit,nn,_=dome.ray_cast(Vector((x,-4,z)),Vector((0,1,0)))
        q.co=hit+nn*(d+.004)
    for p in o.data.polygons: p.use_smooth=True
    return group(old,(0,.04,4.03),(math.radians(-7),0,0))

def boot(sx,black,rub,red,steel,lace):
    old=set(bpy.data.objects)
    U=fuse([ball((0,-.42,.32),(.36,.40,.27),None),ball((0,-.05,.34),(.31,.44,.30),None),ball((0,.12,.36),(.30,.30,.30),None)]+tube([(0,.08,.3),(0,.08,.78)],.285,None),black,.02,14)
    lathe([(.27,.80),(.325,.82),(.35,.88),(.345,.95),(.30,.98),(.24,.96),(.22,.85)],black).location=(0,.08,-.02)
    out=[]
    for i in range(48):
        a=2*math.pi*i/48; c,s=math.cos(a),math.sin(a); w=.385 if s<0 else .335; out.append((w*abs(c)**.8*(1 if c>0 else -1),-.17+.68*abs(s)**.8*(1 if s>0 else -1) if s<0 else -.17+.62*abs(s)**.8))
    prism(out,.055,.2,rub,.03)
    for i in range(0,48,3):
        x,y=out[i]; a=math.atan2(y+.17,x); box((x*.93,-.17+(y+.17)*.95,.045),(.10,.085,.09),rub,.012,(0,0,a))
    for i,(y,z,w) in enumerate([(-.36,.585,.12),(-.27,.67,.125),(-.225,.765,.13)]):   # cordones
        for q in(-1,1):
            tube([(q*w,y+.03,z-.01),(q*w*.3,y-.035,z+.02),(-q*w,y+.01,z+.065)],.018,lace); ball((q*w*1.12,y+.035,z),.03,steel)
    for q in(-1,1): tube([(q*.275,.10,.74),(q*.285,.0,.56),(q*.30,-.14,.42),(q*.345,-.32,.30)],.024,red)
    return group(old,(.60*sx,-.02,0),(0,0,math.radians(20*sx)),.88)

def build(pose):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    red=mat("rojo","#c00a0c",.38,0,.35); steel=mat("acero","#b3b7b9",.34,.93); texture(steel,(5,5,70),.12,(.24,.40)); face_m=mat("acero_cara","#b4b8ba",.45,.8); texture(face_m,(4,4,60),.10,(.40,.54))
    white=mat("blanco","#fbfaf6",.35,0,.3); teeth=mat("dientes","#fffdf6",.25,0,.4); leather=mat("cuero","#222325",.55); texture(leather,(38,38,38),.35); rub=mat("suela","#2c2c2e",.7); brow=mat("ceja","#1f1b1a",.55); lace=mat("cordon","#3a3a3d",.8)
    mouth=mat("boca","#4a070c",.5); tongue=mat("lengua","#b5484a",.35,0,.4); line=mat("linea","#35292a",.45); redm=mat("rojo_mate","#b50f10",.55)
    # cuerpo roscado
    thread(.76,1.12,3.12,steel,.27,.125)
    prev=set(bpy.data.objects)
    # cabeza hexagonal
    W=.98; C=1.50; o=prism([(-W,YF),(W,YF),(C,0),(W,-YF),(-W,-YF),(-C,0)],2.68,4.25,face_m,.075,8)
    lathe([(.7,2.58),(.98,2.61),(1.02,2.65),(1.02,2.72)],steel)
    helmet(red,white,leather)
    # cara
    face=pose.get("face","feliz"); look=Vector(pose.get("look",(0,0))); ez=3.50
    for sx in(-1,1):
        x=.40*sx
        if (face=="guino" and sx==1) or pose.get("blink"): tube([on(x-.25,ez-.06,.03),on(x-.14,ez+.10,.04),on(x+.14,ez+.10,.04),on(x+.25,ez-.06,.03)],.036,brow)
        else:
            e=mat("ojo%d"%sx,"#ffffff",.12); e.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value=.2; nt=e.node_tree; n=nt.nodes; L=nt.links
            tc=n.new("ShaderNodeTexCoord"); vm=n.new("ShaderNodeVectorMath"); vm.operation="DISTANCE"; vm.inputs[1].default_value=Vector((look.x-.10*sx,-1,look.y)).normalized()
            cr=n.new("ShaderNodeValToRGB"); E=cr.color_ramp.elements; E[0].position=0; E[0].color=srgb("#0d0706"); E[1].position=.34; E[1].color=srgb("#0d0706")
            for p,h in((.37,"#341a0e"),(.56,"#5b3419"),(.595,"#2a130a"),(.645,"#2a130a"),(.665,"#ffffff")): q=E.new(p); q.color=srgb(h)
            L.new(tc.outputs["Object"],vm.inputs[0]); L.new(vm.outputs["Value"],cr.inputs[0]); L.new(cr.outputs[0],n["Principled BSDF"].inputs["Base Color"])
            ball((x,YF+.02,ez),(.25,.15,.29),e)
            tube([(x+.257*math.cos(t),YF-.005,ez+.297*math.sin(t)) for t in [i*math.pi/20 for i in range(41)]],.013,line,caps=False)
            g=mat("brillo","#ffffff",.2); gi=g.node_tree.nodes["Principled BSDF"].inputs; gi["Emission Color"].default_value=(1,1,1,1); gi["Emission Strength"].default_value=1.3
            ball((x-.075+look.x*.2-.02*sx,YF-.115,ez+.11+look.y*.2),(.05,.02,.06),g)
        dy=pose.get("brows",(0,0))[(sx+1)//2]
        ti=pose.get("tilt",0); tube([on(x-.23*sx,3.83+dy+ti,.03),on(x-.02*sx,3.93+dy+ti*.35,.05),on(x+.25*sx,3.86+dy-ti*.75,.03)],.052,brow,[1.1,1.15,.65])
    if face=="hablando": w,t0,dp=.28,3.07,.27
    else: w,t0,dp=.46,3.05,.25
    BOCAS={"cerrada":(.40,2.99,0),"chica":(.30,3.03,.10),"media":(.36,3.04,.18),"abierta":(.44,3.05,.27),"o":(.19,3.07,.25)}
    if "m" in pose: w,t0,dp=BOCAS[pose["m"]]
    top=lambda x:t0+.10*(x/w)**2; bot=lambda x:t0+.10-(dp+.10)*(max(0,1-(x/w)**2))**.6
    if pose.get("triste"):   # las puntas de la boca hacia abajo
        w*=.80; tb=t0+(.05 if dp else .07); top=lambda x:tb-.11*(x/w)**2+(0 if dp else .02); bot=lambda x:top(x)-dp*.92*(max(0,1-(x/w)**2))**.45
    if dp==0: tube([on(-w+2*w*i/24,top(-w+2*w*i/24),.01) for i in range(25)],.026,line)
    else:
        patch(top,bot,-w,w,.006,mouth)
        te=lambda x:max(top(x)-.10*(max(0,1-(x/(w*.94))**2))**.35,bot(x)); patch(lambda x:top(x)-.003,te,-w*.94,w*.94,.02,teeth)
        tw=w*.55; patch(lambda x:bot(x)+.01+.10*(max(0,1-(x/tw)**2))**.6,lambda x:bot(x)+.01,-tw,tw,.016,tongue)
        tube([on(-w+2*w*i/24,top(-w+2*w*i/24),.01) for i in range(25)]+[on(w-2*w*i/40,bot(w-2*w*i/40),.01) for i in range(41)],.021,line)
    group(prev,(0,0,.42),(0,0,0),.95)
    # cinturón
    prev=set(bpy.data.objects)
    lathe([(.84,1.36),(.915,1.37),(.925,1.39),(.925,1.62),(.915,1.64),(.84,1.65)],leather)
    for a,b,c,d in((-.19,-.15,1.36,1.65),(.15,.19,1.36,1.65),(-.19,.19,1.33,1.37),(-.19,.19,1.64,1.68)): box(((a+b)/2,-.965,(c+d)/2),(b-a,.05,d-c),steel,.012)
    box((.02,-.995,1.505),(.24,.025,.03),steel,.01)
    old=set(bpy.data.objects); box((0,0,0),(.46,.24,.42),leather,.06); box((0,-.03,.12),(.49,.25,.22),leather,.06); tube([(-.235,-.165,.16),(-.22,-.165,.02),(0,-.165,-.03),(.22,-.165,.02),(.235,-.165,.16)],.016,redm); ball((0,-.165,.03),.028,steel); group(old,(-.76,-.70,1.36),(0,0,math.radians(-46)))
    old=set(bpy.data.objects); box((0,0,0),(.2,.2,.42),leather,.05); tube([(0,0,.1),(0,0,.34)],.055,redm,caps=False); tube([(0,0,.32),(0,0,.50)],.05,steel); group(old,(-.37,-.96,1.37),(0,0,math.radians(-20)))
    old=set(bpy.data.objects); box((0,0,0),(.36,.22,.38),leather,.06); box((0,-.03,.11),(.38,.23,.2),leather,.05); tube([(-.18,-.15,.12),(-.17,-.15,.03),(.17,-.15,.03),(.18,-.15,.12)],.014,redm); group(old,(.80,-.64,1.38),(0,0,math.radians(50)))
    group(prev,(0,0,.14))
    # piernas, botas y brazos
    for sx in(-1,1):
        tube([(.34*sx,0,1.32),(.42*sx,0,1.15),(.52*sx,.03,.9),(.55*sx,.04,.55)],.175,steel); boot(sx,leather,rub,redm,steel,lace)
    for sx,A in((-1,pose["L"]),(1,pose["R"])):
        sh=Vector((.70*sx,-.02,2.68)); el=Vector(A["el"]); wr=Vector(A["wr"]); tube([sh,sh.lerp(el,.6),el,el.lerp(wr,.45),wr],.135,steel)
        hand(A["h"],wr,A.get("dir",(wr-el)),A.get("palm",(0,-1,0)),sx,leather,redm)

def hand(kind,wr,d,palm,sx,glove,red):
    """d: hacia dónde apuntan los dedos; palm: hacia dónde mira la palma."""
    Y=Vector(d).normalized(); Z=Vector(palm); Z=(Z-Z.dot(Y)*Y).normalized(); X=-Y.cross(Z)*sx; K=1.32
    P=lambda x,y,z=0:wr+(X*x+Y*y+Z*z)*K
    parts=[ball(P(0,.17),.165*K,None),ball(P(0,.27),.175*K,None)]+tube([P(0,-.12),P(0,.02),P(0,.14)],.172*K,None)
    def fin(a,b,c,r): parts.extend(tube([a,a.lerp(b,.5),b,b.lerp(c,.5),c],r*K,None))
    if kind=="abierta":
        fin(P(.09,.30),P(.14,.45),P(.17,.58),.075); fin(P(0,.32),P(0,.50),P(0,.64),.08); fin(P(-.10,.30),P(-.15,.44),P(-.20,.55),.072); fin(P(.09,.14),P(.22,.22),P(.31,.33),.072)
    else:
        for i,x in enumerate((.10,0,-.10)):
            if kind=="senala" and i==0: fin(P(.10,.28),P(.10,.50),P(.10,.70),.078)
            else: fin(P(x,.34,.02),P(x,.42,.13),P(x,.27,.20),.078)
        if kind=="pulgar": fin(P(.06,.10),P(.22,.13,.02),P(.36,.09,.02),.108)
        else: fin(P(.13,.14,.06),P(.14,.24,.18),P(0,.29,.25),.07)
    fuse(parts,glove,.014,5)
    ring=lambda y,r,t,m:tube([P(r*math.cos(q),y,r*math.sin(q)) for q in [i*math.pi/12 for i in range(25)]],t,m,caps=False)
    ring(-.16,.165,.05,glove); ring(.03,.176,.022,red)

HIP=lambda s:dict(el=(1.68*s,.0,2.42),wr=(1.50*s,-.22,2.06),dir=(-.62*s,-.35,-.5),palm=(-.3*s,.8,-.3),h="puno")
POSES={
 "principal":dict(face="feliz",look=(.02,.0),brows=(0,0),L=HIP(-1),R=HIP(1)),
 "saludo":dict(face="feliz",look=(0,.02),brows=(.02,.02),L=dict(el=(-1.42,-.2,2.2),wr=(-1.72,-.5,2.62),dir=(-.2,-.05,1),h="abierta"),R=HIP(1)),
 "pulgar":dict(face="guino",look=(.05,0),brows=(.02,-.05),L=HIP(-1),R=dict(el=(1.4,-.3,2.1),wr=(1.86,-.75,2.42),dir=(-.78,-.62,.05),palm=(-.62,.78,0),h="pulgar")),
 "senala":dict(face="hablando",look=(.14,.02),brows=(.02,.02),L=HIP(-1),R=dict(el=(1.4,-.25,2.2),wr=(1.70,-.6,2.55),dir=(.6,-.1,.8),h="senala")),
}
def look_at(o,t): o.rotation_euler=(Vector(t)-o.location).to_track_quat("-Z","Y").to_euler()

def bolt(m,loc,rot,sc):
    old=set(bpy.data.objects); thread(.3,0,1.5,m,.16,.05,40); prism([(.55*math.cos(i*math.pi/3),.55*math.sin(i*math.pi/3)) for i in range(6)],1.48,1.9,m,.03,3); return group(old,loc,rot,sc)
def wood(m):
    nt=m.node_tree; n=nt.nodes; L=nt.links; no=[x for x in n if x.type=="TEX_NOISE"][0]; cr=n.new("ShaderNodeValToRGB"); E=cr.color_ramp.elements
    E[0].position=.3; E[0].color=srgb("#7d5a3a"); E[1].position=.72; E[1].color=srgb("#b8936a"); L.new(no.outputs[0],cr.inputs[0]); L.new(cr.outputs[0],n["Principled BSDF"].inputs["Base Color"])
def workshop():
    import random; random.seed(4)
    top=mat("mesa","#a9825a",.55); texture(top,(.8,14,1),.25,(.45,.65)); wood(top); wall=mat("pared","#c9c6bf",.9); rk=mat("estante","#7d8486",.5,.3); dk=mat("estante2","#565c5f",.55,.3); st=mat("ac","#c6cacd",.3,.9); lab=mat("etiq","#d9d9d4",.8)
    box((0,3.2,-.2),(26,11.5,.4),top,.05); box((0,15,5),(50,.2,24),wall,.01)
    M=[]
    for k in range(2):
        old=set(bpy.data.objects); g=bolt(st,(0,0,0),(0,0,0),1); M.append([o for o in bpy.data.objects if o not in old and o.type=="MESH"])
        for o in M[-1]: bpy.context.view_layer.objects.active=o
        g.location=(0,0,-60)
    def inst(loc,rot,sc):
        for o in M[0]:
            c=o.copy(); c.parent=None; bpy.context.collection.objects.link(c); c.location=loc; c.rotation_euler=rot; c.scale=(sc,)*3
    for x0,x1,cm in((-6.9,-1.75,rk),(1.9,7.6,dk)):
        for x in(x0,x1):
            box((x,9.0,4),(.3,.3,14),cm,.02); box((x,10.8,4),(.3,.3,14),cm,.02)
        for z in(.2,2.5,4.8,7.1):
            box(((x0+x1)/2,9.9,z),(x1-x0,2.1,.12),dk,.02); box(((x0+x1)/2,8.9,z),(x1-x0,.12,.36),rk,.02)
            for i in range(4): box((x0+.9+i*1.2,8.82,z),(.5,.03,.2),lab,.01)
            for i in range(15):
                x=x0+.4+(x1-x0-.8)*i/14
                if (int(z*10)+int(x0))%2: inst((x,9.5+random.random()*.6,z+.08),(0,0,random.random()*3),.62)
                else:
                    for q in range(2): inst((x,9.3+random.random()*.7,z+.32+q*.4),(1.3+random.random(),random.random()*3,random.random()*3),.5)
    b=bolt(st,(2.75,3.2,.36),(math.radians(90),0,math.radians(118)),.66)
def scene(w,h,samples,transp):
    s=bpy.context.scene; s.render.engine="CYCLES"; s.cycles.samples=samples; s.cycles.use_denoising=True; s.cycles.device="CPU"; s.cycles.max_bounces=5; s.render.use_persistent_data=True
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.film_transparent=transp
    s.view_settings.view_transform="Khronos PBR Neutral"
    wd=bpy.data.worlds.new("w"); s.world=wd; wd.use_nodes=True; b=wd.node_tree.nodes["Background"]; b.inputs[0].default_value=(.92,.95,1,1); b.inputs[1].default_value=.45
    def area(loc,t,size,p,c=(1,1,1)):
        l=bpy.data.lights.new("a","AREA"); l.size=size; l.energy=p; l.color=c; o=bpy.data.objects.new("a",l); bpy.context.collection.objects.link(o); o.location=loc; look_at(o,t)
    area((-4.5,-6.5,7),(0,0,2.6),3.6,780,(1,.985,.96)); area((1.5,-9,3.6),(0,0,3),4,150,(.97,.985,1)); area((5.5,-3,3.6),(0,0,2.4),4,190,(.95,.975,1)); area((3.4,4.2,6.4),(0,0,3),2.4,430); area((-4.6,3.4,5),(0,0,2.6),2.2,260)
    if transp: bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.is_shadow_catcher=True
    else: workshop(); area((0,4.5,9.5),(0,10,3.5),7,900,(1,.99,.97))
    c=bpy.data.cameras.new("c"); c.lens=80; c.sensor_fit="VERTICAL"; c.sensor_height=32; o=bpy.data.objects.new("c",c); bpy.context.collection.objects.link(o); s.camera=o; o.location=(-2.4,-17.2,3.9); look_at(o,(0,0,2.62))
    c.dof.use_dof=not transp; c.dof.focus_distance=16.4; c.dof.aperture_fstop=.35
if __name__=="__main__":
    a=sys.argv; p=a[1]; w=int(a[3]) if len(a)>3 else 480; sm=int(a[4]) if len(a)>4 else 32
    build(POSES[p]); scene(w,int(w*4/3),sm,len(a)>5 and a[5]=="1"); bpy.context.scene.render.filepath=a[2]; bpy.context.scene.render.image_settings.color_mode="RGBA"; bpy.ops.render.render(write_still=True)
