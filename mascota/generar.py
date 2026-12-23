"""Genera a Don Tornillo (SVG) con poses y expresiones intercambiables."""
import base64, pathlib, sys
OUT = pathlib.Path(__file__).parent
K, RED, RED2, MAR, INK = "#2a0a0b", "#cd0606", "#9a0709", "#52060a", "#1a1e1d"
SK, SK2, SHIRT, SHIRT2 = "#e3a676", "#c98556", "#f6efe4", "#ddd0bf"
HAIR, HAIR2, ST, ST2, ST3 = "#6b5c57", "#8d7f79", "#b9c2c6", "#8b969b", "#e3e9eb"
O = f'stroke="{K}" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"'

def logo(cx, cy, w):
    """Emblema MG rojo (versión de diciembre 2026), calcado a vector."""
    k = w / 1051
    return (f'<g fill="{RED}" transform="translate({cx-w/2:.1f} {cy-452*k:.1f}) scale({k:.4f}) translate(-80 -78)">'
      '<path d="M80 115L112 78H228L322 177H368L460 95H593V765L565 787V978L452 877V330L418 327 347 398 270 330 233 340V475L380 625V788L80 527Z"/>'
      '<path d="M636 98H1131V236H774V638L808 650 942 516 934 480H863V342H1131V548L660 981 565 978V787L636 797Z"/></g>')

def caps(ls, extra=""):
    """Cápsulas unidas con un solo contorno."""
    a = "".join(f'<path d="{d}" stroke="{K}" stroke-width="{w+15}"/>' for d, w in ls)
    b = "".join(f'<path d="{d}" stroke="{SK}" stroke-width="{w}"/>' for d, w in ls)
    return f'<g fill="none" stroke-linecap="round" stroke-linejoin="round">{a}{b}{extra}</g>'

def crease(*ds):
    return "".join(f'<path d="{d}" stroke="{SK2}" stroke-width="6"/>' for d in ds)

PALM = ("M-14 -30L-14 -52M14 -30L14 -52M-14 -30H14M-14 -52H14", 42)
def hand(kind, x, y, rot=0, flip=1):
    if kind == "open":
        g = caps([PALM, ("M-26 -62L-42 -108", 23), ("M-9 -66L-14 -124", 24), ("M10 -66L16 -122", 24),
                  ("M27 -60L43 -102", 22), ("M24 -26L62 -56", 25)], crease("M-16 -30Q2 -20 14 -38"))
    elif kind == "thumb":
        g = caps([PALM, ("M-20 -56L-22 -112", 30)], crease("M4 -58H32", "M4 -42H34", "M4 -26H32"))
    elif kind == "point":
        g = caps([PALM, ("M-18 -60L-20 -132", 25)], crease("M4 -66V-44", "M20 -64V-44", "M-28 -34Q-8 -22 8 -36"))
    else:
        g = caps([PALM], crease("M-8 -66H26", "M-8 -50H30", "M-8 -34H30", "M-8 -18H26"))
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({flip} 1)">{g}</g>'

def arm(s, e, w, h, rot=0, flip=1, bend=None):
    (sx, sy), (ex, ey), (wx, wy) = s, e, w
    f, u = f"M{ex} {ey}L{wx} {wy}", f"M{sx} {sy}L{ex} {ey}"
    dx, dy = wx-ex, wy-ey; L = (dx*dx+dy*dy)**.5; cx, cy = ex+dx/L*30, ey+dy/L*30
    px, py = -dy/L*40, dx/L*40
    return (f'<g fill="none" stroke-linecap="round"><path d="{f}" stroke="{K}" stroke-width="73"/><path d="{f}" stroke="{SK}" stroke-width="57"/></g>'
      + hand(h, wx, wy, rot, flip) +
      f'<g fill="none" stroke-linecap="round"><path d="{u}" stroke="{K}" stroke-width="98"/><path d="{u}" stroke="{SHIRT}" stroke-width="82"/></g>'
      f'<path d="M{cx-px:.0f} {cy-py:.0f}L{cx+px:.0f} {cy+py:.0f}" stroke="{K}" stroke-width="38" stroke-linecap="round"/>'
      f'<path d="M{cx-px:.0f} {cy-py:.0f}L{cx+px:.0f} {cy+py:.0f}" stroke="{SHIRT2}" stroke-width="23" stroke-linecap="round"/>')

def screw(x, y, L, r=30, rot=0, sw=8):
    """Tornillo hexagonal; (x,y) = centro de la cabeza, apunta hacia abajo."""
    o = f'stroke="{K}" stroke-width="{sw}" stroke-linejoin="round"'
    t = "".join(f'<path d="M{-r*1.12:.1f} {i+r*.42:.1f}L{r*1.12:.1f} {i:.1f}" stroke="{K}" stroke-width="{sw*.8}" stroke-linecap="round"/>'
                for i in [r*1.9+k*r*.72 for k in range(int((L-r*4)/(r*.72)))])
    return (f'<g transform="translate({x} {y}) rotate({rot})"><path d="M{-r} {r*.6}H{r}V{L-r*1.7}L0 {L}L{-r} {L-r*1.7}Z" fill="{ST}" {o}/>'
      f'<path d="M{r*.25} {r}H{r*.8}V{L-r*1.8}L{r*.25} {L-r*.9}Z" fill="{ST2}"/>{t}'
      f'<rect x="{-r*2}" y="{r*.55}" width="{r*4}" height="{r*.5}" rx="{r*.25}" fill="{ST2}" {o}/>'
      f'<path d="M{-r*1.65} {-r*.7}L{-r*1.3} {-r}H{r*1.3}L{r*1.65} {-r*.7}V{r*.55}H{-r*1.65}Z" fill="{ST}" {o}/>'
      f'<path d="M{-r*.75} {-r*.9}H{r*.75}V{r*.45}H{-r*.75}Z" fill="{ST3}"/><path d="M{-r*.75} {-r*.95}V{r*.5}M{r*.75} {-r*.95}V{r*.5}" {o} fill="none"/></g>')

def eye(x, mode, look):
    if mode == "wink": return f'<path d="M{x-32} 396Q{x} 362 {x+32} 396" fill="none" {O} stroke-width="11"/>'
    ry = {"wide": 44, "half": 31}.get(mode, 38); lx, ly = look
    return (f'<ellipse cx="{x}" cy="386" rx="32" ry="{ry}" fill="#fff" {O} stroke-width="7"/>'
      f'<circle cx="{x+lx}" cy="{388+ly}" r="19" fill="#4a2413"/><circle cx="{x+lx}" cy="{388+ly}" r="11" fill="#1b0b06"/><circle cx="{x+lx+7}" cy="{380+ly}" r="7" fill="#fff"/>')

FACES = {  # ojos izq/der, mirada, cejas (dy izq, dy der, inclinación), boca
 "feliz": ("n", "n", (3, 0), (0, 0, 0), "smile"),   "hablando": ("n", "n", (0, 0), (-6, -6, 0), "talk"),
 "guino": ("n", "wink", (4, 0), (-10, 8, 0), "smile"), "pensando": ("half", "half", (10, -10), (8, -16, 6), "side"),
 "sorpresa": ("wide", "wide", (0, 0), (-20, -20, 0), "o"), "celebra": ("wink", "wink", (0, 0), (-8, -8, 0), "big")}
MOUTH = {
 "smile": f'<path d="M394 504Q450 578 506 504Q450 520 394 504Z" fill="#6d1218" {O} stroke-width="7"/>',
 "talk": f'<path d="M408 502Q450 514 492 502Q490 558 450 558Q410 558 408 502Z" fill="#6d1218" {O} stroke-width="7"/><path d="M426 543Q450 526 474 543Q464 554 450 554Q436 554 426 543Z" fill="#e8686a"/>',
 "big": f'<path d="M388 500Q450 516 512 500Q506 564 450 564Q394 564 388 500Z" fill="#6d1218" {O} stroke-width="7"/><path d="M400 506Q450 520 500 506L496 520Q450 532 404 520Z" fill="#fff"/><path d="M424 550Q450 530 476 550Q464 560 450 560Q436 560 424 550Z" fill="#e8686a"/>',
 "o": f'<ellipse cx="450" cy="531" rx="21" ry="25" fill="#6d1218" {O} stroke-width="7"/>',
 "side": f'<path d="M428 528Q458 534 484 516" fill="none" {O}/>'}

def head(face="feliz"):
    l, r, look, (bl, br, tilt), m = FACES[face]
    s = f'<g><ellipse cx="282" cy="412" rx="34" ry="44" fill="{SK}" {O}/><path d="M270 396Q286 410 272 430" fill="none" stroke="{SK2}" stroke-width="7" stroke-linecap="round"/>'
    s += f'<ellipse cx="618" cy="412" rx="34" ry="44" fill="{SK}" {O}/><path d="M630 396Q614 410 628 430" fill="none" stroke="{SK2}" stroke-width="7" stroke-linecap="round"/>'
    s += f'<path d="M288 300V430C288 532 360 588 450 588C540 588 612 532 612 430V300Z" fill="{SK}" {O}/>'
    s += f'<path d="M292 430C292 528 362 584 450 584C538 584 608 528 608 430C590 510 540 552 450 552C360 552 310 510 292 430Z" fill="{SK2}" opacity=".55"/>'
    s += f'<path d="M292 290H608V330Q450 276 292 330Z" fill="{SK2}" opacity=".7"/>'
    for sg in (1, -1):  # patillas canosas
        s += f'<g transform="translate({0 if sg==1 else 900} 0) scale({sg} 1)"><path d="M288 294H326Q322 372 312 418Q304 440 290 436Z" fill="{HAIR}" {O} stroke-width="7"/><path d="M299 340Q301 380 298 414" stroke="{HAIR2}" stroke-width="7" fill="none" stroke-linecap="round"/></g>'
    s += '<ellipse cx="342" cy="458" rx="27" ry="19" fill="#d9694e" opacity=".45"/><ellipse cx="558" cy="458" rx="27" ry="19" fill="#d9694e" opacity=".45"/>'
    s += eye(386, l, look) + eye(514, r, look)
    s += f'<path d="M346 {338+bl+tilt}Q384 {316+bl} 424 {336+bl}" fill="none" stroke="{HAIR}" stroke-width="19" stroke-linecap="round"/><path d="M476 {336+br}Q516 {316+br} 554 {338+br-tilt}" fill="none" stroke="{HAIR}" stroke-width="19" stroke-linecap="round"/>'
    s += MOUTH[m]
    s += f'<path d="M450 462C420 446 384 456 362 482C350 497 334 498 322 490C330 520 372 530 408 518C428 512 442 504 450 494C458 504 472 512 492 518C528 530 570 520 578 490C566 498 550 497 538 482C516 456 480 446 450 462Z" fill="{HAIR}" {O}/>'
    s += f'<path d="M430 474Q396 474 376 500M470 474Q504 474 524 500M424 494Q408 506 392 508M476 494Q492 506 508 508" stroke="{HAIR2}" stroke-width="6" fill="none" stroke-linecap="round"/>'
    s += f'<path d="M424 414C396 424 398 468 430 466Q450 478 470 466C502 468 504 424 476 414Q450 392 424 414Z" fill="#dc9464" {O} stroke-width="7"/><ellipse cx="438" cy="428" rx="11" ry="7" fill="#f4c49c"/>'
    s += screw(694, 318, 128, 11, 66, 6)   # tornillo en la oreja
    s += '<g transform="translate(0 -20)">'   # casco
    s += f'<path d="M266 306C262 160 340 84 450 84C560 84 638 160 634 306Q450 250 266 306Z" fill="{RED}" {O}/>'
    s += f'<path d="M560 116C622 160 634 230 630 300Q606 292 574 286C584 220 580 160 560 116Z" fill="{RED2}"/>'
    s += '<path d="M302 236C306 182 332 142 368 122" stroke="#ef6a64" stroke-width="15" fill="none" stroke-linecap="round"/>'
    s += f'<path d="M408 92Q410 66 450 66Q490 66 492 92L486 120Q450 112 414 120Z" fill="{RED2}" {O}/>'
    s += f'<path d="M382 138H518Q526 138 526 146V204Q524 232 450 262Q376 232 374 204V146Q374 138 382 138Z" fill="#fff" {O} stroke-width="7"/>' + logo(450, 192, 92)
    s += f'<path d="M236 312Q240 292 266 286Q450 232 634 286Q660 292 664 312Q668 338 640 336Q450 284 260 336Q232 338 236 312Z" fill="{RED}" {O}/><path d="M262 304Q450 250 610 296" stroke="#ef6a64" stroke-width="8" fill="none" stroke-linecap="round"/></g></g>'
    return s

def body():
    s = ""
    for sg in (1, -1):
        s += (f'<g transform="translate({0 if sg==1 else 900} 0) scale({sg} 1)"><path d="M318 880H446V1088H330Z" fill="#46555f" {O}/><path d="M330 1062H446V1090H330Z" fill="#34414a" {O}/>'
              f'<path d="M332 1088H448V1150H276Q268 1108 332 1096Z" fill="#8a5630" {O}/><path d="M268 1144H452V1166H268Z" rx="6" fill="#3a2416" {O}/><path d="M352 1106L372 1122M378 1102L398 1118" {O} stroke-width="6"/></g>')
    s += f'<path d="M340 572C296 586 282 660 278 760C272 860 290 912 312 922H588C610 912 628 860 622 760C618 660 604 586 560 572Z" fill="{SHIRT}" {O}/>'
    s += f'<path d="M560 590C592 610 612 690 612 760C616 850 604 900 586 914H556C590 840 590 690 560 590Z" fill="{SHIRT2}"/>'
    s += f'<path d="M352 590L374 668M548 590L526 668" stroke="{K}" stroke-width="36"/><path d="M350 584L374 668M550 584L526 668" stroke="{RED}" stroke-width="21"/>'
    s += f'<path d="M362 652H538V742Q596 754 618 782Q622 900 602 984H298Q278 900 282 782Q304 754 362 742Z" fill="{INK}" {O}/>'
    s += f'<path d="M283 796Q300 768 362 756M617 796Q600 768 538 756" stroke="{RED}" stroke-width="9" fill="none"/><path d="M298 964H602" stroke="{RED}" stroke-width="13"/>'
    s += f'<path d="M394 668H506Q514 668 514 676V734Q512 762 450 788Q388 762 386 734V676Q386 668 394 668Z" fill="#fff" {O} stroke-width="7"/>' + logo(450, 722, 88)
    # bolsillo con llave y destornillador
    s += f'<path d="M388 866V826Q370 812 380 790L394 806 408 790Q420 812 404 826V866Z" fill="{ST}" {O} stroke-width="7"/><path d="M494 866V800Q494 788 506 788Q518 788 518 800V866Z" fill="{RED}" {O} stroke-width="7"/>'
    s += f'<path d="M342 850H558V916Q558 940 534 940H366Q342 940 342 916Z" fill="#2d3432" {O}/><path d="M450 854V936M352 866H548" stroke="#59635f" stroke-width="5" stroke-dasharray="12 9"/>'
    s += f'<path d="M388 590Q450 634 512 590L500 634 450 616 400 634Z" fill="{SHIRT2}" {O} stroke-width="7"/>'
    return s

SL, SR = (326, 640), (574, 640)
def sign(text):
    t = "".join(f'<text x="450" y="{y}" text-anchor="middle" font-family="Montserrat,Arial,sans-serif" font-weight="900" font-size="{fs}" fill="{c}">{w}</text>' for w, y, fs, c in text)
    return f'<rect x="196" y="664" width="508" height="236" rx="20" fill="{RED}" {O}/><rect x="216" y="684" width="468" height="196" rx="10" fill="#fff" stroke="{K}" stroke-width="5"/>{t}'
def pose(p, face=None, text=()):
    sh = '<ellipse cx="450" cy="1164" rx="240" ry="20" fill="#000" opacity=".14"/>'
    if p == "saludo":
        return sh + arm(SL, (206, 700), (150, 560), "open", -14, -1) + body() + head(face or "feliz") + screw(742, 590, 574, 38) + arm((588, 646), (660, 780), (722, 770), "fist", 60)
    if p == "pulgar":
        return sh + arm(SR, (706, 740), (640, 840), "fist", 215) + body() + arm((314, 646), (216, 770), (200, 660), "thumb", 0, -1) + head(face or "guino")
    if p == "senala":
        return sh + arm(SL, (212, 750), (276, 850), "fist", 145) + arm(SR, (706, 660), (800, 560), "point", 42) + body() + head(face or "hablando")
    if p == "piensa":
        return sh + body() + arm((314, 660), (318, 818), (520, 826), "fist", 90) + head(face or "pensando") + arm((586, 664), (660, 780), (560, 632), "fist", -40)
    if p == "letrero":
        return sh + arm((314, 640), (180, 720), (186, 806), "fist", 60) + arm((586, 640), (720, 720), (714, 806), "fist", -60, -1) + body() + sign(text) + hand("fist", 176, 806, 60) + hand("fist", 724, 806, -60, -1) + head(face or "feliz")
    if p == "celebra":
        return sh + arm(SL, (178, 590), (130, 450), "fist", -12) + arm(SR, (722, 590), (780, 450), "open", 14) + body() + head(face or "celebra")

VB = "0 40 900 1150"
def svg(inner, vb=VB): 
    w, h = vb.split()[2:]
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w}" height="{h}">{inner}</svg>'
POSES = ["saludo", "pulgar", "senala", "piensa", "letrero", "celebra"]
if __name__ == "__main__":
    (OUT/"svg").mkdir(exist_ok=True)
    for p in POSES: (OUT/f"svg/{p}.svg").write_text(svg(pose(p)))
    for f in FACES: (OUT/f"svg/cara_{f}.svg").write_text(svg(head(f), "220 50 500 556"))
