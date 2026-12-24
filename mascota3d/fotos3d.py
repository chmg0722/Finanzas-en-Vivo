"""Fotografías de las imágenes de 2027. Uso: python fotos3d.py ESCENA salida.png [ancho] [muestras]"""
import sys
from estudio3d import *
from estudio3d import _fuente
random.seed(7); np.random.seed(7)
E_ = {}
def escena(f): E_[f.__name__] = f; return f
def esconde(e):   # el original de las copias no sale en la foto
    e.location = (0, 0, -500)
    for h in [e] + list(e.children): h.hide_render = True
    return e
def saca(e, *a, **k):   # copia visible de un original escondido
    c = copia(e, *a, **k)
    for h in [c] + list(c.children): h.hide_render = False
    return c
def ciclorama(color, rug=.75, y=26, r=10, ancho=160, z=0, grano=.03, frente=-60, alto=90):   # fondo infinito de estudio
    M = Mat("ciclorama"); c = lin(color) if isinstance(color, str) else color; v = M.coord(); M.set(color=c, rug=rug, normal=M.relieve(M.ruido(60, 3, .6, 0, v), grano, .01), esp=.25)
    P = [(frente, z)] + [(y - r + r * math.sin(a), z + r - r * math.cos(a)) for a in np.linspace(0, math.pi / 2, 24)] + [(y, z + alto)]; V = [(x, p[0], p[1]) for x in (-ancho / 2, ancho / 2) for p in P]; n = len(P); return malla(V, [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)], M.m, "ciclorama", 80)
A325 = [("A325", .25, 0, .035, 0), ("raya", .15, 0, .36, 90), ("raya", .15, -.312, -.18, 30), ("raya", .15, .312, -.18, -30)]   # tres rayas a 120 grados, como en ASTM F3125

# ------------------------------------------------------------ enseñar
@escena
def ocho():   # macro de la cabeza con el 8.8 forjado
    m = zincado(rayado=.5, golpe=.10, grano=.12, polvo=.25); ciclorama((.020, .021, .024, 1), .42, 60, 25, 260, 0, .05, -80)
    p = perno(2.0, 7.0, .25, m, 5.2, 3.0, 1.26, [("8.8", .36, 0, -.10, 0), ("MG", .262, 0, .236, 0)], alto=.034, N=170); apunta(p, (0, 0, 1.52), (-.30, -1, .06), -4)
    q = esconde(perno(2.0, 7.0, .25, m, 5.2, 3.0, 1.26, N=60)); c = saca(q); apunta(c, (7.4, 12.5, 1.52), (-1, .35, 0), 20); c = saca(q); apunta(c, (-5.6, 17, 1.52), (.5, 1, 0), 10)
    ambiente("studio.exr", .14, 40, fondo="#050506", sat=.4)
    softbox((-12, .2, 7.5), (0, -1, 1.6), 3.4, 6, 46, (1, .965, .93)); softbox((9, -1.0, 4.5), (0, -1, 1.4), 1.6, 9, 20, (.84, .92, 1)); softbox((-2, 15, 12), (0, 4, 1), 22, 4, 6); softbox((-16.5, -30, 6), (0, -1, 1.6), 9, 12, 1.5, (.92, .96, 1), solo_brillo=True)
    camara((-3.6, -21, 4.2), (.45, 0, 2.75), 122, 25, (-.4, -1.3, 1.6)); return dict(exposicion=.35)

@escena
def anclajes():   # tres pernos de anclaje con la punta pintada según el grado
    def punta(color, semilla):
        M = Mat("punta"); v = M.coord(); a = M.ruido(1.1, 5, .7, .2, v); b = M.ruido(17, 5, .7, 0, v); g = M.ruido(150, 2, .6, 0, v); z = M.n("SeparateXYZ", {0: v}).outputs[2]; w = M.ruido(2.6, 4, .6, 0, M.coord((1, 1, .25), loc=(semilla, 0, 0))); f = M.rampa(M.op("ADD", z, M.op("MULTIPLY", M.op("SUBTRACT", w, .5), 1.1)), 2.62, 2.70, 0, 1); des = M.op("MULTIPLY", M.borde(.05), M.rampa(b, .52, .66, 0, .9)); f = M.op("MULTIPLY", f, M.op("SUBTRACT", 1, des)); ac = M.mezcla(M.rampa(a, .35, .65, 0, 1), (.50, .52, .55, 1), (.70, .72, .75, 1)); c = lin(color); pi = M.mezcla(M.rampa(b, .3, .7, 0, 1), tuple(x * .82 for x in c[:3]) + (1,), c)
        n = M.relieve(b, .10, .03, M.bisel(.012)); n = M.relieve(g, .07, .006, n); M.set(color=M.mezcla(f, ac, pi), metal=M.op("SUBTRACT", 1, f), rug=M.mezcla(f, M.rampa(b, .3, .7, .24, .38), M.rampa(b, .3, .7, .30, .46)), normal=n, capa=M.op("MULTIPLY", f, .35), capa_rug=.15); return M.m
    for i, (c, x) in enumerate((("#0f4fb8", -3.3), ("#ffd000", 0), ("#c4070d", 3.3))):
        e = grupo(rosca(.95, .254, -16, 6, punta(c, i * 3.7), False, True, 160)); e.location = (x, 0, 0); e.rotation_euler = (0, 0, i * 2.1); punto(f"p{i}", (x, 0, 6)); punto(f"b{i}", (x, 0, 2.2))
    m = zincado(); f = esconde(grupo(rosca(.95, .254, -16, 5.4, m, False, True, 48)))
    for x, y in ((-6.5, 13), (-1.6, 16), (3.4, 14), (7.8, 18), (-10.5, 20)): saca(f, (x, y, random.uniform(-1.5, .2)), (0, 0, 40 * x))
    ambiente("warehouse.exr", .10, 200, fondo="#0a0b0d", sat=.3)
    softbox((-10, -4, 7), (0, 0, 3), 4, 14, 13, (1, .98, .95)); softbox((11, 2, 6), (0, 0, 3), 3, 16, 12, (.90, .95, 1)); softbox((0, 30, 8), (0, 0, 4), 30, 14, 1.6, (.75, .82, 1)); softbox((0, -14, 16), (0, 0, 4), 14, 5, 2.2)
    camara((0, -46, 8.0), (0, 0, 4.50), 135, 22, (0, -.9, 5)); return dict(exposicion=.2)

@escena
def rosca_gruesa_fina():   # 1/2-13 UNC contra 1/2-20 UNF, en negro sobre claro para que se lea el perfil de la rosca
    m = negro(polvo=.05, rayado=.15, golpe=.03, grano=.04, rug=(.24, .32), c0=(.026, .027, .030), c1=(.042, .043, .047), desgaste=(.12, .12, .13)); fondo("#d8d8d8", .8)
    for y, tpi, n, sg in ((1.30, 13, "unc", -1), (-.92, 20, "unf", 1)):
        p = perno(1.27, 11, 2.54 / tpi, m, 10.0, s=1.905, k=.80, N=200); apunta(p, (sg * 10.5, y, .66), (sg, 0, .0), 8 if sg < 0 else 33); a = sg * 1.35; punto(n + "_a", (a - 1.27, y - .75, .66)); punto(n + "_b", (a + 1.27, y - .75, .66)); punto(n, (a, y - .75, .66))
    ambiente("studio.exr", .95, 0, sat=.15)
    softbox((-6, 9, 13), (0, 0, 0), 9, 14, 13, (1, .985, .965)); softbox((0, 5, 16), (0, 0, 0), 26, 1.8, 16, solo_brillo=True); softbox((0, -13, 9), (0, 0, 0), 26, 1.4, 11, (.95, .97, 1), solo_brillo=True)
    camara((0, -.6, 44), (0, .45, 0), 256, 32, (0, 0, 1.0)); return dict(exposicion=.0)

@escena
def como_pedir():   # los cinco datos en una sola foto
    m = zincado(rayado=.4, golpe=.08, grano=.08); MR = [("8.8", .36, 0, -.10, 0), ("MG", .262, 0, .236, 0)]; ciclorama("#c60305", .62, 30, 12)
    p = perno(1.6, 7.6, .20, m, 5.0, 2.4, 1.0, N=170); p.location = (-1.0, 0, 1.0); p.rotation_euler = (rad(180), 0, rad(14))
    q = perno(1.6, 7.6, .20, m, 5.0, 2.4, 1.0, MR, alto=.032, N=150); apunta(q, (2.55, -1.2, 1.2), (-.34, -1, .02), -4)
    o = esconde(perno(1.6, 7.6, .20, m, 5.0, 2.4, 1.0, N=48))
    for i in range(30):
        y = 8.0 + (i // 5) * 3.3 + random.uniform(-.5, .5); x = 3.6 + .16 * y + (i % 5) * 3.1 + (1.5 if (i // 5) % 2 else 0) + random.uniform(-.3, .3); saca(o, (x, y, 1.0), (180, 0, random.uniform(0, 60)))
    punto("diametro_i", (-1.8, 0, 7.0)); punto("diametro_d", (-.2, 0, 7.0)); punto("rosca", (-.2, 0, 5.6)); punto("largo_a", (-1.8, 0, 8.6)); punto("largo_b", (-1.8, 0, 1.0)); punto("grado", (2.2, -2.2, 1.3)); punto("cantidad", (4.9, 8, 8.6)); punto("cabeza", (-2.35, 0, .5))
    ambiente("studio.exr", .40, 60, sat=.3)
    softbox((-12, -9, 13), (0, 0, 3), 7, 9, 15, (1, .98, .95)); softbox((12, -1, 7), (0, 0, 4), 2.5, 12, 14); softbox((0, 18, 20), (0, 6, 2), 24, 6, 4)
    camara((0, -33, 8.6), (.9, 0, 5.1), 85, 14, (0, -1, 3)); return dict(exposicion=.05)

# ------------------------------------------------------------ vender
@escena
def estructurales():   # empalme de viga con minio rojo y tornillos negros A325
    ro = pintura("#8d0a0a", .46, .10, polvo=.40, raspon=.12, esc=.55); ne = negro(polvo=.18, c0=(.026, .027, .030), c1=(.048, .049, .053), desgaste=(.42, .42, .43)); nw = negro(nombre="arandela_n", c0=(.045, .046, .050), c1=(.095, .096, .10))
    caja((0, 0, -1.0), (60, 90, 2.0), ro, .05); caja((0, 10, .60), (17.0, 90, 1.2), ro, .10)
    base = esconde(perno(2.2, 5.4, .254, ne, 3.8, 3.65, 1.40, A325, alto=.030)); ar = esconde(arandela(2.4, 4.45, .40, nw))
    for i in range(7):
        for x in (-4.1, 4.1):
            y = -7.4 + i * 7.4; g = (-24 if x > 0 else 14) if i < 2 else random.uniform(-34, 10); saca(base, (x + random.uniform(-.03, .03), y, 1.2 + .40 + .11), (0, 0, g)); saca(ar, (x, y, 1.2), (0, 0, random.uniform(0, 90)))
    ambiente("warehouse.exr", .30, 110, fondo="#000000", sat=.3)
    softbox((-20, -4, 15), (0, 0, 1), 12, 20, 9, (1, .97, .93)); softbox((14, 30, 18), (0, 6, 1), 28, 8, 6, (.90, .95, 1)); softbox((20, -14, 8), (4, -7, 2), 5, 10, 4)
    camara((11.5, -29.0, 17.5), (1.9, 1.6, 0), 88, 16, (4.1, -7.4, 2.9)); return dict(exposicion=.35)

@escena
def varilla():   # un metro cuya cinta es una varilla roscada
    ciclorama("#f0f0f0", .80, 34, 14, 200); hu = Mat("hule"); hu.set(color=(.016, .016, .018, 1), rug=.62, normal=hu.relieve(hu.ruido(95, 3, .6), .22, .01, hu.bisel(.05)), esp=.35); rj = pintura("#b30608", .30, .05, capa=.25, polvo=.10, raspon=.08, esc=1.2, nombre="plastico"); m = zincado(rayado=.35); bl = Mat("blanco"); bl.set(color=lin("#f4f4f4"), rug=.35)
    f = lambda P: [(x, y) for x, y in P]; cu = redondea([(-3.7, 0), (3.9, 0), (3.9, 2.4), (2.5, 5.6), (.6, 6.9), (-2.4, 6.9), (-3.7, 5.2)], 1.5, 12, True); cu = [tuple(p) for p in cu]
    g = [extruye(cu, -1.75, 1.75, hu.m, .42, 6), extruye(circulo(-.25, 3.45, 2.75, 128), -1.98, 1.98, rj, .16, 5), extruye(circulo(-.25, 3.45, 2.98, 128), -1.86, 1.86, hu.m, .10, 4), extruye(rrect(2.6, .10, 4.55, 1.75, .30), -.95, .95, hu.m, .16, 5)]
    b = extruye(rrect(-1.05, -.42, 1.05, .42, .30), -.62, .62, rj, .14, 5); b.location = (2.55, 6.02, 0); b.rotation_euler = (0, 0, rad(-42)); g.append(b)
    for i in range(5): r = caja((-3.62 + i * .02, 2.0 + i * .62, 0), (.30, .26, 2.6), hu.m, .10); g.append(r)
    k = .00335; from personaje import MG_; e = extruye([((x - 605) * k - .25, (530 - y) * k + 3.45) for x, y in MG_][::-1], 1.95, 2.06, bl.m, .02, 2); g.append(e)
    c = grupo(g); v = grupo(rosca(.62, .25, 0, 24, m, True, True, 150)); v.rotation_euler = (0, rad(90), 0); v.location = (4.2, .92, 0); t = tuerca(1.9, 1.0, .62, .25, m); t.rotation_euler = (0, rad(90), rad(0)); t.location = (12.2, .92, 0)
    e = grupo([c, v, t]); e.rotation_euler = (rad(90), 0, rad(-36)); e.location = (-3.6, 4.6, 0)
    ambiente("studio.exr", .50, 30, sat=.2)
    softbox((-15, -3, 16), (0, 2, 2), 5, 8, 34, (1, .985, .96)); softbox((14, 2, 7), (2, 0, 2), 1.8, 16, 14, (.95, .97, 1)); softbox((0, 26, 24), (0, 6, 2), 26, 7, 3)
    camara((-9.5, -33, 14.5), (.15, 0, 4.35), 74, 20, (-2.6, 1.8, 3.2)); return dict(exposicion=.05)

@escena
def fabricacion():   # espuma de taller: el hueco rojo es la pieza que falta
    es = Mat("espuma"); v = es.coord(); es.set(color=es.mezcla(es.rampa(es.ruido(60, 3, .7, 0, v), .3, .7, 0, 1), (.012, .012, .013, 1), (.028, .028, .030, 1)), rug=.86, normal=es.relieve(es.ruido(75, 4, .75, 0, v), .55, .03), esp=.3, sheen=.35, sheen_rug=.5); ro = Mat("espuma_roja"); ro.set(color=lin("#d00408"), rug=.80, normal=ro.relieve(ro.ruido(75, 4, .75), .45, .03), esp=.25, sheen=.2)
    m = zincado(polvo=.05, rug=(.22, .30), golpe=.03, grano=.03); ac = metal("acero", (.30, .31, .33), (.42, .43, .45), (.30, .42), 1, .03, .4, .05, .06); H = []; Z = 1.7
    J = [(0, y) for y in np.linspace(11.2, 2.2, 40)] + [(2.0 + 2.0 * math.cos(a), 2.2 + 2.0 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 44)[1:]] + [(4.0, y) for y in np.linspace(2.2, 3.9, 10)[1:]]; H.append(_borde([(x - 2.05, y - 7.4) for x, y in J], .95))   # la J que falta
    def recto(x, y, L, d): p = grupo(rosca(d / 2, d * .125, 0, L, m, True, True, 140)); p.rotation_euler = (rad(90), 0, 0); p.location = (x, y + L / 2, Z - .15); H.append(rrect(x - d / 2 - .18, y - L / 2 - .25, x + d / 2 + .18, y + L / 2 + .25, .35))
    recto(-8.0, -1.6, 12.6, 1.27); recto(4.9, -.4, 10.0, 1.6)
    q = perno(1.6, 6.0, .20, m, 4.0, 2.4, 1.0, N=140); q.rotation_euler = (rad(-90), 0, 0); q.location = (-5.0, -1.6, Z - .15); H.append([(-6.0, -7.55), (-5.65, -7.9), (-4.35, -7.9), (-4.0, -7.55), (-4.0, -1.86), (-3.62, -1.86), (-3.62, -.42), (-6.38, -.42), (-6.38, -1.86), (-6.0, -1.86)])
    tu = esconde(tuerca(2.4, 1.3, .8, .2, m)); saca(tu, (-5.0, 2.35, Z - .35), (0, 0, 17)); H.append(circulo(-5.0, 2.35, 1.60)); arandela(1.75, 3.4, .32, m, Z - .1).location = (8.3, 2.5, 0); H.append(circulo(8.3, 2.5, 1.88)); saca(tu, (8.3, -1.4, Z - .35), (0, 0, 40)); H.append(circulo(8.3, -1.4, 1.60))
    pl = extruye(rrect(6.75, -7.6, 10.15, -4.2, .15), 0, .9, ac, .04, 2, [circulo(x, y, .34) for x in (7.45, 9.45) for y in (-6.9, -4.9)]); pl.location.z += Z - .65; H.append(rrect(6.55, -7.8, 10.35, -4.0, .3))
    extruye(rrect(-40, -40, 40, 40, 1), 0, Z, es.m, .07, 3, H); caja((0, 0, -.4), (80, 80, 1.0), ro.m, 0)
    ambiente("warehouse.exr", .16, 60, fondo="#000000", sat=.3)
    softbox((-15, 5, 15), (0, 0, 1), 9, 12, 15, (1, .98, .95)); softbox((14, 12, 12), (0, 0, 1), 10, 6, 9, (.92, .96, 1)); softbox((0, -18, 20), (0, 0, 1), 12, 6, 3.5); foco((-2, -1, 26), (-1.0, -2.0, 0), 5200, 1.2, 26, .8, (1, .96, .94))
    camara((1.0, -15, 40), (1.05, 2.1, .8), 66, 22, (0, -1, 1.2)); return dict(exposicion=.45)

def _borde(pts, r, n=16):   # contorno de una línea gruesa con puntas redondas (puntos parejos)
    P = np.array(pts, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); A = P + N * r; B = P - N * r; fin = lambda c, d: [tuple(c + r * np.array([math.cos(a), math.sin(a)])) for a in np.linspace(d + math.pi / 2, d - math.pi / 2, n)[1:-1]]
    return [tuple(q) for q in A] + fin(P[-1], math.atan2(T[-1][1], T[-1][0])) + [tuple(q) for q in B[::-1]] + fin(P[0], math.atan2(-T[0][1], -T[0][0]))

@escena
def institucional():   # la sombra del tornillo es un edificio en construcción
    from PIL import Image, ImageDraw
    U = 100; X0, X1, Z1 = -8, 12, 20; im = Image.new("L", ((X1 - X0) * U, Z1 * U), 0); d = ImageDraw.Draw(im); q = lambda x, z: ((x - X0) * U, (Z1 - z) * U); R = lambda x0, z0, x1, z1: d.rectangle((*q(x0, z1), *q(x1, z0)), fill=255); Ln = lambda a, b, w: d.line((*q(*a), *q(*b)), fill=255, width=int(w * U))
    dy, dx, dz = 7.0, .52, .44; b0 = dz * dy; bx = -1.7; cx = bx + 1.3; w = 5.4; h = 1.12; N = 6   # b0: lo que cae en el piso
    d.polygon([q(bx - .95, -.02), q(bx + .95, -.02), q(cx + w / 2, b0), q(cx - w / 2, b0)], fill=255)
    for i in range(N + 1): R(cx - w / 2 - .14, b0 + i * h - .10, cx + w / 2 + .14, b0 + i * h + .10)
    for j in range(6): R(cx - w / 2 + j * w / 5 - .10, b0, cx - w / 2 + j * w / 5 + .10, b0 + N * h)
    R(cx - w / 2 + 2 * w / 5, b0, cx - w / 2 + 3 * w / 5, b0 + N * h + .75); R(cx - w / 2, b0, cx + w / 2, b0 + h)
    for i, j in ((1, 0), (1, 1), (1, 3), (2, 0), (2, 3), (2, 4), (3, 1), (4, 4)): R(cx - w / 2 + j * w / 5, b0 + i * h, cx - w / 2 + (j + 1) * w / 5, b0 + (i + 1) * h)
    for j in range(6): Ln((cx - w / 2 + j * w / 5, b0 + N * h), (cx - w / 2 + j * w / 5, b0 + N * h + .55), .09)
    mx = cx + w / 2 + 1.15; mt = b0 + N * h + 2.35
    for s in (-.24, .24): Ln((mx + s, b0 - .3), (mx + s, mt), .09)
    z = b0; k = 1
    while z < mt - .2: Ln((mx - .24 * k, z), (mx + .24 * k, z + .48), .06); z += .48; k = -k
    jz = mt; Ln((mx - 6.3, jz), (mx + 2.0, jz), .10); Ln((mx - 6.1, jz + .38), (mx + .2, jz + .38), .07); x = mx - 6.3; k = 1
    while x < mx: Ln((x, jz + (.38 if k < 0 else 0)), (x + .42, jz + (.38 if k > 0 else 0)), .055); x += .42; k = -k
    Ln((mx, jz), (mx, jz + 1.05), .14); Ln((mx, jz + 1.05), (mx - 4.6, jz + .38), .05); Ln((mx, jz + 1.05), (mx + 1.9, jz), .05); R(mx + 1.2, jz - .55, mx + 2.0, jz); R(mx - .42, jz - .62, mx + .10, jz - .02)
    Ln((mx - 4.5, jz), (mx - 4.5, jz - 1.05), .05); Ln((mx - 4.5, jz - 1.05), (mx - 5.1, jz - 1.4), .045); Ln((mx - 4.5, jz - 1.05), (mx - 3.9, jz - 1.4), .045); R(mx - 5.35, jz - 1.58, mx - 3.65, jz - 1.4)
    f = pathlib.Path(bpy.app.tempdir) / "gobo.png"; im.save(f); gobo(f, X0, X1, 0, Z1, .02)
    ciclorama("#cdcdcd", .88, dy, 1.1, 160, 0, .10); m = zincado(rayado=.35, polvo=.25, c0=(.46, .47, .49), c1=(.58, .59, .61), rug=(.24, .32)); p = perno(1.25, 3.7, .175, m, 2.6, 1.95, .80, N=160); p.location = (bx, 0, .80); p.rotation_euler = (rad(180), 0, rad(20))
    for h_ in p.children: h_.visible_shadow = False
    bpy.context.view_layer.update(); sol((-dx, -1, dz), 5.6, .22, (1, .99, .975)); ambiente("sky.exr", .22, 120, sat=.08, fondo="#dedede"); caja((bx, .05, .02), (1.7, 1.4, .02), m, 0).visible_camera = False
    softbox((-9, -8, 3), (bx, 0, 2), 1.2, 9, 5, (1, .99, .975), solo_brillo=True); softbox((7, -9, 4), (bx, 0, 2), 1.0, 9, 3.5, (.85, .92, 1), solo_brillo=True); camara((2.4, -44, 6.6), (1.15, 0, 5.75), 100, 20, (bx, -.6, 2)); return dict(exposicion=-.42, vista="Khronos PBR Neutral", look="None")

@escena
def ano_nuevo():   # 2027 de acero; las chispas del esmeril son los fuegos artificiales
    M = Mat("piso"); v = M.coord(); a = M.ruido(.35, 6, .6, .3, v); b = M.ruido(6, 6, .7, 0, v); M.set(color=M.mezcla(M.rampa(b, .3, .7, 0, 1), (.012, .012, .013, 1), (.040, .039, .038, 1)), rug=M.rampa(a, .40, .58, .10, .42), normal=M.relieve(b, .22, .03, M.relieve(a, .10, .2)), esp=.6); caja((0, 0, -1), (260, 260, 2), M.m, 0)
    m = metal("acero", (.50, .51, .53), (.64, .65, .67), (.24, .34), 1, .03, .7, .05, .04, .10); fu = bpy.data.fonts.load(str(AQUI / "fuentes/Archivo-Black.ttf"))
    for ch, x in (("2", -7.35), ("2", 2.45), ("7", 7.15)):
        c = bpy.data.curves.new("d", "FONT"); c.body = ch; c.font = fu; c.size = 7.4; c.align_x = "CENTER"; c.extrude = .92; c.bevel_depth = .085; c.bevel_resolution = 4; c.offset = -.02; o = bpy.data.objects.new("d", c); bpy.context.collection.objects.link(o); o.data.materials.append(m); o.rotation_euler = (rad(90), 0, rad({"7": 7}.get(ch, 3 if x > 0 else -7))); o.location = (x, 0, .09)
    n = tuerca(5.15, 2.0, 1.55, .35, m); apunta(n, (-2.35, -.1, 2.58), (.06, -1, .0), 0); n.rotation_mode = "QUATERNION"
    from mathutils import Quaternion
    n.rotation_quaternion = Quaternion((1, 0, 0), rad(90)) @ Quaternion((0, 0, 1), rad(0)); n.rotation_quaternion = Quaternion((0, 0, 1), rad(-2)) @ n.rotation_quaternion
    chispas((1.0, 7.5, 1.2), 760, (0, -.05, 1), 50, (10, 30), 12, r=(.012, .030), tiempo=(.02, 1.25), largo=(.05, .17), f=42, semilla=4); chispas((1.0, 7.5, 1.2), 260, (0, -.35, .55), 88, (4, 13), 13, r=(.010, .024), tiempo=(.05, 1.5), largo=(.04, .12), f=30, semilla=9)
    foco((1.0, 7.6, 3.4), (0, -1, 2), 5200, .5, 170, 1, (1, .42, .12)); foco((1, 6.5, 14), (0, 0, 1), 5200, 1.6, 120, 1, (1, .50, .20))
    ambiente("night.exr", .05, 0, fondo="#030303"); softbox((-15, -14, 12), (0, 0, 2.5), 6, 10, 13, (.80, .88, 1)); softbox((15, -9, 8), (0, 0, 2.5), 3, 12, 4.5, (1, .80, .62)); softbox((0, -30, 12), (0, 0, 2.5), 34, 9, 6.0, (.90, .94, 1)); softbox((-6, -60, 9), (0, 0, 2.5), 30, 16, 1.6, (.9, .94, 1), solo_brillo=True)
    camara((-.4, -52, 5.4), (0, 0, 7.1), 82, 16, (0, -1, 3)); return dict(exposicion=.35)

def _suelta(pr, band, res, cu, S):   # acomoda piezas sin que se encimen, de la más grande a la más pequeña
    for tipo, r in pr:
        Q = np.array([band(random.random(), random.uniform(-1, 1)) for _ in range(9000)]); n = 0
        for x, y in Q:
            if n >= cu[tipo]: break
            if S:
                A = np.array(S)
                if ((A[:, 0] - x) ** 2 + (A[:, 1] - y) ** 2 < (A[:, 2] + r) ** 2).any(): continue
            S.append((x, y, r)); res.append((tipo, x, y)); n += 1

@escena
def pregunte():   # signo de pregunta armado con tornillería
    fondo("#7c0204"); K = dict(golpe=.02, grano=.02, polvo=.05, rayado=.25); Z_ = [zincado(rug=(.24, .30), c0=(.66, .68, .71), c1=(.74, .76, .79), **K), zincado(nombre="z2", c0=(.50, .52, .55), c1=(.58, .60, .63), rug=(.28, .34), **K), negro(polvo=.05, golpe=.03, rug=(.34, .42), c0=(.030, .031, .034), c1=(.045, .046, .05))]
    def pt(u, s):
        an = 228; ar = rad(an) * 3.0; tot = ar + 2.3 + .9; q = u * tot; w = 1.30 * s; a0 = 176
        if q < ar: a = rad(a0) - q / 3.0; return (3.0 + w) * math.cos(a), 3.2 + (3.0 + w) * math.sin(a)
        ex, ey = 3.0 * math.cos(rad(a0 - an)), 3.2 + 3.0 * math.sin(rad(a0 - an)); k = min(1, (q - ar) / 2.3)
        if k < 1: b0 = np.array([ex, ey]); b1 = np.array([.0, -.55]); b2 = np.array([0, -1.75]); p = (1 - k) ** 2 * b0 + 2 * k * (1 - k) * b1 + k * k * b2; g = 2 * (1 - k) * (b1 - b0) + 2 * k * (b2 - b1); g /= np.linalg.norm(g); return p[0] + g[1] * w, p[1] - g[0] * w
        return w, -1.75 - (q - ar - 2.3)
    pr = [("tg", .90), ("ag", .82), ("cab", .60), ("tm", .60), ("am", .51), ("tc", .39), ("ac", .325), ("tp", .262), ("tpp", .195), ("mini", .125)]; cu = dict(tg=7, ag=5, cab=15, tm=26, am=22, tc=70, ac=60, tp=200, tpp=360, mini=420); res, S_ = [], []; _suelta(pr, pt, res, cu, S_)
    P = dict(tg=[tuerca(1.60, .74, .5, .15, Z_[i]) for i in (0, 0, 2)], tm=[tuerca(1.06, .54, .32, .11, Z_[i]) for i in (0, 1, 2)], tc=[tuerca(.69, .34, .20, .07, Z_[i], False) for i in (0, 1)], tp=[tuerca(.46, .22, .135, .05, Z_[i], False) for i in (0, 1, 2)], tpp=[tuerca(.345, .17, .10, .05, Z_[i], False) for i in (0, 1)], mini=[grupo([arandela(.11, .24, .05, Z_[i], 0, 48)]) for i in (0, 1)], ag=[grupo([arandela(.84, 1.62, .15, Z_[i])]) for i in (0, 1)], am=[grupo([arandela(.53, 1.0, .11, Z_[i])]) for i in (0, 1, 2)], ac=[grupo([arandela(.32, .64, .08, Z_[i])]) for i in (0, 1)], cab=[perno(.6, 1.6, .10, Z_[i], 1.4, 1.0, .40, N=48) for i in (0, 1, 2)]); alt = dict(tg=.37, tm=.27, tc=.17, tp=.11, tpp=.085)
    for L in P.values(): [esconde(e) for e in L]
    for tipo, x, y in res:
        e = random.choice(P[tipo])
        if tipo == "cab": c = saca(e, (x, y, .40)); c.rotation_euler = (rad(180), 0, random.uniform(0, 6))
        else: saca(e, (x, y, alt.get(tipo, 0) + .005), (0, 0, random.uniform(0, 60)))
    g = tuerca(2.75, 1.25, .88, .22, Z_[0], ro=.08); g.location = (0, -5.05, .63); g.rotation_euler = (0, 0, rad(12))
    sol((-.62, .55, .62), 2.7, .6, (1, .97, .93)); ambiente("studio.exr", .38, 30, sat=.2); cenital(1.25); softbox((-11, 9, 10), (0, 0, 0), 5, 8, 6)
    camara((0, -.2, 60), (0, 2.75, 0), 109, 40, (0, 0, .4)); return dict(exposicion=-.05)

@escena
def mujer():   # el símbolo de la mujer con una tuerca y tres tornillos
    fondo("#7c0204").visible_glossy = False; m = zincado(rug=(.24, .29), rayado=.30, polvo=.05, golpe=.02, grano=.02, c0=(.66, .67, .71), c1=(.74, .75, .79)); t = tuerca(6.6, 2.3, 1.95, .42, m, ro=.16); t.location = (0, 3.0, 1.15); t.rotation_euler = (0, 0, rad(30))
    for L, pos, dr in ((5.2, (0, -6.0, 1.15), (0, -1, 0)), (1.95, (-3.0, -2.95, 1.15), (-1, 0, 0)), (1.95, (3.0, -2.95, 1.15), (1, 0, 0))):
        p = perno(1.45, L + .1, .20, m, L * .80, 2.2, .95, N=170); apunta(p, pos, dr, random.uniform(5, 25))
    sol((-.60, .52, .66), 2.6, .6, (1, .97, .94)); ambiente("studio.exr", .40, 30, sat=.2); cenital(1.25); softbox((-12, 9, 11), (0, 0, 0), 5, 9, 7)
    camara((0, -.2, 60), (0, 1.55, 0), 106, 40, (0, 0, 1)); return dict(exposicion=-.05)

def _plano(f, U=48, L=56):   # hoja de dibujo técnico a escala 1:1; la mitad derecha de la pieza la completa el acero
    from PIL import Image, ImageDraw
    n = int(2 * L * U); im = Image.new("RGB", (n, n), (246, 246, 246)); d = ImageDraw.Draw(im); q = lambda x, y: ((x + L) * U, (L - y) * U); T = (30, 32, 37); G = (132, 133, 136); R = (187, 1, 1)
    ln = lambda a, b, w=.055, c=T: d.line((*q(*a), *q(*b)), fill=c, width=max(2, round(w * 1.35 * U)))
    def fl(p, u): x, y = p; h, k = .56, .15; a, b = u; d.polygon([q(x, y), q(x - a * h - b * k, y - b * h + a * k), q(x - a * h + b * k, y - b * h - a * k)], fill=R)
    def cota(a, b): ln(a, b, .045, R); v = np.array(b, float) - np.array(a, float); v /= np.linalg.norm(v); fl(b, v); fl(a, -v)
    def eje(a, b):
        a, b = np.array(a, float), np.array(b, float); D = np.linalg.norm(b - a); v = (b - a) / D; s = 0
        while s < D: e = min(D, s + 1.1); ln(a + v * s, a + v * e, .032, G); ln(a + v * min(D, e + .18), a + v * min(D, e + .34), .032, G); s = e + .52
    def giro(tx, x, y, s, ang=0, w=600, c=R):
        o = Image.new("L", (int(len(tx) * s * U) + 60, int(s * 1.8 * U))); ImageDraw.Draw(o).text((o.width / 2, o.height / 2), tx, font=_fuente(int(s * U), w, 90), fill=255, anchor="mm"); o = o.rotate(ang, Image.BICUBIC, expand=True); cx, cy = q(x, y); im.paste(c, (int(cx - o.width / 2), int(cy - o.height / 2)), o)
    H = 8.0; h = 5.2
    for k in np.arange(-26, 26, .95):   # achurado fino del corte
        P_ = [(x, x + k) for x in np.linspace(-H, H, 400) if -H <= x + k <= H and x < _corte(x + k) - .10 and min(math.hypot(x + h, x + k - h), math.hypot(x + h, x + k + h)) > 1.25]
        tr = [];
        for p_ in P_:
            if tr and abs(p_[0] - tr[-1][0]) > .1: ln(tr[0], tr[-1], .022, (176, 177, 180)); tr = []
            tr.append(p_)
        if len(tr) > 2: ln(tr[0], tr[-1], .022, (176, 177, 180))
    for s in (-1, 1): ln((s * H, -H - .4), (s * H, -H - 5.2), .032); ln((s * h, -H - .4), (s * h, -H - 2.8), .032); ln((-H - .4, s * H), (-H - 5.2, s * H), .032); ln((-H - .4, s * h), (-H - 2.8, s * h), .032)
    cota((-H, -H - 4.7), (H, -H - 4.7)); giro("160", 0, -H - 3.80, 1.35); cota((-h, -H - 2.3), (h, -H - 2.3)); giro("104", 0, -H - 1.42, 1.35); cota((-H - 4.7, -H), (-H - 4.7, H)); giro("160", -H - 5.6, 0, 1.35, 90); cota((-H - 2.3, -h), (-H - 2.3, h)); giro("104", -H - 3.2, 0, 1.35, 90)
    for a in (-h, h): eje((a, -H - 1.0), (a, H + 1.4)); eje((-H - 1.4, a), (H + 1.0, a))
    ln((_corte(H), H), (-H, H), .11); ln((-H, H), (-H, -H), .11); ln((-H, -H), (_corte(-H), -H), .11)
    for y in (-h, h): d.ellipse((*q(-h - .9, y + .9), *q(-h + .9, y - .9)), outline=T, width=int(.09 * U))
    im.save(f); return f

@escena
def platinas():   # media platina en el plano, media en acero
    f = _plano(pathlib.Path(bpy.app.tempdir) / "plano.png"); L = 56; P = Mat("papel"); v = P.coord(); P.set(color=P.imagen(f, P.tc.outputs["UV"]), rug=.78, normal=P.relieve(P.ruido(1.1, 3, .5, 0, v), .10, .12, P.relieve(P.ruido(60, 4, .7, 0, v), .05, .005)), esp=.25); n = 90; g = np.linspace(-L, L, n); X, Y = np.meshgrid(g, g, indexing="ij"); V = np.stack([X, Y, .05 * np.sin(X * .21 + .6) * np.cos(Y * .17)], -1).reshape(-1, 3); malla(V, rejilla(n, n, False), P.m, "hoja", uv=np.stack([(X + L) / (2 * L), (Y + L) / (2 * L)], -1).reshape(-1, 2))
    M = Mat("acero"); v = M.coord(); a = M.ruido(.22, 6, .60, .5, v); b = M.ruido(2.4, 7, .70, .2, v); g_ = M.ruido(120, 3, .7, 0, v); y = M.rayas(16, .5, 3); k = M.rampa(M.op("ADD", M.op("MULTIPLY", a, .6), M.op("MULTIPLY", b, .4)), .34, .66, 0, 1); c = M.mezcla(k, (.200, .212, .235, 1), (.300, .308, .325, 1)); z = M.n("SeparateXYZ", {0: M.n("NewGeometry").outputs["Normal"]}).outputs[2]; canto = M.rampa(z, .5, .2, 0, 1); es = M.ruido(9, 2, .5, 0, M.coord((1.4, 1.4, .06))); c = M.mezcla(canto, c, M.mezcla(es, (.105, .108, .115, 1), (.20, .20, .205, 1))); r = M.op("ADD", M.rampa(k, 0, 1, .34, .44), M.op("MULTIPLY", y, .10)); nn = M.relieve(b, .06, .04, M.bisel(.03)); nn = M.relieve(g_, .08, .008, nn); nn = M.relieve(M.op("MULTIPLY", es, canto), .4, .04, nn); M.set(color=c, metal=.95, rug=r, normal=nn)
    H = 8.0; h = 5.2; extruye([(_corte(H), H), (_corte(-H), -H), (H, -H), (H, H)], .05, 1.25, M.m, .035, 2, [circulo(h, y, .9, 96) for y in (-h, h)])
    ambiente("studio.exr", .50, 150, sat=.25)
    softbox((-26, 18, 26), (0, 0, 0), 14, 16, 12, (1, .985, .96)); softbox((8, 34, 20), (0, 0, 0), 26, 9, 9, (.95, .97, 1)); softbox((24, -10, 16), (0, 0, 0), 6, 14, 3)
    camara((-9.3, -41, 40), (-1.1, .7, 0), 69, 14, (0, -5, 1.0)); return dict(exposicion=-.25)

@escena
def ingenieria():   # la idea (bombillo) se sostiene en un tornillo
    M = Mat("mesa"); v = M.coord(); b = M.ruido(1.4, 7, .68, .2, v); M.set(color=M.mezcla(M.rampa(b, .3, .7, 0, 1), (.018, .019, .021, 1), (.030, .031, .034, 1)), rug=M.rampa(b, .3, .7, .40, .50), normal=M.relieve(M.ruido(40, 4, .7, 0, v), .10, .01)); caja((0, 0, -1), (300, 300, 2), M.m, 0)
    m = zincado(rug=(.20, .32), rayado=.4, polvo=.1); o = [cabeza(4.0, 1.7, m, z=0)]; o[0].rotation_euler = (0, 0, rad(12)); rs = grupo(rosca(1.32, .30, 1.7, 4.75, m, False, False, 170, salida0=True, salida1=True)); torno(redondea([(1.32, 4.7), (1.36, 4.78), (1.36, 5.02), (1.27, 5.10), (1.05, 5.12)], .04), m)
    G = Mat("vidrio"); lp = G.n("LightPath"); G.set(color=(1, .985, .96, 1), rug=0, trans=1, ior=1.45, esp=.5); tr = G.n("BsdfTransparent"); mx = G.n("MixShader", {0: lp.outputs["Is Shadow Ray"]}); G.t.links.new(G.p.outputs[0], mx.inputs[1]); G.t.links.new(tr.outputs[0], mx.inputs[2]); G.t.links.new(mx.outputs[0], G.t.nodes["Material Output"].inputs[0])
    K = np.array([(1.20, 4.9), (1.21, 5.5), (1.36, 6.4), (1.80, 7.5), (2.45, 8.7), (2.93, 9.9), (3.02, 11.0), (2.72, 12.1), (2.02, 13.0), (1.05, 13.5), (.001, 13.62)]); u = np.linspace(0, len(K) - 1, 120)
    def cr(P, u): i = np.clip(u.astype(int), 0, len(P) - 2); f = (u - i)[:, None]; p0, p1, p2, p3 = P[np.maximum(i - 1, 0)], P[i], P[i + 1], P[np.minimum(i + 2, len(P) - 1)]; return .5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)
    C = cr(K, u); C[:, 0] = np.maximum(C[:, 0], .001); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; I = C - np.stack([T[:, 1], -T[:, 0]], 1) * .055; I[:, 0] = np.maximum(I[:, 0], .001); torno([tuple(x) for x in C], G.m, 160, "vidrio", 180); q = torno([tuple(x) for x in I][::-1], G.m, 160, "vidrio_i", 180)
    al = metal("alambre", (.42, .36, .28), (.55, .48, .38), (.25, .35), 1, .01, 0); torno(redondea([(.62, 5.0), (.62, 5.4), (.34, 6.3), (.30, 7.6), (.12, 7.75), (.001, 7.76)], .15), G.m, 64, "tallo", 180)
    for s in (-1, 1): tubo([(s * .10, 0, 5.2), (s * .14, 0, 7.4), (s * .55, 0, 8.2), (s * .95, 0, 8.6)], .035, al, 10)
    tubo([(0, 0, 7.7), (0, 0, 11.35)], .035, al, 10); W = []; N = 7
    for i in range(N):
        a0, a1 = 2 * math.pi * i / N, 2 * math.pi * (i + .5) / N; ab = lambda a, r, z: (r * math.cos(a), r * math.sin(a), z)
        W += [ab(a0, .95, 8.6), ab(a0, 1.02, 9.6), ab(a0 + .05, .62, 11.25), ab((a0 + a1) / 2, .56, 11.34), ab(a1, .62, 11.25), ab(a1, 1.02, 9.6), ab(a1, .95, 8.6), ab(a1 + .5 * (a1 - a0), .90, 8.5)]
    W = np.array(W); u = np.linspace(0, len(W) - 1, 700); F = Mat("filamento"); F.set(color=(0, 0, 0, 1), esp=0, emi=(1, .40, .09, 1), emi_f=58); f = tubo(cr(W, u), .034, F.m, 8); f.visible_shadow = False
    l = bpy.data.lights.new("bulbo", "POINT"); l.energy = 2600; l.color = (1, .52, .20); l.shadow_soft_size = .9; ob = bpy.data.objects.new("bulbo", l); bpy.context.collection.objects.link(ob); ob.location = (0, 0, 9.9); ob.visible_glossy = False; ob.visible_transmission = False
    ambiente("studio.exr", .035, 0, fondo="#0a0b0d", sat=.2); softbox((-12, 8, 15), (0, 0, 9), 2.2, 12, 6, (.78, .87, 1)); softbox((12, 8, 15), (0, 0, 9), 2.2, 12, 6, (.78, .87, 1)); softbox((-10, -10, 5), (0, 0, 2.5), 2.4, 7, 9, (.9, .95, 1)); softbox((9, -12, 4), (0, 0, 2.2), 1.2, 6, 7, (1, .97, .93))
    camara((-1.3, -50, 7.4), (-1.3, 0, 8.05), 93, 16, (0, -1.4, 8)); return dict(exposicion=.15)

def madera(nombre="pino", claro="#dcae74", oscuro="#a5672f", esc=1.0, eje=(0, .8, -7.0), nudo=None):
    """Madera maciza procedural: anillos de crecimiento, fibras y poros, con la veta a lo largo de x."""
    M = Mat(nombre); v = M.coord((esc,) * 3); w = M.ruido(.22, 4, .5, 0, M.coord((.16 * esc, .7 * esc, .7 * esc)), 1); d = M.n("VectorMath", {0: v, 1: M.n("VectorMath", {0: w, 1: (.0, 2.6, 2.6)}, operation="MULTIPLY").outputs[0]}, operation="ADD").outputs[0]; s = M.n("SeparateXYZ", {0: d}); y = M.op("SUBTRACT", s.outputs[1], eje[1] + 1.3); z = M.op("SUBTRACT", s.outputs[2], eje[2] + 1.3); r = M.op("SQRT", M.op("ADD", M.op("MULTIPLY", y, y), M.op("MULTIPLY", z, z))); fr = M.op("FRACT", M.op("MULTIPLY", r, 2.1)); tarde = M.op("MULTIPLY", M.rampa(fr, .25, .90, 0, 1), M.rampa(fr, .99, .92, 0, 1)); fi = M.ruido(1, 6, .72, 0, M.coord((.55 * esc, 34 * esc, 34 * esc))); po = M.rampa(M.ruido(1, 2, .5, 0, M.coord((1.6 * esc, 85 * esc, 85 * esc))), .62, .74, 0, 1); gr = M.ruido(.5, 5, .6, .2, v)
    c = M.mezcla(M.op("ADD", M.op("MULTIPLY", tarde, .62), M.rampa(fi, .35, .70, 0, .38)), claro, oscuro); c = M.mezcla(M.op("MULTIPLY", po, .35), c, (.12, .055, .02, 1)); c = M.mezcla(M.rampa(gr, .35, .7, 0, .30), c, oscuro); at = M.n("Attribute", attribute_name="dano").outputs["Fac"]; c = M.mezcla(M.op("MULTIPLY", at, .80), c, (.10, .045, .018, 1)); h = M.op("ADD", M.op("MULTIPLY", fi, .7), M.op("MULTIPLY", tarde, .5)); M.set(color=c, rug=M.rampa(fi, .3, .7, .48, .68), normal=M.relieve(po, .25, -.01, M.relieve(h, .30, .02)), esp=.35); return M.m
@escena
def arandela_():   # sin arandela la tuerca se hunde; con arandela la madera queda intacta
    m = zincado(rayado=.4, polvo=.15); w = madera(); nx, ny = 1100, 640; X, Y = np.meshgrid(np.linspace(-11, 11, nx), np.linspace(-4.6, 5.6, ny), indexing="ij"); s = 2.4; cx, cy = -3.0, .1; g = rad(14); x, y = X - cx, Y - cy; R_ = np.random.RandomState(3)
    def suave(n, ax, ay, k): z = R_.normal(0, 1, (n, n)); from math import ceil; u = np.linspace(0, n - 1.001, nx) * ax % (n - 1.001); q = np.linspace(0, n - 1.001, ny) * ay % (n - 1.001); i, j = u.astype(int), q.astype(int); a, b = (u - i)[:, None], (q - j)[None]; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); return (z[np.ix_(i, j)] * (1 - a) * (1 - b) + z[np.ix_(i + 1, j)] * a * (1 - b) + z[np.ix_(i, j + 1)] * (1 - a) * b + z[np.ix_(i + 1, j + 1)] * a * b) * k
    fib = suave(260, .10, 1.0, 1) * .6 + suave(200, .30, .9, 1) * .4; hx = np.max([x * math.cos(g + math.pi / 3 * i) + y * math.sin(g + math.pi / 3 * i) for i in range(6)], 0) - s / 2; hx2 = hx + .07 * fib + .05 * np.abs(x) * 0; ss = lambda a, b, t: np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1))
    Z = -.50 * (1 - ss(.02, .30, hx2)) + .11 * np.exp(-((hx2 - .40) / .20) ** 2) * (1 + .8 * fib) + .012 * fib; dano = np.exp(-(np.maximum(hx2, 0) / .28) ** 2) * .9
    for yy, l0, l1, a in ((.18, -7.6, 0, .055), (-.42, 0, 4.0, .05), (.85, 0, 2.7, .035), (-.75, -4.4, 0, .035)):
        c = yy + .10 * np.sin(x * 1.7 + yy * 9) + .05 * np.sin(x * 4.1); k = ss(l0, l0 * .25, x) * (x < .3) if l1 == 0 else ss(l1, l1 * .25, x) * (x > -.3); e = np.exp(-((y - c) / (a * (.35 + k))) ** 2) * k * (hx > -.1); Z -= .30 * e; dano = np.maximum(dano, e)
    r2 = np.hypot(X - 3.0, Y - .1); V = np.stack([X, Y, Z], -1).reshape(-1, 3); o = malla(V, rejilla(nx, ny, False), w, "tabla", 60); at = o.data.attributes.new("dano", "FLOAT", "POINT"); at.data.foreach_set("value", np.clip(dano, 0, 1).astype(np.float32).ravel())
    caja((0, .5, -2.06), (22, 10.2, 4.0), w, .06).location = (0, .5, -7.53); bpy.context.collection.objects[-1].scale = (1, 1, 3.75)
    for x0, sep in ((cx, -.50), (3.0, .32)):
        t = tuerca(s, 1.3, .8, .20, m); t.location = (x0, .1, sep + .65); t.rotation_euler = (0, 0, g if x0 < 0 else rad(-9)); b = grupo(rosca(.8, .20, -1.0, sep + 2.15, m, False, True, 150)); b.location = (x0, .1, 0)
    arandela(1.7, 4.6, .32, m, 0).location = (3.0, .1, .0); punto("sin", (cx, .1, 2.2)); punto("con", (3.0, .1, 2.6))
    ambiente("lobby.exr", .16, 60, fondo="#0f0e0d", sat=.4); softbox((-15, 7, 9), (0, 0, 0), 5, 8, 21, (1, .95, .87)); softbox((12, 8, 9), (0, 0, 1), 5, 8, 6, (.92, .96, 1)); softbox((0, -16, 14), (0, 0, 0), 12, 4, 3)
    camara((0, -31, 27), (0, 1.55, .6), 96, 18, (0, -1, 1)); return dict(exposicion=.1)

def fondo(color, rug=.7, z=0):   # superficie lisa vista desde arriba
    M = Mat("fondo"); v = M.coord(); c = lin(color)[:3]; M.set(color=M.mezcla(M.rampa(M.ruido(.05, 2, .5, 0, v), .3, .7, 0, 1), tuple(x * .93 for x in c) + (1,), tuple(min(1, x * 1.05) for x in c) + (1,)), rug=rug, esp=.2, normal=M.relieve(M.ruido(60, 3, .6, 0, v), .04, .01)); return caja((0, 0, z - .5), (400, 400, 1), M.m, 0)

def cenital(f=1.6, x=-14, y=16, lado=70, z=80, color=(1, 1, 1)):   # techo de luz que solo se ve en los reflejos del metal
    return softbox((x, y, z), (x * .2, y * .2, 0), lado, lado, f, color, .75, solo_brillo=True)

def perno_j(d, m, th, r, x0, y0, fin, paso, lh, espejo=1, z=0):   # perno de anclaje tipo J acostado, con la punta roscada en (x0, y0)
    """th: inclinación de la caña; r: radio del gancho; fin: x donde termina el gancho."""
    s_, c_ = math.sin(rad(th)), math.cos(rad(th)); L = (fin - x0 + 2 * r * c_) / s_; P1 = np.array([x0 + L * s_, y0 + L * c_]); n = np.array([-c_, s_]); C = P1 + r * n; u0 = np.array([s_, c_]); A = np.linspace(0, math.pi, 90); arco = [C - r * n * math.cos(a) + r * u0 * math.sin(a) for a in A]
    cola = [arco[-1] - u0 * t for t in np.linspace(0, .22 * d, 4)[1:]]; ini = np.array([x0, y0]) + u0 * (lh - .02); rec = [ini + (P1 - ini) * t for t in np.linspace(0, 1, 16)[:-1]]; pts = [(espejo * p[0], p[1], z) for p in rec + arco + cola]; rr = np.ones(len(pts)); rr[-1] = .86; rr[-2] = .97; rr[-3] = 1
    o = [tubo(pts, d / 2, m, 64, radios=rr)]; h = grupo(rosca(d / 2, paso, 0, lh, m, True, False, 190)); apunta(h, (espejo * x0, y0, z), (espejo * s_, c_, 0), 0); return o + [h]

@escena
def corazon():   # dos pernos J, uno frente al otro, forman un corazón
    fondo("#7c0204").visible_glossy = False; m = zincado(rug=(.20, .27), rayado=.35, polvo=.05, golpe=.03, grano=.02, c0=(.66, .67, .69), c1=(.75, .76, .78)); d = 1.6
    for e in (-1, 1): perno_j(d, m, 40, 3.45, .70, -7.2, 1.02, .23, 5.4, e, d / 2 + .01)
    sol((-.62, .50, .60), 2.9, .6, (1, .97, .94)); ambiente("studio.exr", .42, 30, sat=.25); cenital(1.15); softbox((-14, 8, 12), (0, 0, 0), 5, 12, 8); softbox((14, -6, 9), (0, 0, 0), 3, 14, 5)
    camara((0, -.2, 60), (0, 1.10, 0), 100, 40, (0, 0, .9)); return dict(exposicion=-.05)

def mascota(pose, tapa=None, paso=0):   # el personaje de siempre, listo para fotografiarlo en una escena real
    """tapa: función que reemplaza al casco (None = casco normal). paso: grados de la zancada. Devuelve el grupo completo."""
    import personaje as pj
    G = (pj.helmet, pj.boot, pj.tube); ult = []; pier = {}
    def tube(*a, **k): r = G[2](*a, **k); ult.append(r); return r
    def boot(sx, *a): p = ult[-1]; g = G[1](sx, *a); pier[sx] = p + [g]; return g
    pj.tube, pj.boot = tube, boot
    if tapa: pj.helmet = tapa
    try: pj.build(pose)
    finally: pj.helmet, pj.boot, pj.tube = G
    if paso:
        for sx, L in pier.items():
            e = vacio("cadera"); e.location = (0, 0, 1.32); bpy.context.view_layer.update()
            for o in L: o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted()
            e.rotation_euler = (rad(sx * paso), 0, 0)
    for o in bpy.data.objects:   # más vértices en las curvas para verlas de cerca
        if o.type == "CURVE": o.data.bevel_resolution = 10; o.data.resolution_u = 24
    return grupo([o for o in bpy.data.objects if o.parent is None])

def sombrero(red, white, dark):   # casco rojo con forma de sombrero vaquero
    import personaje as pj
    old = set(bpy.data.objects); n = 260; AX, AY, H = 1.56, 1.44, 1.42; st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    K = 90; ph = np.linspace(0, np.pi / 2 * .9995, K); R = np.cos(ph) ** .42; Z = H * np.sin(ph) ** .74; X = np.outer(np.sin(a), AX * R * (1 - .13 * Z / H)); Y = -np.outer(np.cos(a), AY * R * (1 - .10 * Z / H)); ZZ = np.tile(Z, (n, 1))
    q = st(.52, .95, ZZ / H); ZZ = ZZ - q * (.46 * np.exp(-(X / .30) ** 2) * (1 - .25 * (Y / 1.2) ** 2) - .05) + q * .12 * (-Y / 1.3) * 0 + q * .10 * (Y / 1.3) ** 2; h = st(.32, .85, ZZ / H)
    for sx in (-1, 1): d = np.exp(-(((X - sx * 1.02) / .34) ** 2 + ((Y + .88) / .42) ** 2)) * h; X -= sx * .20 * d; Y += .14 * d
    dome = malla(np.stack([X, Y, ZZ], -1).reshape(-1, 3), rejilla(n, K, inv=False), red, "copa", 180)
    pr = [(-.06, .10), (0, .035), (.10, .012), (.30, 0), (.60, 0), (.85, 0), (.97, .0), (1.0, -.02), (1.0, -.05), (.97, -.07), (.80, -.07), (.40, -.07), (0, -.07), (-.06, -.05)]; V = []
    for t, z in pr: u = np.clip(t, 0, 1); w = 1.06 - .10 * np.abs(np.sin(a)); r = t * w; lev = .74 * np.abs(np.sin(a)) ** 2.4 * u ** 1.7 - .20 * np.abs(np.cos(a)) ** 3 * u ** 1.3; V.append(np.stack([(AX + r) * np.sin(a) - np.sign(np.sin(a)) * .22 * np.abs(np.sin(a)) ** 3 * u ** 3, -(AY + r) * np.cos(a), z + lev], -1))
    malla(np.stack(V, 1).reshape(-1, 3), rejilla(n, len(pr), True, True), red, "ala", 60)
    ba = [(1.012, .05), (1.030, .06), (1.030, .30), (1.012, .31)]; malla(np.stack([np.stack([AX * k * (1 - .13 * z / H * .8) * np.sin(a), -AY * k * (1 - .10 * z / H * .8) * np.cos(a), np.full(n, z)], -1) for k, z in ba], 1).reshape(-1, 3), rejilla(n, 4), dark, "banda", 30)
    bpy.context.view_layer.update(); k = .72 / 1051; cu = bpy.data.curves.new("mg", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = .022; s = cu.splines.new("POLY"); s.points.add(len(pj.MG_) - 1); s.use_cyclic_u = True
    for i, (px, py) in enumerate(pj.MG_): s.points[i].co = ((px - 605) * k, (530 - py) * k, 0, 1)
    o = pj.add(cu, white, smooth=False); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.convert(target="MESH"); o = bpy.context.object; m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .0065; bpy.ops.object.modifier_apply(modifier="r")
    for v in o.data.vertices: x, y, d = v.co; ok, p, nn, _ = dome.ray_cast(Vector((x, -4, .70 + y * .95)), Vector((0, 1, 0))); v.co = p + nn * (d + .004) if ok else v.co
    for p in o.data.polygons: p.use_smooth = True
    return pj.group(old, (0, .02, 3.99), (rad(-5), 0, 0))

def palma(L=4.0, n=58, m=None, curva=.35, ancho=.020, caida=.30, semilla=1, largo=.40, abre=44, z0=.20):   # hoja de palma
    """Hoja con raquis curvo hacia +y y hojillas largas y finas a los lados; nace en el origen y crece hacia +z."""
    R = np.random.RandomState(semilla); t = np.linspace(0, 1, 60); P = np.stack([0 * t, curva * L * t ** 2, L * (t - .12 * abs(curva) * t ** 2)], -1); o = [tubo(P, .022 * L / 4 + .006, m, 10, radios=np.linspace(1.5, .12, 60))]; V, F = [], []; sg = 8
    for i in range(n):
        u = z0 + (.985 - z0) * i / (n - 1); j = u * 59; a = min(int(j), 58); p = P[a] + (P[a + 1] - P[a]) * (j - a); T = P[a + 1] - P[max(a - 1, 0)]; T /= np.linalg.norm(T); q0 = (u - z0) / (1 - z0); lon = L * largo * (.55 + .45 * math.sin(math.pi * min(1, .18 + q0 * .8))) * (1 - .62 * q0 ** 3) * R.uniform(.92, 1.05)
        for s in (-1, 1):
            ang = rad(abre - 30 * q0 + R.uniform(-4, 4)); lado = np.array([s, 0, 0]); d = lado * math.sin(ang) + T * math.cos(ang) + np.array([0, R.uniform(-.10, .06), 0]); d /= np.linalg.norm(d); w = np.cross(d, np.cross(T, lado)); w /= np.linalg.norm(w); nn = np.cross(d, w); b = sum(len(x) for x in V); pts = []
            for k in range(sg):
                q = k / (sg - 1); c = p + d * lon * q + np.array([0, 0, -caida * lon * q ** 2.2]); an = ancho * L / 4 * min(1, (.35 + 5 * q)) * (1 - q ** 3) + .0015; pts += [c - w * an + nn * an * .5, c, c + w * an + nn * an * .5]
            V.append(np.array(pts)); F += [(b + k * 3 + z, b + k * 3 + z + 1, b + k * 3 + z + 4, b + k * 3 + z + 3) for k in range(sg - 1) for z in (0, 1)]
    o.append(malla(np.concatenate(V), np.array(F), m, "hojillas", 180)); return grupo(o)

def hoja_mat(c0="#8f9f3a", c1="#c9c873", nombre="hoja"):
    M = Mat(nombre); v = M.coord(); g = M.ruido(1.3, 4, .6, 0, v); f = M.ruido(9, 3, .6, 0, v); c = M.mezcla(M.rampa(M.op("ADD", M.op("MULTIPLY", g, .6), M.op("MULTIPLY", f, .4)), .35, .65, 0, 1), c0, c1); M.set(color=c, rug=.42, esp=.4, sss=.0); tr = M.n("BsdfTranslucent", {"Color": c}); mx = M.n("MixShader", {0: .35}); M.t.links.new(M.p.outputs[0], mx.inputs[1]); M.t.links.new(tr.outputs[0], mx.inputs[2]); M.t.links.new(mx.outputs[0], M.t.nodes["Material Output"].inputs[0]); return M.m



def telon(A, y, x0, x1, z0, z1, f=1.0, brillo=True):   # imagen luminosa de fondo; A: arreglo (alto, ancho, 3) lineal
    h, w = A.shape[:2]; im = bpy.data.images.new("telon", w, h, float_buffer=True); im.colorspace_settings.name = "Linear Rec.709"; q = np.ones((h, w, 4), np.float32); q[..., :3] = A[::-1]; im.pixels.foreach_set(q.ravel()); im.update(); M = Mat("telon"); tx = M.n("TexImage", {"Vector": M.tc.outputs["UV"]}, image=im); M.set(color=(0, 0, 0, 1), esp=0, rug=1, emi=tx.outputs[0], emi_f=f); M.m.cycles.emission_sampling = "NONE"; o = malla([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], np.array([[0, 1, 2, 3]]), M.m, "telon", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = brillo; return o

def feria(w=1000, h=1250):   # luces de feria desenfocadas: rueda de Chicago, guirnaldas y chinamos
    R = np.random.RandomState(12); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); t = (yy / h)[..., None]; A = np.array([.007, .0065, .008]) * (1 - t) + np.array([.050, .010, .010]) * t; A = A + np.array([.20, .022, .015]) * np.exp(-((yy / h - .80) / .13) ** 2)[..., None]
    def disco(x, y, r, c, f):
        x0, x1, y0, y1 = int(max(0, x - r - 3)), int(min(w, x + r + 4)), int(max(0, y - r - 3)), int(min(h, y + r + 4))
        if x1 <= x0 or y1 <= y0: return
        d = np.hypot(xx[y0:y1, x0:x1] - x, yy[y0:y1, x0:x1] - y); k = np.clip(r - d + .8, 0, 1) * (.72 + .45 * np.clip(d / r, 0, 1) ** 5); A[y0:y1, x0:x1] += (k * f)[..., None] * np.array(c)
    AM, BL, RO = (1, .74, .48), (1, .90, .76), (1, .045, .030); AZ = VE = RO; cx, cy, r = .775 * w, .565 * h, .235 * w
    for i in range(26): a = 2 * math.pi * i / 26 + .1; disco(cx + r * math.cos(a), cy + r * math.sin(a), 12.5, (RO, BL)[i % 2], 1.5)
    for i in range(13):
        a = 2 * math.pi * i / 13 + .1
        for k in (.28, .52, .76): disco(cx + r * k * math.cos(a), cy + r * k * math.sin(a), 8.5, AM, .55)
    disco(cx, cy, 17, BL, 1.4)
    for s in (-1, 1):
        for k in np.linspace(.15, 1, 7): disco(cx + s * .15 * w * k, cy + .36 * h * k, 8, AM, .5)
    for y0, y1, fl, n, rr, f in ((-.035, .05, .030, 11, 27, .85), (.335, .30, .060, 15, 17, .50)):
        for i in range(n): u = (i + .5) / n; disco(w * (u * 1.10 - .05), h * (y0 + (y1 - y0) * u + fl * 4 * u * (1 - u)), rr * R.uniform(.93, 1.05), (BL, AM, RO, BL, AZ, AM, VE)[(i * 3) % 7], f * R.uniform(.8, 1.2))
    for _ in range(95): disco(R.uniform(0, w), h * R.normal(.79, .045), R.uniform(6, 20), (AM, BL, RO, AM, AZ, AM)[R.randint(6)], R.uniform(.12, .75))
    return A

def tabla(L, a, g, m, semilla=0, nudo=True):   # tabla rústica con cantos irregulares (largo en x, ancho en z, grueso en y)
    R = np.random.RandomState(semilla); n, k = 260, 40; x = np.linspace(-L / 2, L / 2, n); an = np.linspace(0, 2 * np.pi, k, endpoint=False); P = np.array([(math.copysign(abs(math.cos(q)) ** .22, math.cos(q)) * a / 2, math.copysign(abs(math.sin(q)) ** .22, math.sin(q)) * g / 2) for q in an]); f = lambda e, s: np.interp(x, np.linspace(-L / 2, L / 2, e), R.normal(0, s, e)); b0, b1 = f(14, .018 * a) + f(110, .008 * a), f(14, .018 * a) + f(110, .008 * a); V = np.stack([np.repeat(x[:, None], k, 1), P[None, :, 1] + f(40, .03 * g)[:, None], P[None, :, 0] + np.where(P[None, :, 0] > 0, b1[:, None], b0[:, None])], -1)
    return malla(V.reshape(-1, 3), rejilla(n, k, False, True), m, "tabla", 50)

@escena
def palmares():   # el tornillo con casco vaquero, asomado a la baranda del redondel
    import poses_trivia as pt
    e = mascota(pt.X["celebra"], sombrero); e.location = (0, .55, 0); w = madera("tabla_vieja", "#a98663", "#5f4129", 1.25, (0, .3, -5.2)); telon(feria(), 26, -11, 11, -7.2, 20.3, 1.15)
    for i, (z, g) in enumerate(((1.36, 1.15), (.02, 1.15), (-1.32, 1.15))): t = tabla(16, g, .30, w, 5 + i); t.location = (.4 * i, -1.05, z); t.rotation_euler = (0, rad((-.5, .7, -.3)[i]), 0)
    m = negro(polvo=.2); b = esconde(perno(.34, .8, .06, m, .5, .52, .2, N=48))
    for x in (-3.05, 3.05):
        caja((x, -.62, .2), (.62, .55, 3.9), w, .06)
        c = saca(b); apunta(c, (x, -1.24, 1.36), (0, -1, 0), 27)
    ambiente("night.exr", .25, 0, fondo="#050506"); softbox((-5.5, -11, 8), (0, 0, 3.4), 5, 5, 17, (1, .84, .64)); softbox((2.5, -15, 6), (0, 0, 3.4), 6, 4, 6, (1, .86, .70)); softbox((7, -7, 4), (0, 0, 3), 2.2, 6, 6, (1, .80, .64)); softbox((-6.5, 5.5, 6), (0, 0, 4), 2, 7, 26, (1, .16, .10)); softbox((6.5, 5.5, 6.5), (0, 0, 4), 2, 7, 22, (1, .95, .90)); softbox((0, 7, 11), (0, 0, 4), 9, 2, 8, (1, .74, .45))
    softbox((-2, -30, 7), (0, 0, 3.4), 16, 12, 1.5, (1, .88, .74), solo_brillo=True); camara((.0, -21.3, 3.55), (0, 0, 4.10), 98, 55, (0, -.7, 3.6)); return dict(exposicion=.30)

def lapiz(L, R, m, mad, gr, fer, gom, beta=11.5):   # lápiz hexagonal con la punta en el origen y el borrador arriba
    n = 180; a = np.linspace(0, 2 * np.pi, n, endpoint=False); P = contorno(2 * R * math.cos(rad(30)), R * .16, 6, 23); P = P[np.argsort(np.arctan2(P[:, 1], P[:, 0]) % (2 * np.pi))]; n = len(P); rh = np.hypot(P[:, 0], P[:, 1]); u = P / rh[:, None]; tb = math.tan(rad(beta)); zc = rh / tb; rg = .30 * R; an = lambda r, z: np.stack([u[:, 0] * r, u[:, 1] * r, np.broadcast_to(z, (n,))], -1)
    T = np.linspace(0, 1, 40); W = np.stack([an(rg + (rh - rg) * t, rg / tb + (zc - rg / tb) * t) for t in T], 1); o = [malla(W.reshape(-1, 3), rejilla(n, 40, inv=True), mad, "madera", 60)]; o.append(torno([(.0005, .10 * rg / tb), (.12 * rg, .13 * rg / tb), (.55 * rg, .55 * rg / tb), (rg, rg / tb)], gr, 96, "mina", 180))
    W = np.stack([an(rh * .985, zc - .002)] + [an(rh, zc + (L - zc) * t) for t in np.linspace(.004, 1, 12)], 1); o.append(malla(W.reshape(-1, 3), rejilla(n, W.shape[1], inv=True), m, "laca", 24)); r = R * 1.02; z = L - .05 * R; pf = [(r * .9, z), (r, z)]
    for i in range(3): pf += [(r, z + (.25 + i * .5) * R), (r * 1.07, z + (.32 + i * .5) * R), (r * 1.07, z + (.52 + i * .5) * R), (r, z + (.60 + i * .5) * R)]
    pf += [(r, z + 2.5 * R), (r * .94, z + 2.55 * R)]; o.append(torno(redondea(pf, .06 * R), fer, 128, "casquillo", 40)); o.append(torno(redondea([(r * .93, z + 2.3 * R), (r * .95, z + 3.9 * R), (.001, z + 4.0 * R)], .5 * R, 12), gom, 96, "borrador", 180)); return grupo(o)

def _cuadricula(f, U=60, W=34, H=24, dibujo=None):   # hoja cuadriculada con un dibujo a lápiz
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new("RGB", (W * U, H * U), (250, 250, 249)); d = ImageDraw.Draw(im); q = .284; k = int(W / q)
    for i in range(k + 1): x = int((W / 2 + (i - k // 2) * q) * U); d.line((x, 0, x, H * U), fill=(192, 193, 196), width=2)
    for i in range(int(H / q) + 1): y = int((H / 2 + (i - int(H / q) // 2) * q) * U); d.line((0, y, W * U, y), fill=(192, 193, 196), width=2)
    if dibujo: g = Image.new("L", im.size, 0); dibujo(ImageDraw.Draw(g), lambda x, y: ((x + W / 2) * U, (H / 2 - y) * U), U); R = np.random.RandomState(3); a = np.asarray(g.filter(ImageFilter.GaussianBlur(1.1)), float) * (.62 + .38 * np.asarray(Image.fromarray((R.rand(H * U // 3, W * U // 3) * 255).astype(np.uint8)).resize(im.size, Image.BILINEAR), float) / 255); im.paste((62, 62, 66), (0, 0), Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    im.save(f); return f

def pizarra(w=900, h=1125):   # pizarra negra de la clase, desenfocada
    from PIL import Image, ImageDraw, ImageFilter
    R = np.random.RandomState(8); im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im); L = dict(fill=190, width=7); F = _fuente(120, 420, 90); d.text((70, 470), "3 × 7 = 21", font=_fuente(74, 420, 90), fill=120); d.line((560, 560, 560, 440, 720, 560, 560, 560), fill=130, width=6); a = np.asarray(im.filter(ImageFilter.GaussianBlur(9)), float) / 255
    s = np.asarray(Image.fromarray((R.rand(26, 12) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(26)), float) / 255; yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]; luz = (.62 + .75 * np.exp(-(((xx - .18) / .55) ** 2 + ((yy - .30) / .55) ** 2)))[..., None]; return (np.array([.026, .027, .030]) * (.80 + .45 * s[..., None]) + a[..., None] * np.array([.45, .45, .45]) * .55) * luz

@escena
def regreso():   # el tornillo dibuja una tuerca en el cuaderno con un lápiz más alto que él
    P = dict(face="feliz", look=(.06, .0), brows=(.03, .05), L=dict(el=(-1.42, -.2, 2.2), wr=(-1.72, -.5, 2.62), dir=(-.2, -.05, 1), h="abierta"), R=dict(el=(1.45, -.12, 2.15), wr=(1.66, -.70, 2.38), dir=(0, -1, .04), palm=(-1, 0, 0), h="puno")); e = mascota(P); px, py = 1.50, -1.16
    def dib(d, q, U):
        cx, cy, r = px + .30, py - 1.62, 1.38; h = [(cx + r * math.cos(rad(60 * i + 102)), cy + r * math.sin(rad(60 * i + 102))) for i in range(7)]
        for a, b in zip(h, h[1:]): d.line((*q(*a), *q(*b)), fill=235, width=int(.062 * U)); d.ellipse((q(*a)[0] - 2, q(*a)[1] - 2, q(*a)[0] + 2, q(*a)[1] + 2), fill=235)
        for rr, an in ((.70, .055), (.78, .022)): d.ellipse((*q(cx - rr, cy + rr), *q(cx + rr, cy - rr)), outline=225, width=max(1, int(an * U)))
        d.line((*q(cx - r * 1.3, cy), *q(cx + r * 1.3, cy)), fill=95, width=1); d.line((*q(cx, cy - r * 1.3), *q(cx, cy + r * 1.3)), fill=95, width=1)
    f = _cuadricula(pathlib.Path(bpy.app.tempdir) / "hoja.png", dibujo=dib); pa = Mat("hoja"); pa.set(color=pa.imagen(f, pa.tc.outputs["UV"]), rug=.75, esp=.25, normal=pa.relieve(pa.ruido(40, 4, .7), .05, .01)); W, H = 34, 24; x0, x1, y0, y1 = -5.6, 4.9, -4.9, 6.6; nx, ny = 90, 60; gx, gy = np.linspace(x0, x1, nx), np.linspace(y0, y1, ny); X, Y = np.meshgrid(gx, gy, indexing="ij"); Z = .006 + .20 * np.exp(-(X - x0) / .5) + .10 * np.clip((X - 3.9) / 1.0, 0, 1) ** 2 * np.clip((-3.4 - Y) / 1.5, 0, 1); malla(np.stack([X, Y, Z], -1).reshape(-1, 3), rejilla(nx, ny, False), pa.m, "pagina", uv=np.stack([(X + W / 2) / W, (Y + H / 2) / H], -1).reshape(-1, 2))
    bl = Mat("cartulina"); bl.set(color=lin("#efefee"), rug=.8, esp=.2)
    for i in range(7): caja(((x0 + x1) / 2 + .02 * i, (y0 + y1) / 2 - .015 * i, -.03 - .05 * i), (x1 - x0, y1 - y0, .035), bl.m, .008)
    ta = pintura("#a30b0d", .45, .05, polvo=.1, nombre="tapa"); caja(((x0 + x1) / 2, (y0 + y1) / 2, -.44), (x1 - x0 + .25, y1 - y0 + .25, .07), ta, .02); ac = zincado(rayado=.2, polvo=0)
    for i in range(34): y = y0 + .3 + i * (y1 - y0 - .6) / 33; tubo([(x0 + .02 + .27 * math.cos(q), y + .10 * q / 6.28, -.16 + .30 * math.sin(q)) for q in np.linspace(-2.6, 3.7, 26)], .028, ac, 8)
    mesa = textura("Wood027_2K-JPG", .055, 90, brillo=1.75, sat=.85, rug=(.35, .70), caja_=.1, nombre="pupitre"); caja((0, 10, -1.0), (60, 40, 1.05), mesa, .06)
    lz = lapiz(6.15, .215, pintura("#b30608", .28, .04, capa=.5, polvo=.05, esc=2, nombre="laca"), madera("cedro", "#e3b98a", "#c08a58", 6.0, (0, 0, 9)), metal("grafito", (.05, .05, .055), (.09, .09, .10), (.35, .5), 2, .01, 0, mt=.6), metal("casquillo", (.60, .62, .60), (.72, .74, .70), (.22, .34), 2), pintura("#dcdcdc", .75, .05, polvo=.1, nombre="goma")); apunta(lz, (px, py, .0), (.035, -.035, 1), 15)
    telon(pizarra(), 30, -13, 13, -7.5, 25, 1.0, False); ambiente("lobby.exr", .30, 140, sat=.5, fondo="#0d0e10"); softbox((-9, -10, 10), (0, 0, 2.4), 8, 9, 11, (1, .965, .91)); softbox((3, -17, 9), (0, 0, 3), 7, 5, 4, (1, .98, .95)); softbox((9, -5, 6), (0, 0, 2.4), 3, 8, 4, (.90, .95, 1)); softbox((6, 9, 9), (0, 0, 3), 5, 6, 12, (1, .97, .92)); softbox((-7, 9, 8), (0, 0, 3), 3, 7, 7, (1, 1, 1))
    softbox((-3, -30, 11), (0, 0, 3), 16, 12, 1.5, (1, .985, .96), solo_brillo=True); camara((-.9, -20.5, 7.6), (.15, 0, 3.02), 84, 50, (0, -1.0, 2.6)); return dict(exposicion=.10)

def _regla(f, i, U=150, L=11.4, W=1.62):   # tramo del metro plegable, con milímetros y números
    from PIL import Image, ImageDraw
    n, h = int(L * U), int(W * U); im = Image.new("RGB", (n, h), (238, 238, 236)); d = ImageDraw.Draw(im); N = (20, 20, 22); ini = i * 10; F = _fuente(int(.50 * U), 640, 86); F2 = _fuente(int(.50 * U), 800, 86)
    for k in range(-7, 108):
        x = (.7 + k / 10) * U; lar = .62 if k % 10 == 0 else (.46 if k % 5 == 0 else .30)
        for y0, y1 in ((0, lar * .72), (W - lar * .72, W)): d.line((x, y0 * U, x, y1 * U), fill=N, width=max(3, int(.028 * U)))
    for k in range(1, 11):
        v = ini + k; x = (.7 + k) * U - .06 * U; r = v % 10 == 0; d.text((x - .30 * U, h / 2), str(v), font=F2 if r else F, fill=(187, 1, 1) if r else N, anchor="mm")
    im.save(f); return f

def viruta(m, r0, vueltas, a, sem):   # viruta de cepillo
    R = np.random.RandomState(sem); n = int(60 * vueltas); t = np.linspace(0, vueltas * 2 * np.pi, n); r = r0 * (1 + .10 * t / 6.28) * (1 + .03 * np.sin(t * 1.7 + sem)); k = 9; s = np.linspace(-.5, .5, k); an = a * (1 - .85 * np.clip((t / t[-1] - .82) / .18, 0, 1) ** 2) * (1 - .7 * np.clip((.08 - t / t[-1]) / .08, 0, 1)); y = an[:, None] * s[None] + (.35 * a * t / 6.28)[:, None] + .03 * R.normal(0, 1, n)[:, None] * (np.abs(s[None]) > .45); return malla(np.stack([(r * np.cos(t))[:, None] + 0 * y, y, (r * np.sin(t))[:, None] + 0 * y], -1).reshape(-1, 3), rejilla(n, k, False), m, "viruta", 180)

@escena
def carpinteros():   # el metro del carpintero forma una casa
    mesa = textura("Wood027_2K-JPG", .036, 90, brillo=.50, sat=.80, rug=(.36, .72), caja_=.1, nombre="banco", contraste=1.15); caja((0, 0, -.5), (80, 80, 1), mesa, 0); L, W, T = 10.0, 1.62, .30; ju = metal("remache", (.58, .59, .61), (.72, .73, .75), (.22, .36), 2); V = [(-5, -8.4), (5, -8.4), (5, 1.6), (0, 1.6 + 8.66), (-5, 1.6)]; niv = [0, 1, 0, 1, 2]
    for i in range(5):
        a, b = np.array(V[i]), np.array(V[(i + 1) % 5]); g = math.atan2(*(b - a)[::-1]); M = Mat("regla%d" % i); f = _regla(pathlib.Path(bpy.app.tempdir) / f"r{i}.png", i); v = M.n("Mapping", {"Vector": M.tc.outputs["Object"], "Location": (.7 / 11.4, .5, 0), "Scale": (1 / 11.4, 1 / W, 1)}).outputs[0]; ru = M.ruido(3, 5, .6, 0); c = M.imagen(f, v); ra = M.rayas(11, .5, i); c = M.mezcla(M.op("MULTIPLY", ra, .35), c, (.52, .515, .50, 1)); w = M.op("MULTIPLY", M.borde(.05), M.rampa(ru, .42, .6, 0, 1)); c = M.mezcla(w, c, (.42, .26, .12, 1)); M.set(color=c, rug=M.rampa(ru, .3, .7, .30, .44), normal=M.relieve(ra, .08, -.004, M.bisel(.03)), capa=.25, capa_rug=.2)
        o = extruye(rrect(-.7, -W / 2, L + .7, W / 2, .62, 14), 0, T, M.m, .035, 3); o.location = (*a, .02 + niv[i] * T + T / 2); o.rotation_euler = (0, 0, g)
    for i, (x, y) in enumerate(V): z = .02 + T * (max(niv[i], niv[i - 1]) + 1); torno(redondea([(.0001, z + .10), (.26, z + .10), (.30, z + .05), (.52, z + .045), (.56, z - .02)], .03), ju, 96, "junta").location = (x, y, 0)
    vi = madera("viruta", "#e9c48f", "#cf9a5c", 1.6, (0, .2, 3)); t_ = [n for n in vi.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0]; t_.inputs["Subsurface Weight"].default_value = .0
    for x, y, r, vu, a, g, s in ((7.9, -9.6, 1.05, 2.4, 1.7, 35, 1), (9.3, -6.6, .72, 1.9, 1.3, -40, 2), (-8.8, 6.9, .95, 2.2, 1.6, 80, 3), (-9.3, -10.8, .62, 1.6, 1.1, 10, 5)): o = viruta(vi, r, vu, a, s); o.location = (x, y, a * .62); o.rotation_euler = (rad(90 - 24), rad(12), rad(g))
    R = np.random.RandomState(4); gr = esconde(caja((0, 0, 0), (.16, .07, .03), vi, .008, 1))
    for _ in range(170): q = R.randint(3); c0 = ((8.4, -8.6), (-9.0, 6.2), (-9.2, -10.4))[q]; saca(gr, (c0[0] + R.normal(0, 1.5), c0[1] + R.normal(0, 1.7), .03), (R.uniform(-20, 20), R.uniform(-20, 20), R.uniform(0, 180)), R.uniform(.5, 1.5))
    sol((-.66, .46, .50), 2.7, 1.2, (1, .90, .76)); ambiente("workshop.exr", .55, 40, sat=.5); softbox((-14, 12, 14), (0, 0, 0), 7, 10, 8, (1, .93, .84)); softbox((14, -4, 12), (0, 0, 0), 5, 9, 2.5, (.9, .95, 1))
    camara((0, -7.0, 60), (0, 2.35, 0), 72, 40, (0, 0, .5)); return dict(exposicion=.05)

def arco(cx, z0, w, h, n=28): return [(cx - w / 2, z0), (cx + w / 2, z0)] + [(cx + w / 2 * math.cos(a), z0 + h - w / 2 + w / 2 * math.sin(a)) for a in np.linspace(0, math.pi, n)]

def muro(P, y, g, m, huecos=(), x=0, giro=0, bis=.02):   # pared de pie: contorno en (x, z), cara exterior en y
    o = extruye(P, 0, g, m, bis, 1, huecos, "muro"); o.rotation_mode = "XYZ"; o.rotation_euler = (rad(90), 0, rad(giro)); c, s = math.cos(rad(giro)), math.sin(rad(giro)); o.location = (x - s * (y + g / 2), c * (y + g / 2), 0); return o

def lamina(color, panel=.62, nombre="lamina", rug=.46, fuerza=.35):   # lámina metálica troquelada y pintada, como los templos de latón
    M = Mat(nombre); v = M.coord(); s = M.n("SeparateXYZ", {0: v}); f = lambda q: M.op("ABSOLUTE", M.op("SUBTRACT", M.op("FRACT", M.op("DIVIDE", q, panel)), .5)); d = M.op("MAXIMUM", f(s.outputs[0]), f(s.outputs[1])); h = M.op("ADD", M.rampa(d, .50, .455, 0, 1), M.op("MULTIPLY", M.rampa(d, .38, .33, 0, 1), .6)); n = M.ruido(1.2, 6, .65, .2, v); c = lin(color)[:3]; col = M.mezcla(M.rampa(n, .3, .7, 0, 1), tuple(x * .88 for x in c) + (1,), tuple(min(1, x * 1.05) for x in c) + (1,)); ch = M.ruido(1, 5, .7, 0, M.coord((2.2, .18, 1))); col = M.mezcla(M.rampa(ch, .55, .78, 0, .28), col, (.33, .27, .20, 1)); M.set(color=col, rug=M.rampa(n, .3, .7, rug - .06, rug + .08), normal=M.relieve(h, fuerza, .03, M.relieve(n, .06, .05)), esp=.45); return M.m

def cruz(h, m, g=.11): return [caja((0, 0, h / 2), (g, g, h), m, .015, 2), caja((0, 0, h * .66), (h * .56, g, g), m, .015, 2)]

def iglesia():   # templo de pueblo en lámina metálica, dos torres; medidas en metros, frente hacia -y
    P = lamina("#f1ead9"); T = lamina("#c9a86a", 9, "moldura", .5, 0); R = lamina("#8f2a1e", .42, "techo", .5, .5); os_ = Mat("sombra"); os_.set(color=(.012, .010, .010, 1), rug=1, esp=0); pu = madera("puerta", "#7a4a26", "#3a1e0e", 3.0, (0, .2, -4)); o = []
    fr = [(-4.2, 0), (4.2, 0), (4.2, 8.0), (3.2, 8.25), (2.7, 9.3), (1.75, 9.75), (1.25, 10.9), (.45, 11.5), (0, 11.65), (-.45, 11.5), (-1.25, 10.9), (-1.75, 9.75), (-2.7, 9.3), (-3.2, 8.25), (-4.2, 8.0)]; o.append(muro(fr, 0, .45, P, [arco(0, .02, 2.5, 4.7), arco(-2.75, 2.1, .85, 2.9), arco(2.75, 2.1, .85, 2.9), circulo(0, 6.55, .82, 48)[::-1]]))
    o += [caja((0, 1.0, 4), (8.2, 1.0, 8), os_.m, 0), caja((0, 12.5, 3.9), (8.3, 24, 7.8), P, .02)]
    for s in (-1, 1): o.append(malla([(0, .4, 11.0), (0, 24.6, 11.0), (s * 4.7, 24.6, 7.7), (s * 4.7, .4, 7.7)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], R, "techo"))
    o += [caja((s * .62, .34, 2.1), (1.2, .10, 4.2), pu, .02) for s in (-1, 1)] + [caja((s * .62 + d, .26, z), (.42, .06, .95), pu, .03) for s in (-1, 1) for d in (-.27, .27) for z in (.75, 1.95, 3.05)]
    for x, z0, w, h, g in ((0, .02, 2.5, 4.7, .17), (-2.75, 2.1, .85, 2.9, .10), (2.75, 2.1, .85, 2.9, .10)): o.append(muro(arco(x, z0 - (.0 if w > 2 else g), w + 2 * g, h + g + (0 if w > 2 else g)), -.10, .10, T, [arco(x, z0, w, h)]))
    o.append(muro(circulo(0, 6.55, 1.0, 64), -.10, .10, T, [circulo(0, 6.55, .82, 64)])); o += [caja((0, .1, 6.55), (.07, .07, 1.64), T, .01, 1, (0, a, 0)) for a in (0, 45, 90, 135)]
    for z, e, h in ((8.0, .26, .24), (5.45, .12, .14), (.28, .16, .56)): o.append(caja((0, .05, z), (8.4 if z > 1 else 8.4, .3 + 2 * e, h), T, .03, 2)) if z > 1 else [o.append(caja((s * 2.85, .05, z), (2.75, .3 + 2 * e, h), T, .03, 2)) for s in (-1, 1)]
    for s in (-1, 1):
        cx = s * 6.0; a = 3.6; F = [(-a / 2, 0), (a / 2, 0), (a / 2, 12.2), (-a / 2, 12.2)]; H = [arco(0, 9.05, 1.35, 2.5)]; o.append(muro(F, -.35, .3, P, H + [arco(0, 2.1, .85, 2.9), arco(0, 6.15, .7, 1.45)], cx)); b = muro(F, 0, .3, P, H, 0); b.location = (cx, a - .35 - .15, 0); o.append(b)
        for q in (-1, 1): l = muro(F, 0, .3, P, H + [arco(0, 6.15, .7, 1.45)], 0); l.rotation_euler = (rad(90), 0, rad(90)); l.location = (cx + q * (a / 2 - .15), a / 2 - .35, 0); o.append(l)
        o += [caja((cx, a / 2 - .35, 4.35), (a - .5, a - .5, 8.7), os_.m, 0)]
        for z, e, h in ((.28, .16, .56), (5.45, .12, .14), (8.0, .26, .24), (8.62, .12, .16), (12.2, .32, .30)): o.append(caja((cx, a / 2 - .35, z), (a + 2 * e, a + 2 * e, h), T, .03, 2))
        for qx in (-1, 1):
            for qy in (-1, 1): o.append(caja((cx + qx * (a / 2 - .10), a / 2 - .35 + qy * (a / 2 - .10), 6.1), (.42, .42, 12.2), T, .03, 2))
        o.append(muro(arco(cx, 2.0, 1.05, 3.1), -.45, .10, T, [arco(cx, 2.1, .85, 2.9)])); o.append(muro(arco(cx, 9.0, 1.6, 2.68), -.45, .10, T, [arco(cx, 9.05, 1.35, 2.5)]))
        t = torno([(2.62, 12.32), (2.30, 12.65), (1.62, 13.6), (1.05, 14.9), (.52, 16.3), (.10, 17.5), (.001, 17.55)], R, 8, "chapitel", 12); t.location = (cx, a / 2 - .35, 0); t.rotation_euler = (0, 0, rad(22.5)); o.append(t); c = grupo(cruz(1.7, T, .13)); c.location = (cx, a / 2 - .35, 17.3); o.append(c)
        br = metal("bronce", (.30, .19, .08), (.42, .28, .13), (.3, .5)); k = torno(redondea([(.001, 1.0), (.22, .98), (.30, .75), (.36, .35), (.55, .02), (.50, 0)], .08), br, 64, "campana"); k.location = (cx, a / 2 - .35, 10.05); o.append(k)
    o.append(tubo([(x, -.02, z) for x, z in fr[2:]], .15, T, 12)); c = grupo(cruz(1.8, T, .14)); c.location = (0, .2, 11.55); o.append(c)
    pi = concreto("#a8a299", "#cfc9bf", .8, .3)
    for i in range(5): o.append(caja((0, -1.4 - .19 * (4 - i) * 0 - .0, -.09 - .17 * i), (9.2 + .7 * i, 2.6 + .7 * i, .17), pi, .02, 2))
    mo = Mat("morado"); mo.set(color=lin("#4d1a78"), rug=.55, sheen=.6, sheen_rug=.4, esp=.3)
    for s in (-1, 1): u = np.linspace(0, 1, 40); w = np.linspace(0, 1, 30); U, W = np.meshgrid(u, w, indexing="ij"); o.append(malla(np.stack([s * (1.62 + .62 * U), -.30 - .09 * np.sin(U * 6.28 * 3.2 + W * 1.2) * (.4 + .6 * W), 4.95 - 3.9 * W - .10 * np.cos(U * 6.28)], -1).reshape(-1, 3), rejilla(40, 30, False), mo.m, "manto", 180))
    hp = hoja_mat("#7f8c35", "#c6c06a", "hoja_arco"); b = esconde(palma(1.7, 26, hp, .25, .05, .25, 5, .36, 42))
    for i, a in enumerate(np.linspace(-8, 188, 15)): q = saca(b, (1.55 * math.cos(rad(a)), -.32, 3.45 + 1.55 * math.sin(rad(a)))); q.rotation_mode = "XYZ"; q.rotation_euler = (rad(12), rad(90 - a + (18 if i % 2 else -18)), 0); o.append(q)
    return grupo(o)

def arbusto(m, r=(1, 1, 1), n=5200, hoja=.06, sem=1, flor=None, pf=.0):   # mata de hojas sueltas; flor: material de las flores
    R = np.random.RandomState(sem); d = R.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; b = 1 + .22 * np.sin(d @ np.array([3.1, 1.2, 2.2]) * 2.3 + sem) + .13 * np.sin(d @ np.array([-2.1, 5.2, 1.3]) * 3.1 + 2 * sem); p = d * (b * (1 - .28 * R.rand(n) ** 2))[:, None] * np.array(r); a = R.normal(0, 1, (n, 3)) + d * .6; a /= np.linalg.norm(a, axis=1)[:, None]; e = np.cross(a, d + R.normal(0, .5, (n, 3))); e /= np.linalg.norm(e, axis=1)[:, None]; s = (hoja * R.uniform(.6, 1.35, n))[:, None]; V = np.stack([p - a * s, p + e * s * .45, p + a * s, p - e * s * .45], 1).reshape(-1, 3); o = malla(V, np.arange(4 * n).reshape(-1, 4), m, "mata", 180)
    if flor: o.data.materials.append(flor); k = (R.rand(n) < pf * (.4 + .9 * (d[:, 2] > -.1))).astype(np.int32); o.data.polygons.foreach_set("material_index", k)
    return o

def bruma(M, c, d0, d1, col, tope=.9):   # el color se pierde en la bruma con la distancia
    k = M.rampa(M.n("CameraData").outputs["View Distance"], d0, d1, 0, tope, suave=False); e = M.n("Emission", {0: lin(col), 1: 1.0}); mx = M.n("MixShader", {0: k}); M.t.links.new(M.p.outputs[0], mx.inputs[1]); M.t.links.new(e.outputs[0], mx.inputs[2]); M.t.links.new(mx.outputs[0], M.t.nodes["Material Output"].inputs[0])

def cerros(y0, y1, x, alto, sem, c0, c1, bru, d=(200, 1100), n=(420, 120), rizo=1.0):   # serranía de fondo
    R = np.random.RandomState(sem); X, Y = np.meshgrid(np.linspace(-x, x, n[0]), np.linspace(y0, y1, n[1]), indexing="ij"); Z = 0 * X; A = 1.0; f = 1.6 / x
    for k in range(7): a1, a2, p1, p2 = R.uniform(0, 6.28, 4); th = R.uniform(0, 3.14); Z += A * (1 - np.abs(np.sin((X * math.cos(th) + Y * math.sin(th)) * f + p1 + .9 * np.sin((Y * math.cos(th) - X * math.sin(th)) * f * .8 + p2)))) ** 1.3; f *= 1.93; A *= .50
    Z = (Z / Z.max()) ** 1.15 * alto * np.clip((Y - y0) / (y1 - y0) * 1.7, 0, 1) ** .8 - 2; M = Mat("cerro%d" % sem); v = M.coord(); q = M.ruido(.055 * rizo, 9, .72, .2, v); g = M.ruido(.5 * rizo, 6, .7, 0, v); M.set(color=M.mezcla(M.rampa(M.op("ADD", M.op("MULTIPLY", q, .55), M.op("MULTIPLY", g, .45)), .36, .62, 0, 1), c0, c1), rug=.95, esp=.1, normal=M.relieve(g, .9, 1.2)); bruma(M, None, *d, bru); return malla(np.stack([X, Y, Z], -1).reshape(-1, 3), rejilla(*n, False), M.m, "cerro", 180)

@escena
def semana_santa():   # el tornillo llega con su palma a la iglesia del pueblo
    P = dict(face="feliz", look=(-.10, .02), brows=(.03, .03), m="cerrada", L=dict(el=(-1.42, -.35, 2.05), wr=(-1.62, -.95, 2.42), dir=(.0, -1, .10), palm=(1, 0, 0), h="puno"), R=dict(el=(1.40, .15, 2.10), wr=(1.66, -.30, 1.72), dir=(-.1, -.55, -.75), palm=(-1, .2, 0), h="puno")); e = mascota(P, None, 17); s = 2.9
    h = palma(4.7, 62, hoja_mat("#8d8f35", "#d6cd86"), .20, .020, .42, 3, .30, 40, .30); h.location = (-1.46, -1.40, 1.25); h.rotation_euler = (rad(3), rad(-9), rad(-38)); h.parent = e; e.location = (-2.15, 0, -.02); e.rotation_euler = (0, 0, rad(20))
    g = iglesia(); g.scale = (s,) * 3; g.location = (28, 168, .95 * s + .3); g.rotation_euler = (0, 0, rad(-11))
    M = Mat("adoquin"); v = M.coord((1, 1, 1), (0, 0, 42)); b = M.n("TexBrick", {"Vector": v, "Color1": lin("#8d8279"), "Color2": lin("#a89c90"), "Mortar": lin("#4a433d"), "Scale": 1.0, "Mortar Size": .018, "Mortar Smooth": .25, "Bias": 0.0, "Brick Width": .62, "Row Height": .31}); r = M.ruido(.35, 7, .65, .3); q = M.ruido(9, 6, .7); c = M.mezcla(M.rampa(r, .35, .68, 0, .45), b.outputs[0], (.20, .165, .13, 1)); c = M.mezcla(M.rampa(q, .35, .7, 0, .35), c, (.52, .47, .41, 1)); M.set(color=c, rug=M.rampa(q, .3, .7, .62, .85), esp=.35, normal=M.relieve(b.outputs[1], .7, -.05, M.relieve(q, .25, .03)))
    ca = malla([(-7.5, -20, 0), (6.2, -20, 0), (34, 139, 0), (9, 139, 0)], [(0, 1, 2, 3)], M.m, "camino"); malla([(9, 138.9, -.01), (34, 138.9, -.01), (46, 170, -.01), (8, 170, -.01)], [(0, 1, 2, 3)], M.m, "atrio"); bo = concreto("#8f897f", "#bdb6aa", 1.1, .3)
    for a, z in (((-7.5, -20), (9, 139)), ((6.2, -20), (34, 139))): a, z = np.array(a), np.array(z); d = z - a; L = np.linalg.norm(d); c = caja(((a + z) / 2)[0:1].tolist() + ((a + z) / 2)[1:2].tolist() + [.09], (.34, L, .36), bo, .05); c.rotation_euler = (0, 0, -math.atan2(d[0], d[1]))
    M = Mat("cesped"); v = M.coord(); a_, b_ = M.ruido(.09, 6, .6, .3, v), M.ruido(5, 6, .75, 0, v); M.set(color=M.mezcla(M.rampa(M.op("ADD", M.op("MULTIPLY", a_, .5), M.op("MULTIPLY", b_, .5)), .35, .65, 0, 1), "#33501d", "#7d9440"), rug=.9, esp=.15, normal=M.relieve(b_, .8, .12)); caja((0, 480, -.55), (2400, 1100, 1.0), M.m, 0)
    R = np.random.RandomState(2); hi = hoja_mat("#4b6d24", "#93a94d", "zacate"); V, F = [], []
    for i in range(34): x, y = R.normal(0, .16, 2); an, al, in_ = R.uniform(0, 6.28), R.uniform(.22, .48), R.uniform(.05, .22); w = np.array([math.cos(an), math.sin(an), 0]) * .016; n_ = np.array([-math.sin(an), math.cos(an), 0]) * in_; k = len(V); V += [np.array([x, y, 0]) - w, np.array([x, y, 0]) + w, np.array([x, y, al * .6]) + n_ * .4 + w * .7, np.array([x, y, al * .6]) + n_ * .4 - w * .7, np.array([x, y, al]) + n_]; F += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
    ma = esconde(malla(V, F, hi, "mata", 180)); ed = lambda y, s_: (-7.5 + (y + 20) * 16.5 / 159 - .2) if s_ < 0 else (6.2 + (y + 20) * 27.8 / 159 + .2)
    for _ in range(3000): y = -9 + 48 * R.rand() ** 1.6; s_ = R.choice([-1, 1]); x = ed(y, s_) + s_ * (abs(R.normal(0, 1)) * (2.6 + y * .16)); q = saca(ma, (x, y, -.05), (0, 0, R.uniform(0, 360)), R.uniform(.7, 1.35))
    ve = hoja_mat("#2f4a1a", "#6d8638", "follaje"); fl = Mat("flor"); fl.set(color=lin("#9a2f9f"), rug=.6, esp=.2); B = [esconde(arbusto(ve, (1, 1, .8), 6500, .055, i, fl.m, (.55, .0, .62)[i])) for i in range(3)]; A = [esconde(arbusto(ve, (1, 1, 1.1), 9000, .05, 10 + i)) for i in range(3)]
    for x, y, k, z, t in ((-6.8, 14, 2.6, 0, 1.3), (-9.5, 24, 3.4, 2, 2.0), (13.2, 30, 3.4, 0, 1.5), (17, 42, 3.6, 2, 1.8), (-3.6, 66, 4.6, 0, 2.0), (28.5, 74, 4.2, 0, 1.8)): saca(B[z], (x, y, t), (0, 0, 50 * x), k)
    for i in range(70): y = R.uniform(170, 330); x = R.uniform(-190, 210); k = R.uniform(9, 19); saca(A[i % 3], (x, y, k * .72), (0, 0, R.uniform(0, 360)), k)
    tr = concreto("#a39a8d", "#cfc7ba", .5, .1, nombre="tronco"); fr = [esconde(palma(13, 44, hoja_mat("#3d5f1f", "#7f9a45", "palmera"), .55, .030, .55, 20 + i, .30, 46, .10)) for i in range(3)]
    for x, y, al in ((-21, 104, 21), (-7.5, 138, 23), (52, 118, 24), (60, 156, 27)):
        torno([(.95, 0), (.80, 2), (.78, al * .45), (.62, al * .8), (.52, al)], tr, 32, "tronco").location = (x, y, 0); torno([(.52, al), (.60, al + 1.5), (.40, al + 4.6), (.22, al + 5.2)], ve, 24, "capitel").location = (x, y, 0)
        for i in range(17): an = 137.5 * i + x; el = 78 - 108 * (i / 16) ** .9; q = saca(fr[i % 3], (x, y, al + 4.7)); q.rotation_mode = "XYZ"; q.rotation_euler = (rad(-(90 - el)), 0, rad(an))
    cerros(330, 640, 640, 215, 5, "#1d3316", "#4c6a2b", "#aeb3cf", (200, 1500)); cerros(700, 1200, 1100, 470, 9, "#223a2a", "#4a6345", "#b4b4d2", (100, 1700), rizo=.6)
    ambiente("the_sky_is_on_fire_2k.hdr", .95, 150, sat=.95); sol((.52, -.76, .39), 4.4, 1.2, (1, .74, .50)); softbox((-6, -13, 8), (-1.9, 0, 2.6), 6, 6, 3.0, (1, .92, .86))
    camara((0, -16.6, 2.5), (0, 0, 4.12), 60, 150, (-2.1, -.9, 3)); return dict(exposicion=-.05, vista="Khronos PBR Neutral", look="None")

def _corte(y): return -.25 * y * .9   # línea donde el dibujo se vuelve acero

def _ciudad(desde, casa=True):   # silueta de una ciudad en construcción: solo hace sombra. desde: por dónde empieza en el piso
    from PIL import Image, ImageDraw
    U = 100; X0, X1, Z1 = -8, 16, 20; im = Image.new("L", ((X1 - X0) * U, Z1 * U), 0); d = ImageDraw.Draw(im); dy, dx, dz = 7.0, .52, .44; b0 = dz * dy; q = lambda x, z: ((x - X0) * U, (Z1 - z) * U)
    Q = lambda x, z: q(x - dx * dy, z + b0); R = lambda x0, z0, x1, z1, f=255: d.rectangle((*Q(x0, z1), *Q(x1, z0)), fill=f); Ln = lambda a, b, w: d.line((*Q(*a), *Q(*b)), fill=255, width=max(2, int(w * U)))   # en medidas de la pared
    def vent(x0, x1, z0, z1, nx, nz, k=.55, falta=()):   # ventanas encendidas
        a, b = (x1 - x0) / nx, (z1 - z0) / nz
        for i in range(nx):
            for j in range(nz):
                if (i, j) not in falta: R(x0 + a * (i + .5 - k / 2), z0 + b * (j + .5 - k / 2), x0 + a * (i + .5 + k / 2), z0 + b * (j + .5 + k / 2), 0)
    xi, xf = (2.55 if casa else 4.05), 10.6; d.polygon([q(desde[0], -.02), q(desde[1], -.02), q(xf - dx * dy, b0), q(xi - dx * dy, b0)], fill=255)   # lo que cae en el piso
    if casa: R(2.55, -.1, 4.0, 2.1); d.polygon([Q(2.40, 2.1), Q(4.15, 2.1), Q(3.275, 3.0)], fill=255); vent(2.65, 3.9, .55, 1.95, 2, 1, .5)
    x0, w, h, N = 4.25, 3.6, .92, 5   # edificio en obra
    for i in range(N + 1): R(x0 - .10, i * h - .07, x0 + w + .10, i * h + .07)
    for j in range(5): R(x0 + j * w / 4 - .08, -.1, x0 + j * w / 4 + .08, N * h); Ln((x0 + j * w / 4, N * h), (x0 + j * w / 4, N * h + .45), .07)
    R(x0, -.1, x0 + w, h); R(x0 + w / 4, 0, x0 + w / 2, N * h + .5)
    for i, j in ((1, 0), (1, 3), (2, 2), (3, 0)): R(x0 + j * w / 4, i * h, x0 + (j + 1) * w / 4, (i + 1) * h)
    mx = x0 + w + .62; mt = 6.55; z = 0; k = 1   # grúa
    for s in (-.19, .19): Ln((mx + s, -.1), (mx + s, mt), .075)
    while z < mt - .2: Ln((mx - .19 * k, z), (mx + .19 * k, z + .38), .05); z += .38; k = -k
    Ln((mx - 5.0, mt), (mx + 1.6, mt), .085); Ln((mx - 4.85, mt + .30), (mx + .15, mt + .30), .06); x = mx - 5.0; k = 1
    while x < mx: Ln((x, mt + (.30 if k < 0 else 0)), (x + .33, mt + (.30 if k > 0 else 0)), .045); x += .33; k = -k
    Ln((mx, mt), (mx, mt + .82), .11); Ln((mx, mt + .82), (mx - 3.6, mt + .30), .045); Ln((mx, mt + .82), (mx + 1.5, mt), .045); R(mx + .95, mt - .44, mx + 1.6, mt); R(mx - .34, mt - .5, mx + .08, mt); Ln((mx - 3.5, mt), (mx - 3.5, mt - .75), .045); Ln((mx - 3.5, mt - .75), (mx - 3.95, mt - 1.0), .04); Ln((mx - 3.5, mt - .75), (mx - 3.05, mt - 1.0), .04); R(mx - 4.1, mt - 1.13, mx - 2.9, mt - 1.0)
    R(8.95, -.1, 10.55, 5.2); R(9.2, 5.2, 10.3, 5.55); Ln((9.75, 5.5), (9.75, 6.5), .07); vent(9.05, 10.45, .5, 5.0, 4, 9, .52, ((0, 2), (3, 6), (2, 4), (1, 7), (1, 0), (2, 0)))
    f = pathlib.Path(bpy.app.tempdir) / "ciudad.png"; im.save(f); g = gobo(f, X0, X1, 0, Z1, .02); c = ciclorama("#cdcdcd", .88, dy, 1.1, 160, 0, .10)
    return g, c, (dx, dy, dz)
def _dos_soles(g, c, D, objs):   # al fondo solo le da sombra la ciudad; los objetos se dan sombra entre ellos
    N = lambda n, L: (lambda k: ([k.objects.link(o) for o in L], k)[1])(bpy.data.collections.new(n)); P, F, B = N("frente", objs), N("fondo", [c]), N("silueta", [g]); d = (-D[0], -1, D[2])
    a = sol(d, 5.6, .22, (1, .99, .975)); a.light_linking.receiver_collection = F; a.light_linking.blocker_collection = B; b = sol(d, 4.9, 1.2, (1, .985, .965)); b.light_linking.receiver_collection = P; b.light_linking.blocker_collection = P
@escena
def portada_bichito():   # la sombra del bichito es una ciudad en construcción
    import personaje as pj
    e = mascota(pj.POSES["principal"]); per = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE")]; e.location = (.45, 0, 0); e.rotation_euler = (0, 0, rad(-8))
    _dos_soles(*_ciudad((-.60, 1.50)), per)
    ambiente("sky.exr", .30, 120, sat=.08, fondo="#dedede"); softbox((-9, -9, 5), (.2, 0, 2.5), 3, 9, 4, (1, .95, .88), solo_brillo=True); softbox((8, -10, 5), (.2, 0, 2.5), 2, 9, 3, (.9, .94, 1), solo_brillo=True)
    camara((0, -44, 6.2), (0, 0, 3.75), 68, 24, (.45, -.8, 3)); return dict(exposicion=-.30, razon=2460 / 1080, vista="Khronos PBR Neutral", look="None")

@escena
def portada():   # la misma idea con el producto: tornillo estructural, perno de anclaje con su placa y tornillo 8.8
    K = dict(c0=(.46, .47, .49), c1=(.58, .59, .61), rug=(.24, .32)); z = zincado(rayado=.35, polvo=.2, **K); ne = negro(polvo=.12, c0=(.022, .023, .026), c1=(.040, .041, .045), desgaste=(.30, .30, .31)); ac = metal("acero", (.30, .31, .33), (.42, .43, .45), (.30, .42), 1, .03, .4, .05, .06); ro = pintura("#b30608", .34, .05, polvo=.08, raspon=.05, nombre="punta"); an = bpy.data.objects
    p = perno(1.55, 4.25, .20, ne, 2.5, 2.55, 1.0, A325, alto=.03, N=170); p.rotation_euler = (rad(180), 0, rad(12)); p.location = (.05, .9, 1.0); t = tuerca(2.55, 1.35, .775, .20, ne); t.location = (.05, .9, 4.05); t.rotation_euler = (0, 0, rad(-9))
    x, y = 2.15, -1.0; pl = extruye(rrect(-1.6, -1.6, 1.6, 1.6, .05), 0, .42, ac, .03, 3, [circulo(sx * 1.15, sy * 1.15, .22, 48) for sx in (-1, 1) for sy in (-1, 1)]); pl.location = (x, y, 0); pl.rotation_euler = (0, 0, rad(18)); a_ = arandela(1.15, 2.3, .20, z, .42, 96); a_.location = (x, y, 0); n = tuerca(1.95, 1.05, .55, .20, z); n.location = (x, y, 1.145); n.rotation_euler = (0, 0, rad(17))
    v = grupo(rosca(.55, .20, .3, 4.85, z, True, False, 160) + rosca(.552, .20, 4.85, 5.75, ro, False, True, 160)); v.location = (x, y, 0)
    q = perno(1.0, 2.75, .15, z, 1.9, 1.6, .66, N=140); q.rotation_euler = (rad(180), 0, rad(34)); q.location = (4.25, .7, .66)
    g, c, D = _ciudad((-1.1, 4.9), False); _dos_soles(g, c, D, [o for o in an if o.type in ("MESH", "CURVE") and o not in (g, c)])
    ambiente("sky.exr", .30, 120, sat=.08, fondo="#dedede"); softbox((-9, -9, 5), (1, 0, 2.5), 3, 9, 4, (1, .95, .88), solo_brillo=True); softbox((8, -10, 5), (1, 0, 2.5), 2, 9, 3, (.9, .94, 1), solo_brillo=True)
    camara((0, -44, 6.2), (0, 0, 3.75), 68, 24, (.2, -.8, 2.6)); return dict(exposicion=-.30, razon=2460 / 1080, vista="Khronos PBR Neutral", look="None")

@escena
def retrato():   # foto de perfil del bichito, pensada para verse dentro de un círculo
    import personaje as pj
    e = mascota(pj.POSES["saludo"]); e.rotation_euler = (0, 0, rad(-12)); ciclorama("#2b2e34", .8, 12, 8, 160)
    ambiente("studio.exr", .42, 40, sat=.2, fondo="#000000"); softbox((-7, -10, 9), (0, 0, 3.4), 6, 7, 13, (1, .975, .94)); softbox((6, -9, 5), (0, 0, 3.2), 3, 7, 4, (.93, .96, 1)); softbox((5.5, 5, 7.5), (0, 0, 3.8), 2.4, 7, 34, (1, .95, .90)); softbox((-5.5, 5, 7), (0, 0, 3.8), 2.4, 7, 26, (1, .95, .92)); foco((0, 4, 3.4), (0, 12, 3.7), 9000, 2.5, 95, 1, (1, .96, .93))
    camara((0, -24, 4.3), (-.09, 0, 3.62), 184, 60, (0, -1.1, 3.2)); return dict(exposicion=.10, razon=1, vista="Khronos PBR Neutral", look="None")

if __name__ == "__main__":
    q, out = sys.argv[1:3]; an = int(sys.argv[3]) if len(sys.argv) > 3 else 1440; mu = int(sys.argv[4]) if len(sys.argv) > 4 else 192
    limpio(); k = E_[q]() or {}; r = k.pop("razon", None); revela(out, an, mu, **({"alto": round(an / r)} if r else {}), **k); print("LISTO", q, flush=True)
