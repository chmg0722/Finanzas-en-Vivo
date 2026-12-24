"""Tornillo apretado de más (T), nuevo contra estirado (K) y llave de torque (L). Uso: python aprieta3d.py CARPETA T|K|L inicio fin paso ancho muestras"""
import pathlib
exec(open(pathlib.Path(__file__).resolve().parent/"columna3d.py").read().split("# ---- concreto")[0])
r_=sc.render; cy=sc.cycles; r_.engine="CYCLES"; ss=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x)))
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.30,.32,.35,1); w.node_tree.nodes["Background"].inputs[1].default_value=.8
def area(p,a,e,t,c=(1,1,1)):
    d=bpy.data.lights.new("l","AREA"); d.energy=e; d.shape="RECTANGLE"; d.size,d.size_y=t; d.color=c; o=bpy.data.objects.new("l",d); o.location=p; o.rotation_euler=(Vector(a)-Vector(p)).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(o)
area((-5,-6,6),(0,0,0),650,(3,4),(1,.96,.9)); area((5,-5,2),(0,0,0),380,(1.5,5),(.85,.92,1)); area((0,4,6),(0,0,0),500,(5,2)); area((0,-9,1),(0,0,0),160,(6,1.2))
cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); sc.camera=co; cam.lens=78
def mira(p,a): co.location=p; co.rotation_euler=(Vector(a)-Vector(p)).to_track_quat("-Z","Y").to_euler()
AZ=mat("chapa",(.10,.16,.25),.75,.42,.10,20,.18); AZ2=mat("chapa2",(.20,.27,.36),.75,.42,.10,20,.18); NEG=mat("mango",(.012,.012,.014),0,.55,.25,70); CROMO=mat("cromo",(.75,.77,.80),1,.16)
def tenso(n):   # zinc que se pone rojo en el cuello
    m=ZINC.copy(); m.name=n; N,L=m.node_tree.nodes,m.node_tree.links; b=N["Principled BSDF"]; at=N.new("ShaderNodeAttribute"); at.attribute_name="tension"; src=b.inputs["Base Color"].links[0].from_socket; mx=N.new("ShaderNodeMix"); mx.data_type="RGBA"; L.new(at.outputs["Fac"],mx.inputs[0]); L.new(src,mx.inputs[6]); mx.inputs[7].default_value=(1,.04,.015,1); L.new(mx.outputs[2],b.inputs["Base Color"]); b.inputs["Emission Color"].default_value=(1,.03,.01,1); k=N.new("ShaderNodeMath"); k.operation="MULTIPLY"; k.inputs[1].default_value=1.3; L.new(at.outputs["Fac"],k.inputs[0]); L.new(k.outputs[0],b.inputs["Emission Strength"]); return m
class Caña:   # cuerpo roscado que puede estirarse y hacer cuello en zc
    def __init__(s,z0,z1,r,zc,pt=.105,n=80,c=(0,0,0)):
        s.z0,s.z1,s.zc,s.r=z0,z1,zc,r; k=10; nz=int((z1-z0)/pt*k); s.B=[]; F=[]
        for j in range(nz+1):
            z=z0+(z1-z0)*j/nz
            for i in range(n):
                f=(z/pt-i/n)%1; t=abs(2*f-1); q=r*(1-.15*min(1,max(0,(t-.12)/.76))); q=min(q,r*.78+(z-z0)*1.0); s.B.append((q,2*math.pi*i/n,z))
        for j in range(nz):
            for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        F.append(tuple(range(n-1,-1,-1))); s.o=ob("cana",[(a*math.cos(b),a*math.sin(b),z) for a,b,z in s.B],F,tenso("tenso")); s.o.location=c; s.at=s.o.data.attributes.new("tension","FLOAT","POINT")
    def pon(s,cuello,largo,rojo):
        V=[];T=[]
        for a,b,z in s.B:
            g=math.exp(-((z-s.zc)/.19)**2); q=a*(1-cuello*g); d=largo*(1/(1+math.exp((z-s.zc)/.07))); V+=[q*math.cos(b),q*math.sin(b),z-d]; T.append(rojo*math.exp(-((z-s.zc)/.30)**2))
        s.o.data.vertices.foreach_set("co",V); s.at.data.foreach_set("value",T); s.o.data.update()
def cabeza(r,h,z,c=(0,0)):
    o=hexa(r,h,0,ZINC,.045); o.location=(c[0],c[1],z+h/2); a=cil(r*1.14,.05,ZINC,(c[0],c[1],z-.0),96,.012); return o,a
def llave(L_=2.0,r=.47):   # llave fija alrededor de la cabeza
    P=[]; e=.30; A=math.radians(150)
    for i in range(41): a=-A+2*A*i/40; P.append((-(r+e)*math.cos(a)*-1 if 0 else (r+e)*math.cos(a+math.pi)*-1,(r+e)*math.sin(a)))
    ext=[((r+e*.95)*math.cos(math.radians(q)),(r+e*.95)*math.sin(math.radians(q))) for q in range(24,151,6)]; ext=[(x,y) for x,y in ext]; h=math.sqrt(3)/2*r+.012
    boca=[(-.62,h),(-.10,h),(r*.52,h),(r+.03,0),(r*.52,-h),(-.10,-h),(-.62,-h)]
    out=[(L_,.0),(L_,.17),(L_-.05,.21),(1.15,.17),(.92,.24)]+ext; low=[(x,-y) for x,y in out[1:]][::-1]
    pol=out[1:]+boca+low; n=len(pol); z=.105; V=[(x,y,k) for k in(-z,z) for x,y in pol]; o=ob("llave",V,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[((i+1)%n,i,i+n,(i+1)%n+n) for i in range(n)],CROMO,False); q=o.modifiers.new("b","BEVEL"); q.width=.03; q.segments=3; q.limit_method="ANGLE"; return o
alto=round(AN*.60)
if TOMA=="T":   # va a medios cuadros (0-83): 0-22 primera vuelta, 24-46 segunda, 48-82 la de más
    mira((0,-12,3.6),(0,0,-.42)); caja((0,.95,-.31),(4.6,1.9,.58),AZ,.03); caja((0,.95,-.90),(4.6,1.9,.58),AZ2,.03)
    ca,ar_=cabeza(.42,.32,.03); nu=hexa(.42,.30,0,ZINC,.045); nu.location=(0,0,-1.36); cil(.48,.05,ZINC,(0,0,-1.215),96); b=Caña(-1.72,.05,.21,-.60); ll=llave(); ll.location=(0,0,.20)
    def pon(f):
        g=ss(f/11)+ss((f-12)/11)+ss((f-24)/16); e=ss((f-30)/11); ca.rotation_euler.z=-2*math.pi*g; ll.rotation_euler.z=math.radians(-24)-2*math.pi*g; ro=.10*ss(f/11)+.22*ss((f-12)/11)+.68*ss((f-25)/14); b.pon(.40*e,.24*e,ro)
elif TOMA=="K":   # 0-15: el de la derecha se estira
    mira((0,-12,1.2),(0,0,-.62)); X=1.18; cabeza(.42,.32,.40,(-X,0)); cabeza(.42,.32,.40,(X,0)); a=Caña(-1.45,.42,.21,-.45,c=(-X,0,0)); b=Caña(-1.45,.42,.21,-.45,c=(X,0,0)); a.pon(0,0,0)
    def pon(f): e=ss(f/15); b.pon(.42*e,.42*e,.85*e)
else:   # L: 0-13 gira la llave de torque hasta el clic
    mira((.55,-11.5,5.2),(.55,0,-.12)); caja((.55,.2,-.50),(4.9,2.3,.55),AZ,.05); cil(.50,.05,ZINC,(-1.0,0,-.20),96); G=bpy.data.objects.new("g",None); sc.collection.objects.link(G); G.location=(-1.0,0,0)
    def g(o): o.parent=G; return o
    g(cil(.40,.62,CROMO,(0,0,.13),96,.04)); g(cil(.31,.10,NEG,(0,0,.46),96,.02)); g(cil(.47,.26,CROMO,(0,0,.62),96,.06)); g(cil(.20,.05,ROJO,(0,0,.765),64,.02))
    def barra(x0,x1,r,m): o=cil(r,x1-x0,m,((x0+x1)/2,0,.62),64,min(.04,r*.3)); o.rotation_euler=(0,math.radians(90),0); return g(o)
    barra(.35,2.15,.115,CROMO); barra(2.05,2.40,.165,CROMO); barra(2.36,2.44,.185,ROJO); barra(2.42,3.45,.18,NEG); barra(3.43,3.52,.15,ROJO)
    for i in range(9): x=1.0+i*.11; o=caja((x,-.112,.66),(.016,.02,.09 if i%2 else .14),NEG,0); g(o)
    def pon(f): G.rotation_euler.z=math.radians(17-37*ss(f/12)+(1.6 if f==13 else 0))
r_.film_transparent=True; r_.resolution_x=AN; r_.resolution_y=alto; r_.image_settings.color_mode="RGBA"; r_.use_persistent_data=True; cy.samples=MU; cy.use_denoising=True; cy.max_bounces=5; cy.adaptive_threshold=.04; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=.6
for f in range(I0,I1+1,PASO): pon(f/2 if TOMA=="T" else f); r_.filepath=f"{OUT}/{TOMA}{f:03d}.png"; bpy.ops.render.render(write_still=True); print("LISTO",f,flush=True)
