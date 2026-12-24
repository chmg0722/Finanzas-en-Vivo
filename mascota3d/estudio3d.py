"""Estudio fotográfico 3D: tornillería con rosca real, materiales con desgaste, luces de estudio y lente macro.
Lo usa fotos3d.py. Unidad: 1 = 10 mm. Texturas y luces HDRI: ambientCG y Poly Haven (CC0), carpeta en la variable INSUMOS."""
import bpy, math, os, pathlib, random
import numpy as np
from mathutils import Vector, Matrix
AQUI = pathlib.Path(__file__).resolve().parent
INS = pathlib.Path(os.environ.get("INSUMOS", AQUI / "insumos"))
rad = math.radians

def limpio():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def lin(h):   # "#rrggbb" a lineal
    if not isinstance(h, str): return tuple(h)[:3] + (1,)
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)

# ---------------------------------------------------------------- mallas
def malla(V, F, m=None, nombre="o", angulo=38, uv=None):
    """V (n,3), F (m,4) o lista de caras. Suaviza y deja filo donde el ángulo pasa de `angulo`."""
    me = bpy.data.meshes.new(nombre)
    if isinstance(F, np.ndarray):
        V = np.asarray(V, dtype=np.float32); k = F.shape[1]
        me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel())
        me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32))
        me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, k, dtype=np.int32))
        me.update(calc_edges=True)
    else:
        me.from_pydata([tuple(v) for v in V], [], F); me.update()
    if uv is not None:
        l = me.uv_layers.new(name="UV"); idx = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", idx)
        l.data.foreach_set("uv", np.asarray(uv, np.float32)[idx].ravel())
    me.validate()
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=rad(angulo))
    o = bpy.data.objects.new(nombre, me); bpy.context.collection.objects.link(o)
    if m: me.materials.append(m)
    return o
def rejilla(n, k, cerrado_n=True, cerrado_k=False, inv=False):   # caras de una rejilla n x k
    i = np.arange(n if cerrado_n else n - 1); j = np.arange(k if cerrado_k else k - 1); I, J = np.meshgrid(i, j, indexing="ij"); a = I * k + J; b = ((I + 1) % n) * k + J; c = ((I + 1) % n) * k + (J + 1) % k; d = I * k + (J + 1) % k
    F = np.stack([a, b, c, d], -1).reshape(-1, 4); return F[:, ::-1] if inv else F
def torno(perfil, m, n=192, nombre="torno", angulo=38, tapa=(False, False)):   # perfil [(r,z)] de abajo hacia arriba por fuera
    P = np.array(perfil, float); a = np.linspace(0, 2 * np.pi, n, endpoint=False); V = np.stack([np.outer(np.cos(a), P[:, 0]), np.outer(np.sin(a), P[:, 0]), np.tile(P[:, 1], (n, 1))], -1).reshape(-1, 3)
    return malla(V, rejilla(n, len(P)), m, nombre, angulo)
def redondea(P, r, n=5, cerrado=False):   # redondea las esquinas de un perfil 2D
    P = [np.array(p, float) for p in P]; S = []; N = len(P)
    for i in range(N):
        if not cerrado and i in (0, N - 1): S.append(P[i]); continue
        a, b, c = P[i - 1], P[i], P[(i + 1) % N]; u = a - b; v = c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); q = min(r, lu * .49, lv * .49); p0 = b + u / lu * q; p1 = b + v / lv * q
        for t in np.linspace(0, 1, n): S.append((1 - t) ** 2 * p0 + 2 * t * (1 - t) * b + t * t * p1)
    return S
def vacio(nombre="g"):
    e = bpy.data.objects.new(nombre, None); bpy.context.collection.objects.link(e); return e
def grupo(objs, loc=(0, 0, 0), rot=(0, 0, 0), esc=1):
    e = vacio()
    for o in objs:
        if o.parent is None: o.parent = e
    e.location = loc; e.rotation_mode = "XYZ"; e.rotation_euler = [rad(x) for x in rot]; e.scale = (esc,) * 3; return e
def copia(o, loc=None, rot=None, esc=None):   # copia enlazada (misma malla) de un objeto o de un grupo
    c = o.copy(); bpy.context.collection.objects.link(c)
    for h in o.children: q = copia(h); q.parent = c
    if loc is not None: c.location = loc
    if rot is not None: c.rotation_mode = "XYZ"; c.rotation_euler = [rad(x) for x in rot]
    if esc is not None: c.scale = (esc,) * 3
    return c
def apunta(e, desde, dir, giro=0):   # pone el objeto en `desde` con su eje z hacia la dirección `dir`
    d = Vector(dir).normalized(); q = d.to_track_quat("Z", "Y"); e.rotation_mode = "QUATERNION"; e.rotation_quaternion = q @ Matrix.Rotation(rad(giro), 3, "Z").to_quaternion(); e.location = desde

def rosca(R, paso, z0, z1, m, ch0=True, ch1=False, N=144, salida0=False, salida1=True, rfin=None, interior=False, prof=.6134):
    """Rosca helicoidal de perfil a 60 grados. ch = punta con chaflán, salida = la rosca muere en la caña."""
    P = paso; h = prof * P; ph = np.array([0, .07, .125, .15, .42, .4375, .455, .5, .545, .5625, .58, .85, .875, .93]); rr = np.array([-h, -h * .985, -h * .90, -h * .84, -h * .06, -h * .02, 0, 0, 0, -h * .02, -h * .06, -h * .84, -h * .90, -h * .985]); K = len(ph)
    if interior: rr = -h - rr
    T = int(np.ceil((z1 - z0) / P)) + 3; M = T * N; i = np.arange(M); th = 2 * np.pi * i / N; z = (z0 - 1.5 * P + P * i / N)[:, None] + ph[None] * P; r = np.broadcast_to(R + rr[None], z.shape).copy()
    zc = np.clip(z, z0, z1)
    if not interior:
        rf = rfin or R - 1.25 * h
        if ch0: r = np.minimum(r, rf + (zc - z0) * 1.0)
        if ch1: r = np.minimum(r, rf + (z1 - zc) * 1.0)
        if salida1 and not ch1: q = np.clip((zc - (z1 - 1.6 * P)) / (1.6 * P), 0, 1); r = np.maximum(r, (R - h) + h * q)
        if salida0 and not ch0: q = np.clip(((z0 + 1.6 * P) - zc) / (1.6 * P), 0, 1); r = np.maximum(r, (R - h) + h * q)
    V = np.stack([r * np.cos(th)[:, None], r * np.sin(th)[:, None], zc], -1).reshape(-1, 3)
    I, J = np.meshgrid(np.arange(M - 1), np.arange(K), indexing="ij"); I = I.ravel(); J = J.ravel(); nx = (J == K - 1); a = I * K + J; b = (I + 1) * K + J; c = np.where(nx, (I + 1 + N) * K, (I + 1) * K + J + 1); d = np.where(nx, (I + N) * K, I * K + J + 1); ok = ~nx | (I + 1 + N < M); F = np.stack([a, b, c, d], -1)[ok]
    zz = z.reshape(-1); viva = ~((zz[F] <= z0).all(1) | (zz[F] >= z1).all(1)); F = F[viva]
    o = malla(V, F[:, ::-1] if interior else F, m, "rosca", 50)
    if not interior:
        rf = rfin or R - 1.25 * h; rt = lambda s, zf: torno(redondea([(0.0001, zf - s * .012 * R), (rf * .80, zf - s * .004 * R), (rf, zf), (rf + .002, zf + s * .002)], .04 * R)[::s], m, 96, "punta")
        L = [o]
        if ch0: L.append(rt(1, z0))
        if ch1: L.append(rt(-1, z1))
        return L
    return [o]

def contorno(s, ro=.05, m=7, e=14):   # hexágono de ancho s entre caras con aristas redondeadas
    A = s / 2 - ro; P = []
    for j in range(6):
        ac = rad(60 * j + 30); c = np.array([math.cos(ac), math.sin(ac)]) * A / math.cos(rad(30)); a = [c + ro * np.array([math.cos(ac + rad(t)), math.sin(ac + rad(t))]) for t in np.linspace(-30, 30, m)]
        an = rad(60 * (j + 1) + 30); cn = np.array([math.cos(an), math.sin(an)]) * A / math.cos(rad(30)); b = cn + ro * np.array([math.cos(an - rad(30)), math.sin(an - rad(30))])
        P += a + [a[-1] + (b - a[-1]) * t for t in np.linspace(0, 1, e + 2)[1:-1]]
    return np.array(P)
def relieve(marcas, s, px=900):
    """Mapa de altura de las marcas forjadas. marcas: [(texto, tamaño, x, y, giro)] en fracciones de s, o ("raya", largo, x, y, giro)."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    im = Image.new("L", (px, px), 0)
    for t, tam, x, y, g in marcas:
        q = Image.new("L", (px, px), 0); d = ImageDraw.Draw(q)
        if t == "raya": w = tam * px; d.rounded_rectangle((px / 2 - w / 2, px / 2 - px * .016, px / 2 + w / 2, px / 2 + px * .016), px * .014, fill=255)
        elif t == "MG":   # el emblema del logo oficial; tam es el ancho
            from personaje import MG_
            e = 4; Q = Image.new("L", (px * e, px * e), 0); k_ = tam * px * e / 1051; cy = (min(v for _, v in MG_) + max(v for _, v in MG_)) / 2; ImageDraw.Draw(Q).polygon([(px * e / 2 + (u - 605.5) * k_, px * e / 2 + (v - cy) * k_) for u, v in MG_], fill=255); q = Q.resize((px, px), Image.LANCZOS)
        else: d.text((px / 2, px / 2), t, font=_fuente(int(tam * px), 640, 96), fill=255, anchor="mm")
        q = q.rotate(g, Image.BICUBIC); im.paste(255, (int(x * px), int(-y * px)), q)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(px * .0055)), float) / 255
def _fuente(tam, peso, ancho):
    from PIL import ImageFont
    f = ImageFont.truetype(str(AQUI / "fuentes/Archivo.ttf"), tam); ax = [a["name"] for a in f.get_variation_axes()]
    val = [peso if (b"eight" in (n if isinstance(n, bytes) else n.encode())) else ancho for n in ax]; f.set_variation_by_axes(val); return f
def cabeza(s, k, m, marcas=None, alto=.035, z=0, nr=None, giro_marca=0, cara=True, ro=None):
    """Cabeza hexagonal con chaflán a 30 grados, cara de arandela y marcas forjadas en relieve."""
    P = contorno(s, ro or s * .022); n = len(P)
    if marcas: q = 6; P = np.concatenate([P + (np.roll(P, -1, 0) - P) * t for t in np.linspace(0, 1, q, endpoint=False)], 1).reshape(-1, 2); n = len(P)
    pr = np.hypot(P[:, 0], P[:, 1]); u = P / pr[:, None]; rc = s / 2 * .955; t30 = math.tan(rad(30)); nr = nr or (220 if marcas else 10)
    R = np.concatenate([np.outer(np.ones(n), np.linspace(.002, 1, nr) * rc), rc + np.outer(pr - rc, np.linspace(0, 1, 6)[1:])], 1); Z = k - np.maximum(0, R - rc) * t30
    XY = u[:, None, :] * R[..., None]
    if marcas:
        H = relieve(marcas, s); px = H.shape[0]; g = rad(giro_marca); X = XY[..., 0] * math.cos(g) + XY[..., 1] * math.sin(g); Y = -XY[..., 0] * math.sin(g) + XY[..., 1] * math.cos(g)
        fx = np.clip((X / s + .5) * px, 0, px - 1.001); fy = np.clip((.5 - Y / s) * px, 0, px - 1.001); ix, iy = fx.astype(int), fy.astype(int); ax, ay = fx - ix, fy - iy; h = H[iy, ix] * (1 - ax) * (1 - ay) + H[iy, ix + 1] * ax * (1 - ay) + H[iy + 1, ix] * (1 - ax) * ay + H[iy + 1, ix + 1] * ax * ay
        Z = Z + h * alto * s - .010 * s * (1 - (R / rc).clip(0, 1) ** 2) * 0
    zt = Z[:, -1]; W = np.concatenate([np.concatenate([XY, Z[..., None]], -1), np.stack([np.stack([P[:, 0], P[:, 1], zt + (0 - zt) * t], -1) for t in np.linspace(0, 1, 5)[1:]], 1), np.stack([np.stack([u[:, 0] * rc, u[:, 1] * rc, np.full(n, 0.0)], -1), np.stack([u[:, 0] * rc, u[:, 1] * rc, np.full(n, -.03 * s if cara else 0)], -1), np.stack([u[:, 0] * .001, u[:, 1] * .001, np.full(n, -.03 * s if cara else 0)], -1)], 1)], 1)
    W[..., 2] += z; o = malla(W.reshape(-1, 3), rejilla(n, W.shape[1], inv=True), m, "cabeza", 24)
    if marcas: q = np.zeros(W.shape[:2], np.float32); q[:, :h.shape[1]] = h; o.data.attributes.new("marca", "FLOAT", "POINT").data.foreach_set("value", q.ravel())   # sirve para gastar las letras
    return o
def tuerca(s, h, R, paso, m, hilo=True, ro=None):
    """Tuerca hexagonal centrada, con rosca interior real."""
    P = contorno(s, ro or s * .022); n = len(P); pr = np.hypot(P[:, 0], P[:, 1]); u = P / pr[:, None]; rc = s / 2 * .955; t30 = math.tan(rad(30)); ri = R - .5413 * paso; ra = R * 1.06
    def cara(sg): r = np.concatenate([np.outer(np.ones(n), np.linspace(ra, rc, 5)), rc + np.outer(pr - rc, np.linspace(0, 1, 5)[1:])], 1); z = sg * (h / 2 - np.maximum(0, r - rc) * t30); return np.concatenate([u[:, None] * r[..., None], z[..., None]], -1)
    A, B = cara(1), cara(-1); lad = np.stack([np.stack([P[:, 0], P[:, 1], A[:, -1, 2] + (B[:, -1, 2] - A[:, -1, 2]) * t], -1) for t in np.linspace(0, 1, 5)[1:-1]], 1); cz = h / 2 - (ra - ri)
    aro = lambda r, z: np.stack([u[:, 0] * r, u[:, 1] * r, np.full(n, z)], -1)[:, None]
    W = np.concatenate([aro(ri, cz), A, lad, B[:, ::-1], aro(ri, -cz)], 1); o = [malla(W.reshape(-1, 3), rejilla(n, W.shape[1], inv=True), m, "tuerca", 24)]
    if hilo: o += rosca(R * 1.004, paso, -cz - .02, cz + .02, m, False, False, interior=True, prof=.5413)
    else: o += [torno([(ri, cz), (ri, -cz)], m)]
    return grupo(o)
def arandela(di, de, e, m, z=0, n=192):
    return torno([(r, y + z) for r, y in redondea([(di / 2, 0), (de / 2, 0), (de / 2, e), (di / 2, e), (di / 2, 0)], e * .22)], m, n, "arandela")
def perno(d, L, paso, m, b=None, s=None, k=None, marcas=None, N=144, alto=.035, giro_marca=0, cara=True):
    """Tornillo de cabeza hexagonal: la cabeza queda arriba (z de 0 a k) y la punta en z=-L. Medidas en cm."""
    R = d / 2; s = s or 1.55 * d; k = k or .64 * d; b = min(b or 2 * d + .6, L * .96); o = [cabeza(s, k, m, marcas, alto, giro_marca=giro_marca, cara=cara)]; o += rosca(R, paso, -L, -L + b, m, True, False, N)
    o.append(torno(redondea([(R, -L + b), (R, -.03 * s - .06 * d), (R * 1.10, -.03 * s)], .05 * d), m))
    return grupo(o)
def varilla(d, L, paso, m, N=144): return grupo(rosca(d / 2, paso, -L / 2, L / 2, m, True, True, N))
def caja(c, t, m, bis=.03, seg=3, rot=(0, 0, 0), nombre="caja"):
    x, y, z = [q / 2 for q in t]; V = [(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]; F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = malla(V, F, m, nombre); o.location = c; o.rotation_euler = [rad(q) for q in rot]
    if bis: b = o.modifiers.new("b", "BEVEL"); b.width = bis; b.segments = seg; b.limit_method = "ANGLE"; w = o.modifiers.new("w", "WEIGHTED_NORMAL"); w.keep_sharp = False
    return o
def extruye(P, z0, z1, m, bis=.03, seg=3, huecos=(), nombre="placa"):   # contorno 2D con huecos, extruido
    ar = lambda Q: sum(Q[i - 1][0] * Q[i][1] - Q[i][0] * Q[i - 1][1] for i in range(len(Q))); P = P if ar(P) > 0 else P[::-1]; huecos = [h if ar(h) < 0 else h[::-1] for h in huecos]
    cu = bpy.data.curves.new(nombre, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = (z1 - z0) / 2 - bis; cu.bevel_depth = bis; cu.bevel_resolution = seg; cu.offset = -bis
    for Q in [P] + list(huecos):
        s = cu.splines.new("POLY"); s.points.add(len(Q) - 1); s.use_cyclic_u = True
        for i, p in enumerate(Q): s.points[i].co = (p[0], p[1], 0, 1)
    o = bpy.data.objects.new(nombre, cu); bpy.context.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    o = bpy.data.objects.new(nombre, me); bpy.context.collection.objects.link(o); o.location = (0, 0, (z0 + z1) / 2); me.materials.clear(); me.materials.append(m)
    nz = np.empty(len(me.polygons) * 3); me.polygons.foreach_get("normal", nz); me.polygons.foreach_set("use_smooth", np.abs(nz[2::3]) < .9999); me.set_sharp_from_angle(angle=rad(30)); return o   # las caras planas quedan planas
def circulo(x, y, r, n=72): return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def rrect(x0, y0, x1, y1, r, n=10): return [(cx + r * math.cos(rad(a)), cy + r * math.sin(rad(a))) for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)) for a in np.linspace(a0, a0 + 90, n)]
def tubo(pts, r, m, n=24, cerrado=False, radios=None, nombre="tubo"):   # barrido por una línea de puntos
    P = np.array(pts, float); T = np.gradient(P, axis=0) if not cerrado else np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); A = np.linspace(0, 2 * np.pi, n, endpoint=False); V = []
    for i in range(len(P)):
        u = u - T[i] * u.dot(T[i]); u /= np.linalg.norm(u); w = np.cross(T[i], u); q = r * (radios[i] if radios is not None else 1); V.append(P[i] + q * (np.outer(np.cos(A), u) + np.outer(np.sin(A), w)))
    V = np.array(V); F = rejilla(len(P), n, cerrado, True); o = malla(V.reshape(-1, 3), F, m, nombre, 60)
    if not cerrado:
        for i, inv in ((0, False), (len(P) - 1, True)): c = list(range(n)); q = malla(V[i], [tuple(c[::-1] if inv else c)], m, "tapa"); q.parent = o
    return o

# ---------------------------------------------------------------- materiales
class Mat:
    def __init__(s, nombre):
        s.m = bpy.data.materials.new(nombre); s.m.use_nodes = True; s.t = s.m.node_tree; s.p = s.t.nodes["Principled BSDF"]; s.tc = s.t.nodes.new("ShaderNodeTexCoord")
    def n(s, tipo, ent=None, **kw):
        x = s.t.nodes.new("ShaderNode" + tipo)
        for k, v in kw.items(): setattr(x, k, v)
        for k, v in (ent or {}).items(): s.en(x.inputs[k], v)
        return x
    def en(s, ent, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, ent)
        elif isinstance(v, bpy.types.Node): s.t.links.new(v.outputs[0], ent)
        else: ent.default_value = v
    def set(s, **kw):
        nom = dict(color="Base Color", metal="Metallic", rug="Roughness", normal="Normal", capa="Coat Weight", capa_rug="Coat Roughness", capa_normal="Coat Normal", ior="IOR", trans="Transmission Weight", sheen="Sheen Weight", sheen_rug="Sheen Roughness", sheen_color="Sheen Tint", sss="Subsurface Weight", sss_esc="Subsurface Scale", sss_radio="Subsurface Radius", aniso="Anisotropic", aniso_rot="Anisotropic Rotation", tan="Tangent", emi="Emission Color", emi_f="Emission Strength", esp="Specular IOR Level", alfa="Alpha")
        for k, v in kw.items(): s.en(s.p.inputs[nom[k]], v)
        return s
    def coord(s, esc=(1, 1, 1), rot=(0, 0, 0), loc=(0, 0, 0), de="Object"): return s.n("Mapping", {"Vector": s.tc.outputs[de], "Scale": esc, "Rotation": [rad(a) for a in rot], "Location": loc}).outputs[0]
    def ruido(s, esc=5, det=4, rug=.5, dist=0, vec=None, sal=0): return s.n("TexNoise", {"Vector": vec or s.coord(), "Scale": esc, "Detail": det, "Roughness": rug, "Distortion": dist}).outputs[sal]
    def rampa(s, x, de0, de1, a0, a1, suave=True): return s.n("MapRange", {"Value": x, "From Min": de0, "From Max": de1, "To Min": a0, "To Max": a1}, interpolation_type="SMOOTHSTEP" if suave else "LINEAR").outputs[0]
    def mezcla(s, f, a, b, modo="MIX"): x = s.n("Mix", data_type="RGBA", blend_type=modo); s.en(x.inputs[0], f); s.en(x.inputs[6], a if not isinstance(a, str) else lin(a)); s.en(x.inputs[7], b if not isinstance(b, str) else lin(b)); return x.outputs[2]
    def op(s, o, a, b=0): x = s.n("Math", operation=o); s.en(x.inputs[0], a); s.en(x.inputs[1], b); return x.outputs[0]
    def relieve(s, h, fuerza=.1, dist=.01, normal=None): x = s.n("Bump", {"Height": h, "Strength": fuerza, "Distance": dist}); s.en(x.inputs["Normal"], normal) if normal else None; return x.outputs[0]
    def bisel(s, r=.02, mu=4): return s.n("Bevel", {"Radius": r}, samples=mu).outputs[0]
    def borde(s, r=.03, mu=4):   # 1 en las aristas, 0 en las caras: sirve para desgaste
        g = s.n("NewGeometry"); d = s.n("VectorMath", {0: s.bisel(r, mu), 1: g.outputs["Normal"]}, operation="DOT_PRODUCT"); return s.rampa(d.outputs["Value"], .999, .93, 0, 1)
    def rayas(s, esc=40, cuanto=.5, semilla=0, vec=None):   # rayones finos al azar en varias direcciones
        t = None
        for i, g in enumerate((17, 71, 128, 160)):
            v = s.n("Mapping", {"Vector": vec or s.tc.outputs["Object"], "Rotation": (rad(g * 1.3 + semilla), rad(g * .7), rad(g)), "Scale": (1, .02, 1)}).outputs[0]; x = s.ruido(esc, 2, .5, 0, v); l = s.rampa(x, .5 + .17 * cuanto ** -.2, .5 + .20 * cuanto ** -.2, 0, 1); t = l if t is None else s.op("MAXIMUM", t, l)
        return t
    def imagen(s, ruta, vec, color=True, caja_=0): im = bpy.data.images.load(str(ruta), check_existing=True); x = s.n("TexImage", {"Vector": vec}, image=im); im.colorspace_settings.name = "sRGB" if color else "Non-Color"; x.projection = "BOX" if caja_ else "FLAT"; x.projection_blend = caja_; return x.outputs[0]

def metal(nombre="zincado", c0=(.62, .64, .67), c1=(.74, .76, .79), rug=(.23, .34), esc=1.0, bisel=.018, rayado=.35, golpe=.05, grano=.04, polvo=.0, desgaste=None, capa=0, mt=1.0):
    """Metal genérico con manchas, microrayas, golpes leves y brillo en las aristas."""
    M = Mat(nombre); v = M.coord((esc,) * 3); a = M.ruido(1.1, 6, .7, .2, v); b = M.ruido(16, 5, .7, 0, v); g = M.ruido(170, 2, .6, 0, v); col = M.mezcla(M.rampa(a, .35, .68, 0, 1), c0 + (1,), c1 + (1,)); r = M.rampa(M.op("ADD", M.op("MULTIPLY", a, .4), M.op("MULTIPLY", b, .6)), .34, .66, *rug)
    if rayado: y = M.rayas(26 * esc, rayado); r = M.op("ADD", r, M.op("MULTIPLY", y, .16))
    if desgaste: w = M.op("MULTIPLY", M.borde(bisel * 2.2), M.rampa(b, .38, .62, .15, 1)); w = M.op("MAXIMUM", w, M.op("MULTIPLY", M.rampa(M.n("Attribute", attribute_name="marca").outputs["Fac"], .55, .95, 0, 1), M.rampa(b, .30, .55, .55, 1))); col = M.mezcla(w, col, desgaste + (1,)); r = M.op("SUBTRACT", r, M.op("MULTIPLY", w, .10))
    n = M.relieve(b, golpe, .05, M.bisel(bisel)); n = M.relieve(g, grano, .006, n)
    if rayado: n = M.relieve(y, .10, -.003, n)
    if polvo: ao = M.n("AmbientOcclusion", {"Distance": .5}, samples=3).outputs["AO"]; f = M.op("MULTIPLY", M.rampa(ao, .75, .25, 0, 1), polvo); col = M.mezcla(f, col, (.20, .17, .14, 1)); r = M.op("ADD", r, M.op("MULTIPLY", f, .4)); mt = M.op("SUBTRACT", mt, M.op("MULTIPLY", f, .8))
    M.set(color=col, metal=mt, rug=r, normal=n)
    if capa: M.set(capa=capa, capa_rug=.14, capa_normal=n)
    return M.m
def zincado(**k): return metal(**{**dict(nombre="zincado"), **k})
def negro(**k): return metal(**{**dict(nombre="pavonado", c0=(.020, .021, .023), c1=(.050, .051, .054), rug=(.30, .52), rayado=.25, golpe=.09, grano=.10, desgaste=(.20, .20, .21), capa=.18, mt=.85), **k})
def galvanizado(**k):   # galvanizado en caliente, mate y con flor de zinc
    M = Mat("galvanizado"); v = M.coord((k.get("esc", 1),) * 3); vo = M.n("TexVoronoi", {"Vector": v, "Scale": 5.5, "Randomness": 1}); f = M.n("SeparateColor", {0: vo.outputs["Color"]}).outputs[0]; a = M.ruido(2.2, 5, .6, .3, v); g = M.ruido(70, 3, .6, 0, v); c = M.mezcla(M.op("ADD", M.op("MULTIPLY", f, .45), M.op("MULTIPLY", a, .6)), (.36, .38, .40, 1), (.66, .68, .70, 1)); r = M.rampa(M.op("ADD", M.op("MULTIPLY", f, .4), M.op("MULTIPLY", a, .6)), .25, .75, .34, .60); n = M.relieve(a, .16, .05, M.bisel(.02)); n = M.relieve(g, .10, .008, n); M.set(color=c, metal=1.0, rug=r, normal=n); return M.m
def pintura(color="#9d0b0c", rug=.42, piel=.10, capa=0, polvo=.35, esc=1.0, raspon=.0, nombre="pintura", bisel=.03):
    """Pintura industrial: piel de naranja, polvo en los rincones y raspones leves."""
    M = Mat(nombre); v = M.coord((esc,) * 3); a = M.ruido(.9, 6, .62, .2, v); p = M.ruido(38, 2, .5, 0, v); c = lin(color); col = M.mezcla(M.rampa(a, .32, .70, 0, 1), tuple(x * .90 for x in c[:3]) + (1,), tuple(min(1, x * 1.06) for x in c[:3]) + (1,)); r = M.rampa(a, .3, .7, rug - .07, rug + .10); n = M.relieve(p, piel, .012, M.bisel(bisel)); n = M.relieve(M.ruido(3, 5, .6, 0, v), .05, .08, n)
    if raspon: y = M.op("MULTIPLY", M.rayas(9 * esc, raspon, 5), M.rampa(a, .45, .6, .2, 1)); col = M.mezcla(M.op("MULTIPLY", y, .7), col, tuple(min(1, x * .5 + .16) for x in c[:3]) + (1,)); r = M.op("ADD", r, M.op("MULTIPLY", y, .15))
    if polvo: d = M.ruido(14, 8, .72, .1, v); ao = M.n("AmbientOcclusion", {"Distance": .8}, samples=3).outputs["AO"]; f = M.op("MULTIPLY", M.op("ADD", M.rampa(ao, .85, .35, 0, .9), M.rampa(d, .56, .74, 0, .5)), polvo); col = M.mezcla(f, col, (.32, .27, .22, 1)); r = M.op("ADD", r, M.op("MULTIPLY", f, .35))
    M.set(color=col, rug=r, normal=n)
    if capa: M.set(capa=capa, capa_rug=.12)
    return M.m
def concreto(c0="#8d8a85", c1="#b9b6b0", esc=1.0, poros=.6, rug=.82, relieve=.35, nombre="concreto"):
    M = Mat(nombre); v = M.coord((esc,) * 3); a = M.ruido(.35, 8, .62, .35, v); b = M.ruido(3.2, 8, .68, .1, v); g = M.ruido(55, 3, .7, 0, v); col = M.mezcla(M.rampa(M.op("ADD", M.op("MULTIPLY", a, .6), M.op("MULTIPLY", b, .4)), .36, .64, 0, 1), c0, c1); vo = M.n("TexVoronoi", {"Vector": v, "Scale": 3.4, "Randomness": 1}); po = M.op("MULTIPLY", M.rampa(vo.outputs["Distance"], .10, .045, 0, 1), M.rampa(M.ruido(1.1, 2, .5, 0, v), .50, .60, 0, poros)); col = M.mezcla(M.op("MULTIPLY", po, .55), col, (.10, .095, .09, 1)); col = M.mezcla(M.rampa(g, .60, .78, 0, .25), col, (.62, .60, .57, 1)); n = M.relieve(b, relieve, .06); n = M.relieve(g, relieve * .6, .012, n); n = M.relieve(po, .8, -.10, n); M.set(color=col, rug=M.rampa(b, .3, .7, rug - .10, rug + .10), normal=n, esp=.35); return M.m
def textura(carpeta, esc=.1, rot=0, brillo=1.0, sat=1.0, tinte=None, rug=(0, 1), rel=.8, de="Object", caja_=.15, eje=(0, 0, 0), nombre=None, contraste=1.0):
    """Material PBR a partir de fotos (color, rugosidad y normal)."""
    D = INS / "tex" / carpeta; f = lambda *q: next((x for x in sorted(D.iterdir()) if any(k in x.name.lower() for k in q)), None); M = Mat(nombre or carpeta); v = M.coord((esc,) * 3, (eje[0], eje[1], eje[2] + rot), de=de); c = M.imagen(f("color", "diff", "basecolor"), v, True, caja_)
    if tinte: bw = M.n("RGBToBW", {0: c}).outputs[0]; x = M.n("ValToRGB", {0: bw}); e = x.color_ramp.elements; e[0].position, e[0].color = tinte[0][0], lin(tinte[0][1]); e[1].position, e[1].color = tinte[-1][0], lin(tinte[-1][1]); [setattr(e.new(p), "color", lin(h)) for p, h in tinte[1:-1]]; c = x.outputs[0]
    c = M.n("HueSaturation", {"Color": c, "Saturation": sat, "Value": brillo}).outputs[0]
    if contraste != 1: c = M.n("BrightContrast", {0: c, "Contrast": contraste - 1}).outputs[0]
    r = M.rampa(M.n("SeparateColor", {0: M.imagen(f("rough"), v, False, caja_)}).outputs[0], 0, 1, *rug, suave=False); nm = M.n("NormalMap", {"Color": M.imagen(f("nor"), v, False, caja_), "Strength": rel}).outputs[0] if caja_ == 0 else M.relieve(M.n("RGBToBW", {0: M.imagen(f("color", "diff", "basecolor"), v, False, caja_)}).outputs[0], .35 * rel, .03, M.bisel(.03)); M.set(color=c, rug=r, normal=nm); return M.m
def papel(img=None, color="#f3f1ea", uv=True):
    M = Mat("papel"); n = M.relieve(M.ruido(90, 4, .7), .05, .004); c = M.imagen(img, M.tc.outputs["UV"]) if img else lin(color); M.set(color=c, rug=.72, normal=n, esp=.3); return M.m
def emisor(color=(1, 1, 1), f=1.0): M = Mat("luz"); M.set(color=(0, 0, 0, 1), emi=tuple(color) + (1,), emi_f=f, esp=0); return M.m

def chispas(origen, n, dir, cono, vel, g=9.0, seg=11, r=(.010, .024), tiempo=(.02, 1.0), largo=(.05, .16), f=60, semilla=1, rebote=True, piso=0, arrastre=.9):
    """Chispas de esmeril: trayectorias balísticas con freno y rebote, dibujadas como trazos de exposición larga."""
    R = np.random.RandomState(semilla); D = Vector(dir).normalized(); q = D.to_track_quat("Z", "Y"); V, F, T = [], [], []; A = np.array([0, .5, 1, 1.5]) * np.pi
    for i in range(n):
        a = rad(cono) * R.rand() ** .7; b = 2 * math.pi * R.rand(); d = q @ Vector((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a))); v = np.array(d) * R.uniform(*vel); x = np.array(origen, float); t0 = tiempo[0] + (tiempo[1] - tiempo[0]) * R.rand() ** 1.5; L = R.uniform(*largo) * (1 + .8 * (R.rand() < .15)); dt = L / (seg - 1); t = 0; P = []; n0 = int(t0 / .01)
        def paso(x, v, h):
            v = v * (1 - arrastre * h); v[2] -= g * h; x = x + v * h
            if rebote and x[2] < piso + .02 and v[2] < 0: x[2] = piso + .02; v = v * np.array([.65, .65, -.38]) + R.normal(0, .5, 3) * np.array([1, 1, .3])
            return x, v
        for _ in range(n0): x, v = paso(x, v, .01)
        for _ in range(seg): P.append(x.copy()); x, v = paso(x, v, dt)
        P = np.array(P); tg = np.gradient(P, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None] + 1e-9; u = np.cross(tg, (0, 1, .1)); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-9; w = np.cross(tg, u); rr = R.uniform(*r) * np.sin(np.linspace(.12, math.pi * .98, seg)) ** .7; k = len(V) * 1; base = sum(len(z) for z in V); V.append((P[:, None] + rr[:, None, None] * (np.cos(A)[None, :, None] * u[:, None] + np.sin(A)[None, :, None] * w[:, None])).reshape(-1, 3)); F.append(rejilla(seg, 4, False, True) + base); T.append(np.repeat(np.clip(1.05 - (t0 + np.linspace(0, L, seg)) / (tiempo[1] + .25) + R.uniform(-.12, .12), .02, 1), 4))
    M = Mat("chispa"); at = M.n("Attribute", attribute_name="temp").outputs["Fac"]; x = M.n("ValToRGB", {0: at}); e = x.color_ramp.elements; e[0].position, e[0].color = 0, (.9, .10, .01, 1); e[1].position, e[1].color = 1, (1, .80, .42, 1); m = e.new(.45); m.color = (1, .34, .06, 1); M.set(color=(0, 0, 0, 1), esp=0, emi=x.outputs[0], emi_f=M.op("MULTIPLY", M.op("POWER", at, 1.4), f)); M.m.cycles.emission_sampling = "NONE"
    o = malla(np.concatenate(V), np.concatenate(F), M.m, "chispas", 180); at = o.data.attributes.new("temp", "FLOAT", "POINT"); at.data.foreach_set("value", np.concatenate(T).astype(np.float32)); o.visible_shadow = False; o.visible_diffuse = False; return o
def gobo(img, x0, x1, z0, z1, y):   # silueta que solo hace sombra
    M = bpy.data.materials.new("gobo"); M.use_nodes = True; t = M.node_tree; t.nodes.clear(); im = bpy.data.images.load(str(img)); im.colorspace_settings.name = "Non-Color"; tx = t.nodes.new("ShaderNodeTexImage"); tx.image = im; tx.extension = "CLIP"; a = t.nodes.new("ShaderNodeBsdfTransparent"); b = t.nodes.new("ShaderNodeBsdfDiffuse"); b.inputs[0].default_value = (0, 0, 0, 1); m = t.nodes.new("ShaderNodeMixShader"); s = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(tx.outputs[0], m.inputs[0]); t.links.new(a.outputs[0], m.inputs[1]); t.links.new(b.outputs[0], m.inputs[2]); t.links.new(m.outputs[0], s.inputs[0])
    o = malla([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], np.array([[0, 1, 2, 3]]), M, "gobo", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False; return o

# ---------------------------------------------------------------- luces, cámara y revelado
def softbox(pos, mira, w, h, f, color=(1, 1, 1), borde=.45, visible=False, solo_brillo=False):
    """Caja de luz con caída hacia los bordes, como las de estudio (se ve bonita reflejada en el metal)."""
    M = bpy.data.materials.new("softbox"); M.use_nodes = True; t = M.node_tree; t.nodes.clear(); tc = t.nodes.new("ShaderNodeTexCoord"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (-1, -1, 0); mp.inputs["Scale"].default_value = (2, 2, 0); gr = t.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "QUADRATIC_SPHERE"; rm = t.nodes.new("ShaderNodeMapRange"); rm.inputs[1].default_value = 0; rm.inputs[2].default_value = .5; rm.inputs[3].default_value = f * (1 - borde); rm.inputs[4].default_value = f * (1 + borde * .4); em = t.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = tuple(color) + (1,); ge = t.nodes.new("ShaderNodeNewGeometry"); mx = t.nodes.new("ShaderNodeMixShader"); tr = t.nodes.new("ShaderNodeBsdfTransparent"); sa = t.nodes.new("ShaderNodeOutputMaterial"); L = t.links
    L.new(tc.outputs["UV"], mp.inputs[0]); L.new(mp.outputs[0], gr.inputs[0]); L.new(gr.outputs[1], rm.inputs[0]); L.new(rm.outputs[0], em.inputs[1]); L.new(ge.outputs["Backfacing"], mx.inputs[0]); L.new(em.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], sa.inputs[0])
    o = malla([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], np.array([[0, 1, 2, 3]]), M, "softbox", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); d = (Vector(mira) - Vector(pos)); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.location = pos; o.visible_camera = visible; o.visible_shadow = False
    if solo_brillo: o.visible_diffuse = False
    return o
def bandera(pos, mira, w, h):   # cartón negro para recortar reflejos
    M = Mat("bandera"); M.set(color=(0, 0, 0, 1), rug=1, esp=0); o = malla([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], np.array([[0, 1, 2, 3]]), M.m, "bandera"); d = Vector(mira) - Vector(pos); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.location = pos; o.visible_camera = False; return o
def sol(mira_desde, f, tam=.6, color=(1, 1, 1)): l = bpy.data.lights.new("sol", "SUN"); l.energy = f; l.angle = rad(tam); l.color = color; o = bpy.data.objects.new("sol", l); bpy.context.collection.objects.link(o); o.rotation_euler = (-Vector(mira_desde)).to_track_quat("-Z", "Y").to_euler(); return o
def foco(pos, mira, f, r=.2, ang=40, mezcla=.4, color=(1, 1, 1)): l = bpy.data.lights.new("foco", "SPOT"); l.energy = f; l.shadow_soft_size = r; l.spot_size = rad(ang); l.spot_blend = mezcla; l.color = color; o = bpy.data.objects.new("foco", l); bpy.context.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector(mira) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); return o
def ambiente(hdri=None, f=.3, rot=0, fondo=None, tinte=None, sat=1.0, fondo_f=None):
    """HDRI para iluminar; `fondo` es el color que ve la cámara (None deja ver el HDRI)."""
    s = bpy.context.scene; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes["Background"]; L = t.links
    if hdri:
        r = INS / "hdri" / hdri; r = r if r.exists() else pathlib.Path(bpy.utils.resource_path("LOCAL")) / "datafiles/studiolights/world" / hdri; e = t.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(str(r)); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, rad(rot)); tc = t.nodes.new("ShaderNodeTexCoord"); hs = t.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat; L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], e.inputs[0]); L.new(e.outputs[0], hs.inputs["Color"]); L.new(hs.outputs[0], bg.inputs[0])
        if tinte: mu = t.nodes.new("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1; L.new(hs.outputs[0], mu.inputs[6]); mu.inputs[7].default_value = tuple(tinte) + (1,); L.new(mu.outputs[2], bg.inputs[0])
    else: bg.inputs[0].default_value = lin(tinte or (1, 1, 1))
    bg.inputs[1].default_value = f
    if fondo is not None or fondo_f is not None:
        lp = t.nodes.new("ShaderNodeLightPath"); b2 = t.nodes.new("ShaderNodeBackground"); mx = t.nodes.new("ShaderNodeMixShader"); out = t.nodes["World Output"]; b2.inputs[1].default_value = fondo_f or 1
        if fondo is not None: b2.inputs[0].default_value = lin(fondo)
        else: L.new(hs.outputs[0], b2.inputs[0])
        L.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); L.new(bg.outputs[0], mx.inputs[1]); L.new(b2.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
def camara(pos, mira, lente=85, f=None, foco_en=None, giro=0, desplaza=(0, 0)):
    """Cámara de formato completo. f = diafragma (con la escala 1 = 1 cm)."""
    s = bpy.context.scene; c = bpy.data.cameras.new("cam"); c.lens = lente; c.sensor_width = 36; c.sensor_fit = "HORIZONTAL"; c.shift_x, c.shift_y = desplaza; o = bpy.data.objects.new("cam", c); bpy.context.collection.objects.link(o); s.camera = o; o.location = pos; q = (Vector(mira) - Vector(pos)).to_track_quat("-Z", "Y"); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q @ Matrix.Rotation(rad(giro), 3, "Z").to_quaternion(); c.clip_end = 5000; c.clip_start = .01
    if f: c.dof.use_dof = True; c.dof.aperture_fstop = f / 100; c.dof.focus_distance = (Vector(foco_en if foco_en is not None else mira) - Vector(pos)).dot((Vector(mira) - Vector(pos)).normalized()); c.dof.aperture_blades = 9; c.dof.aperture_rotation = .3
    return o
PUNTOS = {}
def punto(nombre, p): PUNTOS[nombre] = Vector(p)   # punto 3D que luego se usa para colocar rótulos
def revela(salida, ancho=1440, muestras=192, alto=None, exposicion=0, look="AgX - Medium High Contrast", rebotes=8, umbral=.018, volumen=False, vista="AgX"):
    s = bpy.context.scene; r = s.render; r.engine = "CYCLES"; cy = s.cycles; cy.device = "CPU"; cy.samples = muestras; cy.use_adaptive_sampling = True; cy.adaptive_threshold = umbral; cy.adaptive_min_samples = min(32, muestras); cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"; cy.denoising_prefilter = "ACCURATE"; cy.max_bounces = rebotes; cy.diffuse_bounces = 3; cy.glossy_bounces = 5; cy.transmission_bounces = 10; cy.transparent_max_bounces = 12; cy.volume_bounces = 1 if volumen else 0; cy.sample_clamp_indirect = 6; cy.blur_glossy = .6; cy.caustics_reflective = False; cy.caustics_refractive = False; cy.use_light_tree = True; r.use_persistent_data = False; cy.pixel_filter_type = "BLACKMAN_HARRIS"; cy.filter_width = 1.4
    r.resolution_x = ancho; r.resolution_y = alto or ancho * 5 // 4; r.resolution_percentage = 100; r.threads_mode = "FIXED"; r.threads = int(os.environ.get("HILOS", os.cpu_count())); s.view_settings.view_transform = vista; s.view_settings.look = look; s.view_settings.exposure = exposicion; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "16"; r.filepath = str(salida)
    if os.environ.get("RECORTE"): x0, y0, x1, y1 = map(float, os.environ["RECORTE"].split(",")); r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0   # solo un pedazo, para probar rápido
    bpy.ops.render.render(write_still=True)
    if PUNTOS:
        import json; from bpy_extras.object_utils import world_to_camera_view as wv
        json.dump({k: [round(wv(s, s.camera, p).x, 5), round(1 - wv(s, s.camera, p).y, 5)] for k, p in PUNTOS.items()}, open(str(salida)[:-4] + ".json", "w"))
