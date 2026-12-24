"""Arandela girando (G) y comparación sin y con arandela (C). Uso: python arandela3d.py CARPETA G|C inicio fin paso ancho muestras"""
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
