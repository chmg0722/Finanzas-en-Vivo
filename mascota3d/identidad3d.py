"""Fotografías 3D del manual de identidad: emblema, tarjetas, cotización, caja, cascos y rótulo.
Uso: ARTES=carpeta python identidad3d.py ESCENA salida.png [ancho] [muestras]   (las artes salen de identidad_artes.py). Unidad: 1 = 1 cm (en el rótulo, 1 = 10 cm)."""
from fotos3d import *
from fotos3d import E_, _fuente
from personaje import MG_
ART = pathlib.Path(os.environ.get("ARTES", "artes")).resolve()
X0, Y0 = 605.5, 542; HOJA = 8.5 / 11
emb = lambda an, cx=0, cy=0: [((x - X0) * an / 1051 + cx, (Y0 - y) * an / 1051 + cy) for x, y in MG_]   # contorno del emblema con el ancho pedido

def arte(img, rug=.5, capa=0, fibra=.0, nombre="impreso", fondo_=None, tinta=1.0):   # superficie impresa; con fondo_ (color) respeta la transparencia del arte
    M = Mat(nombre); im = bpy.data.images.load(str(ART / img), check_existing=True); x = M.n("TexImage", {"Vector": M.tc.outputs["UV"]}, image=im, interpolation="Cubic"); c = x.outputs[0]
    if fondo_ is not None: c = M.mezcla(M.op("MULTIPLY", x.outputs["Alpha"], tinta), fondo_(M), c)
    M.set(color=c, rug=rug, esp=.4); M.set(normal=M.relieve(M.ruido(60, 4, .7), fibra, .004)) if fibra else None
    if capa: M.set(capa=capa, capa_rug=.08)
    return M.m
def cara(P, m, uv=((0, 0), (1, 0), (1, 1), (0, 1)), nombre="cara"): return malla(P, np.array([[0, 1, 2, 3]]), m, nombre, uv=list(uv))
def tarjeta(m_cara, m_canto, w=9.0, h=5.0, e=.045):   # cartulina de 0,45 mm con la cara impresa hacia arriba
    b = caja((0, 0, e / 2), (w, h, e), m_canto, .008, 2); f = cara([(-w / 2, -h / 2, e + .002), (w / 2, -h / 2, e + .002), (w / 2, h / 2, e + .002), (-w / 2, h / 2, e + .002)], m_cara); return grupo([b, f])
def hoja(m, w, h, alza=(0, 0), n=40):   # papel con una esquina apenas levantada; alza: (altura, qué tan cerca de la esquina)
    u = np.linspace(0, 1, n); U, V = np.meshgrid(u, u, indexing="ij"); d = np.clip((U + (1 - V)) / 2 - (1 - alza[1]), 0, 1) / max(alza[1], 1e-6); Z = alza[0] * d ** 2 + .01; P = np.stack([(U - .5) * w, (V - .5) * h, Z], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing="ij"); a = (i * n + j).ravel(); return malla(P, np.stack([a, a + n, a + n + 1, a + 1], -1), m, "hoja", 80, np.stack([U, V], -1).reshape(-1, 2))
def inserto(P, z0, z1, m, adentro, bis=.02, seg=3):   # la misma figura, metida `adentro` cm del borde
    cu = bpy.data.curves.new("ins", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = (z1 - z0) / 2 - bis; cu.bevel_depth = bis; cu.bevel_resolution = seg; cu.offset = -(bis + adentro); s = cu.splines.new("POLY"); s.points.add(len(P) - 1); s.use_cyclic_u = True
    for i, p in enumerate(P): s.points[i].co = (p[0], p[1], 0, 1)
    o = bpy.data.objects.new("ins", cu); bpy.context.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); o = bpy.data.objects.new("inserto", me); bpy.context.collection.objects.link(o); o.location = (0, 0, (z0 + z1) / 2); me.materials.clear(); me.materials.append(m)
    nz = np.empty(len(me.polygons) * 3); me.polygons.foreach_get("normal", nz); me.polygons.foreach_set("use_smooth", np.abs(nz[2::3]) < .9999); return o
def esmalte(color="#a80101", rug=.16): M = Mat("esmalte"); v = M.coord(); n = M.relieve(M.ruido(2.6, 3, .5, 0, v), .05, .05); M.set(color=lin(color), rug=rug + .12, capa=.9, capa_rug=.05, capa_normal=n, normal=n, esp=.5); return M.m
def mate(color, rug=.6, grano=.05, esc=60): M = Mat("mate"); v = M.coord(); M.set(color=lin(color), rug=rug, esp=.3, normal=M.relieve(M.ruido(esc, 3, .6, 0, v), grano, .01)); return M.m
NEU = dict(vista="Khronos PBR Neutral", look="None")

@escena
def portada_id():   # el emblema cortado en placa de acero, con la cara esmaltada en rojo
    ace = zincado(nombre="canto", c0=(.50, .51, .53), c1=(.68, .69, .71), rug=(.36, .52), rayado=.6, golpe=.06, grano=.08); P = emb(30)[::-1]; M = Mat("pared"); v = M.coord(); M.set(color=(.0085, .0095, .0115, 1), rug=.62, normal=M.relieve(M.ruido(26, 4, .7, 0, v), .16, .02), esp=.35)
    caja((0, 0, -1), (400, 400, 2), M.m, 0); extruye(P, .0, 3.2, ace, .11, 4); inserto(P, 3.16, 3.25, esmalte("#b00101", .10), .34, .03)
    ambiente("studio.exr", .07, 60, sat=.2, fondo="#000000")
    softbox((-34, 10, 15), (0, 0, 1.5), 7, 40, 34, (1, .975, .94)); softbox((10, -40, 8), (2, -4, 1.5), 44, 8, 34, (.93, .965, 1)); softbox((-6, 4, 60), (0, 0, 3), 26, 26, 3.6, (1, .98, .96)); softbox((44, 40, 34), (6, 2, 3), 9, 40, 7, solo_brillo=True)
    camara((-11, -39, 40), (1.6, 6.2, 0), 58, 32, (-2, -3, 3.2), giro=-11); return dict(exposicion=.15, razon=HOJA, **NEU)

@escena
def tarjetas():   # tarjetas de presentación con un tornillo A325 de pisapapeles
    fondo("#ac0101").visible_glossy = False; ne = negro(polvo=.10, c0=(.022, .023, .026), c1=(.040, .041, .045), desgaste=(.34, .34, .35)); f = arte("tarjeta_frente.png", .42, nombre="frente"); r = arte("tarjeta_reverso.png", .55, nombre="reverso"); cn = mate("#101114"); cb = mate("#eeeeec")
    for i in range(16): t = tarjeta(f, cn); t.location = (-1.5 + random.uniform(-.05, .05), 3.6 + random.uniform(-.05, .05), i * .048); t.rotation_euler = (0, 0, rad(-9 + random.uniform(-.9, .9)))
    b = tarjeta(r, cb); b.location = (1.15, -3.1, .01); b.rotation_euler = (0, 0, rad(-9)); b2 = tarjeta(r, cb); b2.location = (-9.6, -3.9, .01); b2.rotation_euler = (0, 0, rad(13))
    p = perno(1.9, 7.6, .254, ne, 3.5, 3.17, 1.19, A325, alto=.03, N=170); p.rotation_euler = (rad(90), rad(24), rad(74)); p.location = (4.9, 8.35, 1.62)
    sol((-.62, .42, .62), 2.05, .5, (1, .985, .97)); ambiente("studio.exr", .26, 30, sat=.2); cenital(1.5); softbox((-14, 12, 10), (3, 8, 0), 4, 12, 14, solo_brillo=True); softbox((10, 22, 9), (4, 8, 1), 14, 3, 9, solo_brillo=True)
    camara((0, -21, 46), (.1, 1.5, 0), 98, 40, (0, 1, .6)); return dict(exposicion=-.30, razon=HOJA, **NEU)

@escena
def papeleria():   # cotización sobre una tabla negra con prensa de acero
    fondo("#d9d9d7", .8); ne = negro(polvo=.10, c0=(.022, .023, .026), c1=(.040, .041, .045), desgaste=(.34, .34, .35)); z = zincado(rug=(.20, .28), rayado=.4, polvo=.05); tb = mate("#17191d", .5, .08, 30); L = []
    L.append(extruye(rrect(-11.6, -15.2, 11.6, 16.2, .9), 0, .32, tb, .05)); h = hoja(arte("cotizacion.png", .75, fibra=.05), 21.59, 27.94, (1.3, .34)); h.location = (0, -.55, .33); L.append(h)
    cr = zincado(nombre="prensa", c0=(.55, .56, .58), c1=(.66, .67, .69), rug=(.15, .21), rayado=.12, golpe=.012, grano=.01)
    def lamina_(C, w, e=.15, r=.45):   # lámina doblada: línea media (y, z), ancho w, grueso e
        C = np.array(redondea(C, r, 12)); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], -1) * e / 2; o = extruye([tuple(q) for q in np.concatenate([C + N, (C - N)[::-1]])], -w / 2, w / 2, cr, .045, 4); o.location = (0, 0, 0); return grupo([o], (0, 0, 0), (90, 0, 90))
    L += [lamina_([(12.55, .42), (12.75, .70), (14.35, .80), (14.75, 1.30)], 11.2), lamina_([(14.2, .86), (14.75, 1.02), (15.35, 1.85), (17.0, 1.98)], 6.4, .16, .6), tubo([(-5.2, 14.78, .98), (5.2, 14.78, .98)], .30, cr, 48)]
    grupo(L, (-.9, 0, 0), (0, 0, 9))
    p = perno(1.9, 7.6, .254, ne, 3.5, 3.17, 1.19, A325, alto=.03, N=170); p.rotation_euler = (rad(90), rad(24), rad(-150)); p.location = (12.6, -8.4, 1.62); t = tuerca(3.17, 1.85, .95, .254, ne); t.location = (8.6, -17.6, .93); t.rotation_euler = (0, 0, rad(12))
    sol((-.60, .45, .66), 2.2, .5, (1, .985, .965)); ambiente("sky.exr", .42, 120, sat=.1); cenital(1.0); softbox((-20, 20, 16), (0, 12, 0), 6, 18, 6, solo_brillo=True); softbox((0, 40, 20), (0, 14, 0), 30, 6, 5, solo_brillo=True)
    camara((0, -30, 62), (.3, -.6, 0), 74, 40, (0, 0, .4)); return dict(exposicion=-.25, razon=HOJA, **NEU)

@escena
def caja_envio():   # caja de despacho: logo a una tinta, cinta roja y etiqueta
    W, D, H = 26, 21, 15; kraft = "#b38c66"
    def base(M): v = M.coord(); a = M.ruido(.25, 5, .6, .3, v); g = M.ruido(9, 5, .75, 0, M.coord((1, 1, 6))); l = M.ruido(30, 2, .5, 0, M.coord((.25, 1, 1))); k = M.op("ADD", M.op("MULTIPLY", a, .5), M.op("ADD", M.op("MULTIPLY", g, .3), M.op("MULTIPLY", l, .2))); return M.mezcla(M.rampa(k, .36, .64, 0, 1), tuple(x * .86 for x in lin(kraft)[:3]) + (1,), tuple(min(1, x * 1.10) for x in lin(kraft)[:3]) + (1,))
    K = Mat("carton"); n = K.relieve(K.n("TexWave", {"Vector": K.coord(), "Scale": 1.15, "Distortion": .3}).outputs["Fac"], .035, .02, K.bisel(.05)); K.set(color=base(K), rug=.86, esp=.25, normal=K.relieve(K.ruido(24, 5, .7), .08, .01, n)); cr = lambda: arte("caja_frente.png", .82, fondo_=base, tinta=.94, nombre="caja_impresa"); g = .3
    L = [caja((0, 0, H / 2), (W, D, H), K.m, .16, 4), cara([(-W / 2 + .2, -D / 2 - .004, .1), (W / 2 - .2, -D / 2 - .004, .1), (W / 2 - .2, -D / 2 - .004, H - .1), (-W / 2 + .2, -D / 2 - .004, H - .1)], cr())]
    for s in (-1, 1): L.append(caja((0, s * (D / 4 + .02), H + g / 2 - .02), (W - .1, D / 2 - .12, g), K.m, .07, 3))
    zt = H + g - .005; cin = arte("cinta.png", .46, nombre="cinta"); a = 5.0; xs = [(-W / 2 - .045, zt - 5.4), (-W / 2 - .045, zt - .10), (-W / 2 + .06, zt + .02), (W / 2 - .06, zt + .02), (W / 2 + .045, zt - .10), (W / 2 + .045, zt - 5.4)]; P = [np.array(p) for p in xs]; Q = redondea(xs, .3, 6); Q = np.array(Q); d = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; V = [(q[0], s * a / 2, q[1]) for q in Q for s in (-1, 1)]; uv = [((t + 6) / 60, (s + 1) / 2) for t in d for s in (-1, 1)]; nn = len(Q); L.append(malla(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(nn - 1)], cin, "cinta", 80, uv))
    et = arte("etiqueta.png", .45, nombre="etiqueta"); y0, z0 = -7.4, 1.9; L.append(cara([(W / 2 + .012, y0, z0), (W / 2 + .012, y0 + 12, z0), (W / 2 + .012, y0 + 12, z0 + 7.2), (W / 2 + .012, y0, z0 + 7.2)], et))
    grupo(L, (0, 0, 0), (0, 0, -33)); ciclorama("#dcdcda", .85, 60, 26, 420, 0, .02, -120, 220)
    ne = negro(polvo=.10, c0=(.022, .023, .026), c1=(.040, .041, .045), desgaste=(.34, .34, .35)); b = esconde(perno(1.9, 7.6, .254, ne, 3.5, 3.17, 1.19, A325, alto=.03, N=150)); q = saca(b); q.rotation_euler = (rad(180), 0, rad(20)); q.location = (-7.6, -21.5, 1.19); q = saca(b); q.rotation_euler = (rad(90), rad(24), rad(-64)); q.location = (-13.6, -17.0, 1.62); t = tuerca(3.17, 1.85, .95, .254, ne); t.location = (-2.6, -23.6, .93); t.rotation_euler = (0, 0, rad(12))
    ambiente("studio.exr", .55, 60, sat=.15); softbox((-46, -34, 52), (0, 0, 7), 34, 34, 7.5, (1, .98, .95)); softbox((48, -34, 24), (6, 0, 7), 18, 34, 6.5, (.97, .985, 1)); softbox((-10, 40, 60), (0, 0, 10), 50, 20, 3)
    camara((0, -92, 40), (.6, -3.2, 7.4), 84, 32, (0, -14, 8)); return dict(exposicion=-.15, razon=HOJA, **NEU)

def casco_real(m, me, an_mg=8.6):   # casco de obra a tamaño real (cm): copa con tres nervios, ala y visera al frente (-y)
    AX, AY, AZ = 11.6, 13.8, 12.9; n, K = 288, 110; st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); a = np.linspace(0, 2 * np.pi, n, endpoint=False); ph = np.linspace(0, np.pi / 2 * .9996, K); C, S = np.cos(ph) ** .86, np.sin(ph) ** .92
    X = np.outer(np.sin(a), AX * C); Y = -np.outer(np.cos(a), AY * C); Z = np.tile(AZ * S, (n, 1)); ax = np.abs(X); fr = st(-4.0, -9.5, Y); h = .80 * (1 - st(1.6, 2.3, ax)) + .56 * (st(4.4, 5.0, ax) - st(6.5, 7.1, ax)); h = h * st(.20, .40, Z / AZ) * (1 - .80 * fr * (1 - st(.72, .95, Z / AZ))); N = np.stack([X / AX ** 2, Y / AY ** 2, Z / AZ ** 2], -1); N /= np.linalg.norm(N, axis=-1)[..., None]; V = np.stack([X, Y, Z], -1) + N * h[..., None]
    co = malla(V.reshape(-1, 3), rejilla(n, K), m, "copa", 80); pr = [(-.03, .55), (0, .22), (.05, .06), (.30, -.02), (.70, -.18), (.95, -.34), (1.0, -.46), (.985, -.62), (.93, -.66), (.86, -.58), (.30, -.34), (0, -.30), (-.03, -.28)]; W = 1.55 + 5.2 * np.clip(np.cos(a), 0, 1) ** 2.0; R = []
    for t, z in pr: r = t * W; caida = -1.35 * np.clip(np.cos(a), 0, 1) ** 2.4 * np.clip(t, 0, 1) ** 1.5; R.append(np.stack([(AX + r) * np.sin(a), -(AY + r) * np.cos(a), z + caida], -1))
    al = malla(np.stack(R, 1).reshape(-1, 3), rejilla(n, len(pr), True, True), m, "ala", 80); bpy.context.view_layer.update()
    cu = extruye(emb(an_mg)[::-1], -.02, .02, me, .004, 1); mo = cu.modifiers.new("r", "REMESH"); mo.mode = "VOXEL"; mo.voxel_size = .045; me2 = bpy.data.meshes.new_from_object(cu.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(cu); o = bpy.data.objects.new("mg", me2); bpy.context.collection.objects.link(o); me2.materials.clear(); me2.materials.append(me)
    for v in o.data.vertices: x, y, d = v.co; ok, p, nn, _ = co.ray_cast(Vector((x, -40, 6.9 + y * .92)), Vector((0, 1, 0))); v.co = p + nn * (d + .03) if ok else v.co
    for p in o.data.polygons: p.use_smooth = True
    return grupo([co, al, o])
def plastico(color, rug=.20): M = Mat("abs"); v = M.coord(); y = M.rayas(1.6, .10); M.set(color=lin(color), rug=M.op("ADD", rug, M.op("MULTIPLY", y, .10)), esp=.5, capa=.35, capa_rug=.06, normal=M.relieve(y, .03, -.004, M.relieve(M.ruido(9, 3, .5, 0, v), .018, .02))); return M.m
@escena
def cascos():   # casco blanco con emblema rojo y casco rojo con emblema blanco
    ciclorama((.012, .013, .015, 1), .38, 90, 40, 500, -1.0, .04, -160, 260); b = casco_real(plastico("#e9e9e6"), esmalte("#a80101", .2)); b.location = (3.4, -8, 0); b.rotation_euler = (0, 0, rad(-33)); r = casco_real(plastico("#a30101"), mate("#f2f2f0", .35, .0)); r.location = (-10.5, 27, 0); r.rotation_euler = (0, 0, rad(-14))
    ambiente("studio.exr", .16, 30, sat=.2, fondo="#000000"); softbox((-40, -26, 46), (0, 0, 8), 22, 30, 15, (1, .975, .945)); softbox((44, -8, 24), (0, 0, 8), 9, 40, 15, (.90, .95, 1)); softbox((-10, 60, 50), (4, 10, 8), 60, 14, 9); softbox((-50, 10, 12), (0, 0, 8), 6, 40, 10, solo_brillo=True)
    camara((0, -92, 24), (-.4, 0, 8.8), 74, 20, (0, -19, 8)); return dict(exposicion=-.05, razon=HOJA, **NEU)

def ondulada(x0, x1, z0, z1, y, m, paso=2.0, alto=.32, nombre="lamina"):   # lámina troquelada de pie, canales verticales
    q = [(0, 0), (.30, 0), (.42, 1), (.72, 1), (.84, 0)]; P = [(x0 + (i + a) * paso, y - b * alto) for i in range(int((x1 - x0) / paso)) for a, b in q]; P = redondea(P, .10, 4); V = [(p[0], p[1], z) for p in P for z in (z0, z1)]; return malla(V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(P) - 1)], m, nombre, 60)
@escena
def rotulo_():   # rótulo de 4 x 1,10 m sobre fachada de lámina negra (1 = 10 cm)
    M = Mat("fachada"); v = M.coord(); a = M.ruido(.05, 6, .6, .3, v); ch = M.ruido(.9, 6, .7, 0, M.coord((1, 1, .05))); M.set(color=M.mezcla(M.rampa(M.op("ADD", M.op("MULTIPLY", a, .5), M.op("MULTIPLY", ch, .5)), .35, .68, 0, 1), (.017, .018, .021, 1), (.034, .036, .040, 1)), rug=M.rampa(ch, .3, .7, .36, .52), esp=.45); ondulada(-70, 70, 1.2, 74, 0, M.m)
    ne = mate("#121317", .42, .04, 20); ac = mate("#8d8f92", .42, .05, 8); caja((0, -.25, 74.4), (142, 1.6, 1.0), ne, .1); w = 41; A = 32   # remate y portón
    caja((0, .3, A / 2), (w, 1.5, A), mate("#050506", .8), 0); n = 34; q = []
    for i in range(n): z = i * A / n; q += [(-.62, z + .02), (-1.02, z + .20), (-1.02, z + A / n - .22), (-.62, z + A / n - .04)]
    V = [(x, y, z) for y, z in q for x in (-w / 2, w / 2)]; malla(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(q) - 1)], ac, "porton", 40)
    for s in (-1, 1): caja((s * (w / 2 + .5), -.9, A / 2 + .4), (1.2, 1.4, A + .8), ne, .08)
    caja((0, -.9, A + .7), (w + 2.2, 1.6, 1.4), ne, .08); caja((0, -1.12, .35), (w - .4, .5, .7), ne, .06)
    y0 = -2.4; zc = 48.5; R = caja((0, y0 + .32, zc), (40, .62, 11), mate("#d9dadb", .4, .02), .05); R2 = cara([(-19.93, y0 - .001, zc - 5.43), (19.93, y0 - .001, zc - 5.43), (19.93, y0 - .001, zc + 5.43), (-19.93, y0 - .001, zc + 5.43)], arte("rotulo.png", .30, .25, nombre="rotulo"))
    for x in (-17, -6, 6, 17):
        for dz in (-3.6, 3.6): caja((x, -1.2, zc + dz), (.5, 2.2, .5), ne, .03)
    for x in (-11, 11):   # lámparas de cuello de ganso; la sombra cae en la fachada y no sobre el nombre
        B = np.array([(x, -.4, 60.6), (x, -1.4, 62.2), (x, -3.2, 63.4), (x, -5.0, 63.2), (x, -5.4, 61.6)], float); t = np.linspace(0, 1, 40); c = sum(np.outer(math.comb(4, i) * (1 - t) ** (4 - i) * t ** i, B[i]) for i in range(5)); tubo(c, .17, ne, 20); caja((x, -.45, 60.6), (1.2, .3, 1.2), ne, .1); L = torno(redondea([(.25, 1.3), (.42, 1.25), (.55, .9), (1.75, .0), (1.80, -.12), (1.70, -.10), (.5, .75), (.2, .8)], .12, 4), ne, 72); L.location = tuple(c[-1]); L.rotation_euler = (rad(-22), 0, 0); L.location.z -= 1.0
    co = concreto("#77746f", "#a3a09a", .12); caja((0, -40, -1), (300, 90, 2.0), co, .1); caja((0, -3.0, .35), (150, 6.0, .7), co, .12)
    sol((-.70, -.70, .92), 6.4, .55, (1, .955, .88)); ambiente("sky.exr", .55, 150, sat=.55, fondo="#c3d3e2")
    camara((-30, -92, 17), (-.6, 0, 17), 62, None, desplaza=(0, .455)); return dict(exposicion=-.30, razon=HOJA, **NEU)

if __name__ == "__main__":
    q, out = sys.argv[1:3]; an = int(sys.argv[3]) if len(sys.argv) > 3 else 1632; mu = int(sys.argv[4]) if len(sys.argv) > 4 else 48
    limpio(); k = E_[q]() or {}; r = k.pop("razon", None); revela(out, an, mu, **({"alto": round(an / r)} if r else {}), **k); print("LISTO", q, flush=True)
