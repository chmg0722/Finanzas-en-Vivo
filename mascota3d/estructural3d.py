"""Unión de viga y columna (U), edificio que se arma (E) y tina de zinc (Z). Uso: python estructural3d.py CARPETA U|E|Z inicio fin paso ancho muestras"""
import pathlib
exec(open(pathlib.Path(__file__).resolve().parent/"aprieta3d.py").read().split("class Caña")[0])
sale=lambda x:1-(1-min(1,max(0,x)))**3; VIG=mat("viga",(.10,.16,.25),.55,.42,.08,20,.15); COLU=mat("columna",(.20,.27,.36),.55,.42,.08,20,.15); PAV=mat("pavon",(.022,.023,.026),.55,.34,.05,40,.10); alto=round(AN*.60); G=lambda n:(lambda e:(sc.collection.objects.link(e),e)[1])(bpy.data.objects.new(n,None))
def grupo(n,L):
    e=G(n)
    for o in L: o.parent=e
    return e
def perfil(L,h,b,t,m,eje):   # perfil I centrado, a lo largo de x, y o z
    P={"x":[((0,0,0),(L,t,h-2*t)),((0,0,(h-t)/2),(L,b,t)),((0,0,-(h-t)/2),(L,b,t))],"y":[((0,0,0),(t,L,h-2*t)),((0,0,(h-t)/2),(b,L,t)),((0,0,-(h-t)/2),(b,L,t))],"z":[((0,0,0),(h-2*t,t,L)),(((h-t)/2,0,0),(t,b,L)),((-(h-t)/2,0,0),(t,b,L))]}[eje]; return [caja(c,s,m,.008) for c,s in P]
def tornillo(r,l):   # acostado: cabeza a la derecha, punta hacia la izquierda
    c=hexa(r*1.95,r*1.3,0,PAV,r*.14); c.location=(0,0,r*.85); a=cil(r*2.25,r*.35,PAV,(0,0,r*.02),48,.006); v=cil(r,l,PAV,(0,0,-l/2),40,.01); e=grupo("t",[c,a,v]); e.rotation_mode="ZYX"; e.rotation_euler=(0,math.radians(90),0); return e
if TOMA=="U":   # 0-13 llega la viga, 14-27 entran los tornillos, 28-35 se aprietan
    mira((5.4,-10.2,2.9),(.05,0,0)); cam.lens=70; cc=perfil(4.4,1.3,1.6,.13,COLU,"z")
    for o in cc: o.location.x-=1.42
    vi=grupo("viga",perfil(3.6,1.35,1.05,.11,VIG,"x")+[caja((-1.86,0,0),(.13,1.5,2.0),VIG,.012)]); T_=[];U_=[]
    for z in(.40,0,-.40,.86,-.86):
        for y in(-.50,.50):
            b=tornillo(.085,.62); T_.append((b,y,z)); n=hexa(.166,.12,0,PAV,.012); n.rotation_euler=(0,math.radians(90),0); U_.append((n,y,z))
    def pon(f):
        x=3.2*(1-sale(f/12)); vi.location=(1.29+x,0,0)
        for i,((b,y,z),(n,_,_)) in enumerate(zip(T_,U_)):
            q=sale((f-14-(i//2)*1.6)/6); g=ss((f-27)/8); b.location=(-.505+2.6*(1-q),y,z); b.hide_viewport=False; n.location=(-.97-1.2*(1-q),y,z)
            for o in b.children: o.hide_render=f<14+(i//2)*1.6
            n.hide_render=f<14+(i//2)*1.6; b.rotation_euler=(0,math.radians(90),math.radians(-150*g))
elif TOMA=="E":   # 0-40 se arma el edificio
    alto=round(AN*.92); mira((6.2,-11.5,6.0),(0,.9,1.62)); cam.lens=66; caja((0,.95,-.10),(5.0,3.0,.20),CONC,.03); X=(-1.9,0,1.9); Y=(0,1.9); P=[]
    for i,x in enumerate(X):
        for j,y in enumerate(Y): e=grupo("c",perfil(3.7,.24,.22,.035,COLU,"z")); P.append((e,(x,y,1.85),i*1.3+j*.8))
    for k,z in enumerate((1.25,2.45,3.62)):
        t=9+k*8
        for i in(0,1):
            for j,y in enumerate(Y): e=grupo("v",perfil(1.9-.26,.24,.17,.03,VIG,"x")); P.append((e,((X[i]+X[i+1])/2,y,z),t+i*1.3+j*.9))
        for i,x in enumerate(X): e=grupo("w",perfil(1.9-.24,.24,.17,.03,VIG,"y")); P.append((e,(x,.95,z),t+2.5+i*1.1))
        for x in X:
            for y in Y:
                for s in(-1,1):
                    for d in(-.055,.055): h=hexa(.044,.06,0,PAV,.007); h.rotation_euler=(math.radians(90),0,0); g=G("p"); h.parent=g; P.append((g,(x+s*.15,y-.10,z+d),t+7+(x+2)*.4))
    def pon(f):
        for e,(x,y,z),t in P:
            q=sale((f-t)/6); e.location=(x,y-(.7*(1-q) if e.name.startswith('p') else 0),z+(0 if e.name.startswith('p') else 3.2*(1-q)))
            for o in e.children: o.hide_render=f<t
else:   # Z: 0-15 el tornillo baja a la tina de zinc
    mira((0,-11.5,5.4),(0,0,.10)); cam.lens=84
    for c,s in(((0,-1.25,-.55),(4.3,.14,1.3)),((0,1.25,-.55),(4.3,.14,1.3)),((-2.08,0,-.55),(.14,2.5,1.3)),((2.08,0,-.55),(.14,2.5,1.3))): caja(c,s,ACERO,.03)
    ZL=mat("zinc_liquido",(.80,.82,.86),1,.10,.35,1.6); q=ob("liquido",[(-2.02,-1.2,-.12),(2.02,-1.2,-.12),(2.02,1.2,-.12),(-2.02,1.2,-.12)],[(0,1,2,3)],ZL,False)
    rs=rosca(-1.5,.02,(0,0,0),PAV); rs.scale=(1.7,1.7,1); c=hexa(.46,.32,0,PAV,.045); c.location=(0,0,.16); a=cil(.50,.05,PAV,(0,0,-.01),64); w1=cil(.018,3.0,NEG,(0,0,1.8),16,.002); t=grupo("t",[rs,c,a,w1])
    def pon(f): q=ss(f/14); t.location=(0,0,1.75-1.35*q); t.rotation_euler=(math.radians(3*math.sin(f*.5)),0,.3)
r_.film_transparent=True; r_.resolution_x=AN; r_.resolution_y=alto; r_.image_settings.color_mode="RGBA"; r_.use_persistent_data=True; cy.samples=MU; cy.use_denoising=True; cy.max_bounces=5; cy.adaptive_threshold=.04; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=.6
for f in range(I0,I1+1,PASO): pon(f); r_.filepath=f"{OUT}/{TOMA}{f:03d}.png"; bpy.ops.render.render(write_still=True); print("LISTO",f,flush=True)
