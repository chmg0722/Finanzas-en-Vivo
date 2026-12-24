"""Logo oficial (el archivo que mandó el dueño, en logo-nuevo/): logo(escala, color_letras, color_mg) -> imagen RGBA de 1830x440 por escala.
Las medidas del lienzo son las de siempre: las letras empiezan en x=33 y el MG en x=1439."""
import pathlib
from PIL import Image
import numpy as np
ROJO=(187,1,1); F=pathlib.Path(__file__).resolve().parent/"logo-nuevo/logo-fondo-oscuro.png"
def logo(k,letras=(255,255,255),rojo=ROJO,fuente=None):
    a=np.asarray(Image.open(F).convert("RGBA"))[...,3]; h,w=a.shape; o=np.zeros((h,w,4),"uint8"); o[...,:3]=np.where((np.arange(w)>2972)[None,:,None],rojo,letras); o[...,3]=a
    e=1788/3830*k; im=Image.fromarray(o).resize((round(w*e),round(h*e)),Image.LANCZOS); c=Image.new("RGBA",(int(1830*k),int(440*k)),tuple(letras)+(0,)); c.paste(im,(round(33*k-4*e),round(34*k-4*e))); return c
