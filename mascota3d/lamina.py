"""Lámina con todas las imágenes del plan en una sola hoja: python3 lamina.py publicar/plan-2027/imagenes publicar/plan-2027/todas-las-imagenes.jpg"""
import sys, pathlib
from PIL import Image
from logo import logo
from paleta import BLANCO, NEGRO, rgb
I = sorted(pathlib.Path(sys.argv[1]).glob("*.jpg")); N = 5; w, h, s = 560, 700, 20; f = -(-(len(I) + 1) // N)
o = Image.new("RGB", (N * w + (N + 1) * s, f * h + (f + 1) * s), rgb(BLANCO))
for k, p in enumerate(I): o.paste(Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS), (s + k % N * (w + s), s + k // N * (h + s)))
L = logo(.25, letras=rgb(NEGRO)); k = len(I); x, y = s + k % N * (w + s), s + k // N * (h + s)   # último espacio: el logo oficial
o.paste(L, (x + (w - L.width) // 2, y + (h - L.height) // 2), L); o.save(sys.argv[2], quality=93, subsampling=0); print(len(I), o.size)
