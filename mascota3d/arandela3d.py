"""Arandela girando (G) y comparación sin y con arandela (C), playa (P). Uso: python arandela3d.py CARPETA G|C|P inicio fin paso ancho muestras"""
import pathlib
exec(open(pathlib.Path(__file__).resolve().parent/"columna3d.py").read().split("# ---- concreto")[0])
r_=sc.render; cy=sc.cycles; sc.render.engine="CYCLES"
def anillo(re,ri,h,m,n=96,b=.02):
    P=[(ri,-h/2+b),(ri+b,-h/2),(re-b,-h/2),(re,-h/2+b),(re,h/2-b),(re-b,h/2),(ri+b,h/2),(ri,h/2-b)]; k=len(P); V=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for i in range(n) for r,z in P]
    o=ob("arandela",V,[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)],m); q=o.modifiers.new("e","EDGE_SPLIT"); q.split_angle=math.radians(28); return o
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.30,.32,.35,1); w.node_tree.nodes["Background"].inputs[1].default_value=.8
def area(p,a,e,t,c=(1,1,1)):
    d=bpy.data.lights.new("l","AREA"); d.energy=e; d.shape="RECTANGLE"; d.size,d.size_y=t; d.color=c; o=bpy.data.objects.new("l",d); o.location=p; o.rotation_euler=(Vector(a)-Vector(p)).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(o)
area((-5,-6,6),(0,0,0),650,(3,4),(1,.96,.9)); area((5,-5,2),(0,0,0),380,(1.5,5),(.85,.92,1)); area((0,4,6),(0,0,0),500,(5,2)); area((0,-9,1),(0,0,0),160,(6,1.2))
cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); sc.camera=co
ss=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x)))
if TOMA=="G":
    a=anillo(1.55,.80,.26,ZINC,128,.045); co.location=(0,-11,0); co.rotation_euler=(math.radians(90),0,0); cam.lens=95; alto=AN
    def pon(f): u=min(1,f/22); e=1-(1-u)**3; a.rotation_mode="XYZ"; a.rotation_euler=(math.radians(62),math.radians(-10),0); a.rotation_euler.rotate_axis("X",math.radians(-360*(1-e)+6*f/30))
elif TOMA=="P":   # en la playa: el tacón se hunde, la chancleta no
    def mat(n,c,r,coat=0):
        m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r; b.inputs["Coat Weight"].default_value=coat; return m
    ARE=mat("arena",(.72,.50,.27),.95); N,L=ARE.node_tree.nodes,ARE.node_tree.links; b=N["Principled BSDF"]; tc=N.new("ShaderNodeTexCoord")
    n1=N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value=55; n1.inputs["Detail"].default_value=4; n2=N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=2.2; n2.inputs["Detail"].default_value=3
    for q in(n1,n2): L.new(tc.outputs["Object"],q.inputs["Vector"])
    rp=N.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position=.3; rp.color_ramp.elements[1].position=.7; rp.color_ramp.elements[0].color=(.36,.20,.075,1); rp.color_ramp.elements[1].color=(.66,.42,.19,1); L.new(n1.outputs[0],rp.inputs[0]); L.new(rp.outputs[0],b.inputs["Base Color"])
    b1=N.new("ShaderNodeBump"); b1.inputs["Strength"].default_value=.5; b1.inputs["Distance"].default_value=.03; L.new(n1.outputs[0],b1.inputs["Height"]); b2=N.new("ShaderNodeBump"); b2.inputs["Strength"].default_value=.8; b2.inputs["Distance"].default_value=.25; L.new(n2.outputs[0],b2.inputs["Height"]); L.new(b2.outputs[0],b1.inputs["Normal"]); L.new(b1.outputs[0],b.inputs["Normal"])
    caja((0,1.1,-.62),(5.3,2.2,1.24),ARE,.14)
    CUE=mat("cuero",(.42,.003,.005),.22,.6); FOR=mat("forro",(.70,.52,.36),.6); AZ=mat("goma",(.008,.055,.30),.55); BLA=mat("tira",(.85,.86,.88),.4)
    def liso(o):
        for p in o.data.polygons: p.use_smooth=True
        return o
    lerp=lambda P,x:next(((y0+(y1-y0)*(lambda q:q*q*(3-2*q))((x-x0)/(x1-x0))) for (x0,y0),(x1,y1) in zip(P,P[1:]) if x0<=x<=x1),P[-1][1])
    med=lambda P,x:sum(lerp(P,min(1,max(0,x+k*.02))) for k in range(-5,6))/11
    S_=[(0,.03),(.32,.03),(.80,.70),(1,.74)]; A_=[(0,.02),(.06,.13),(.28,.33),(.55,.23),(.82,.25),(.95,.19),(1,.03)]; H_=[(0,.05),(.20,.26),(.34,.22),(.55,.17),(.80,.34),(1,.44)]; O_=[(0,0),(.20,0),(.30,1),(1,1)]
    V=[];nu,nx=33,64
    for i in range(nx):
        x=i/(nx-1); s,w_,h,o_=med(S_,x),lerp(A_,x),med(H_,x),med(O_,x)
        for j in range(nu):
            u=-1+2*j/(nu-1); g=1 if u>0 else -1; a_=abs(u)
            if a_<.35: V.append((-1+2*x,w_*.9*u/.35,s))
            else:
                t=(a_-.35)/.65; yc,zc=w_*math.cos(t*math.pi/2)**.8,h*math.sin(t*math.pi/2); ya,za=w_*(1-.06*t),h*t; V.append((-1+2*x,g*(yc*(1-o_)+ya*o_)*(.9+.1*min(1,t*4)),s+zc*(1-o_)+za*o_))
    za=liso(ob("zapato",V,[(i*nu+j,i*nu+j+1,(i+1)*nu+j+1,(i+1)*nu+j) for i in range(nx-1) for j in range(nu-1)],CUE)); za.data.materials.append(FOR)
    q=za.modifiers.new("s","SOLIDIFY"); q.thickness=.035; q.offset=0; q=za.modifiers.new("b","SUBSURF"); q.render_levels=1
    n=32; V=[]
    for k in range(13):
        t=k/12; r=.045+.135*(1-t)**2.2; z=.74*(1-t)+.0; cx=.80+.06*t
        V+=[(cx+r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for i in range(n)]
    ta=liso(ob("taco",V,[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(12) for i in range(n)]+[tuple(range(12*n,13*n))],CUE)); ta.parent=za
    # montoncito de arena alrededor del tacón
    V=[(r*math.cos(2*math.pi*i/48)*(1+.10*math.sin(i*1.7)),r*math.sin(2*math.pi*i/48)*(1+.10*math.sin(i*1.7)),z) for r,z in((.06,-.05),(.13,.055),(.20,.07),(.30,.03),(.42,-.03)) for i in range(48)]; mo=liso(ob("monton",V,[(k*48+i,(k+1)*48+i,(k+1)*48+(i+1)%48,k*48+(i+1)%48) for k in range(4) for i in range(48)],ARE))
    # chancleta
    m_=72; P=[]
    for i in range(m_):
        a_=2*math.pi*i/m_; x=-math.cos(a_); y=math.sin(a_); P.append((x,(.36-.09*x-.07*math.cos(2.6*x))*math.copysign(abs(y)**.8,y)))
    def suela(z0,z1,m,e=1): return ob("suela",[(x*e,y*e,z0) for x,y in P]+[(x*e,y*e,z1) for x,y in P],[tuple(range(m_-1,-1,-1)),tuple(range(m_,2*m_))]+[(i,(i+1)%m_,m_+(i+1)%m_,m_+i) for i in range(m_)],m)
    ch=suela(0,.17,AZ); q=ch.modifiers.new("b","BEVEL"); q.width=.035; q.segments=3; q.limit_method="ANGLE"; c2=suela(.165,.185,mat("plantilla",(.04,.20,.55),.6),.93); c2.parent=ch
    for g in(1,-1):
        cu=bpy.data.curves.new("t","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.062; cu.bevel_resolution=6; sp=cu.splines.new("BEZIER"); sp.bezier_points.add(2)
        for bp,p in zip(sp.bezier_points,((-.60,0,.17),(-.30,g*.13,.46),(.24,g*.30,.06))): bp.co=p; bp.handle_left_type=bp.handle_right_type="AUTO"
        o=bpy.data.objects.new("t",cu); cu.materials.append(BLA); sc.collection.objects.link(o); o.parent=ch
    alto=round(AN*.60); co.location=(0,-12,4.2); co.rotation_euler=(Vector((0,.3,.02))-Vector(co.location)).to_track_quat("-Z","Y").to_euler(); cam.lens=78
    def pon(f):   # 0-8 cae el tacón, 9-22 se hunde, 23-31 cae la chancleta
        c=min(1,f/7)**2; h=ss((f-9)/13); za.rotation_euler=(0,math.radians(11*h),math.radians(12)); za.location=(-1.28,.95,2.6*(1-c)-.20*h)
        q=za.rotation_euler.to_matrix()@Vector((.86,0,0)); mo.location=(za.location.x+q.x,za.location.y+q.y,-.10+.10*ss((f-9)/8)); mo.hide_render=f<9
        u=f-23; d=2.6*(1-min(1,max(0,u)/5)**2)+(.10*math.sin((u-5)/3*math.pi) if 5<u<8 else 0); ch.location=(1.30,.95,d); ch.rotation_euler=(0,math.radians(-14*min(1,d/2.6)),math.radians(-16))
else:
    MAD=bpy.data.materials.new("madera"); MAD.use_nodes=True; N,L=MAD.node_tree.nodes,MAD.node_tree.links; b=N["Principled BSDF"]; b.inputs["Roughness"].default_value=.65
    tc=N.new("ShaderNodeTexCoord"); mp=N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(.35,1,3.2); L.new(tc.outputs["Object"],mp.inputs[0]); nz=N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=2.6; nz.inputs["Detail"].default_value=9; nz.inputs["Distortion"].default_value=.8; L.new(mp.outputs[0],nz.inputs["Vector"]); rp=N.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position=.32; rp.color_ramp.elements[1].position=.68; rp.color_ramp.elements[0].color=(.30,.15,.06,1); rp.color_ramp.elements[1].color=(.62,.38,.19,1); L.new(nz.outputs[0],rp.inputs[0])
    sp=N.new("ShaderNodeSeparateXYZ"); g=N.new("ShaderNodeNewGeometry"); L.new(g.outputs["Position"],sp.inputs[0])
    def ma(op,a_,b_=None):
        n=N.new("ShaderNodeMath"); n.operation=op
        for i,q in enumerate((a_,b_)):
            if q is None: continue
            if isinstance(q,(int,float)): n.inputs[i].default_value=q
            else: L.new(q,n.inputs[i])
        return n.outputs[0]
    def mancha(x0,z0,ax,az,f): dx=ma("DIVIDE",ma("SUBTRACT",sp.outputs[0],x0),ax); dz=ma("DIVIDE",ma("SUBTRACT",sp.outputs[2],z0),az); return ma("MULTIPLY",ma("EXPONENT",ma("MULTIPLY",ma("ADD",ma("MULTIPLY",dx,dx),ma("MULTIPLY",dz,dz)),-1.0)),f)
    fz=N.new("ShaderNodeValue"); tot=ma("MULTIPLY",ma("ADD",mancha(-1.32,-.22,.40,.62,1.0),mancha(1.32,0,.85,.30,.42)),fz.outputs[0]); mx=N.new("ShaderNodeMix"); mx.data_type="RGBA"; L.new(tot,mx.inputs[0]); L.new(rp.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.95,.03,.015,1); L.new(mx.outputs[2],b.inputs["Base Color"]); L.new(mx.outputs[2],b.inputs["Emission Color"]); L.new(ma("MULTIPLY",tot,.9),b.inputs["Emission Strength"])
    caja((0,1.1,-.95),(5.3,2.2,1.9),MAD,.03)
    for x in(-1.32,1.32): rosca(-2.05,.86,(x,0,0),ZINC)
    t1,t2=hexa(.31,.26,0,ZINC),hexa(.31,.26,0,ZINC); a2=anillo(.66,.16,.07,ZINC); alto=round(AN*.60)
    co.location=(0,-12,3.0); co.rotation_euler=(Vector((0,0,-.42))-Vector(co.location)).to_track_quat("-Z","Y").to_euler(); cam.lens=78
    def pon(f):
        baja=ss(f/11); h=ss((f-13)/22); t1.location=(-1.32,0,.13+.42*(1-baja)-.27*h); t1.rotation_euler.z=.26-(1-baja)*5-h*2.2; a2.location=(1.32,0,.035+.25*(1-baja)); t2.location=(1.32,0,.20+.42*(1-baja)); t2.rotation_euler.z=.26-(1-baja)*5-h*.25; fz.outputs[0].default_value=h
r_.film_transparent=True; r_.resolution_x=AN; r_.resolution_y=alto; r_.image_settings.color_mode="RGBA"; r_.use_persistent_data=True; cy.samples=MU; cy.use_denoising=True; cy.max_bounces=5; cy.adaptive_threshold=.04; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=.6
for f in range(I0,I1+1,PASO): pon(f); r_.filepath=f"{OUT}/{TOMA}{f:03d}.png"; bpy.ops.render.render(write_still=True); print("LISTO",f,flush=True)
