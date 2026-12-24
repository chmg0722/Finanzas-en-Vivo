"""Paquete para que ChatGPT revise un video. Uso: python3 revision.py video.mp4 "guion"  -> revision/NOMBRE-cuadros.jpg y NOMBRE-mensaje.txt"""
import sys,subprocess,pathlib,tempfile
from PIL import Image,ImageDraw,ImageFont
v=pathlib.Path(sys.argv[1]); guion=sys.argv[2]; H=pathlib.Path(__file__).resolve().parent; O=H/"revision"; O.mkdir(exist_ok=True)
d=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(v)],capture_output=True,text=True).stdout); n=20; w,h=360,640
f=ImageFont.truetype(str(H/"fuentes/Montserrat-SemiBold.ttf"),26); hoja=Image.new("RGB",(w*10,(h+44)*2),"white"); g=ImageDraw.Draw(hoja)
with tempfile.TemporaryDirectory() as T:
    P=[(i,.3+(d-.6)*i/(n-1)) for i in range(n)]; J=[subprocess.Popen(["ffmpeg","-v","error","-y","-ss",f"{t:.2f}","-i",str(v),"-frames:v","1","-vf",f"scale={w}:{h}",f"{T}/{i}.png"]) for i,t in P]; [j.wait() for j in J]
    for i,t in P: x,y=i%10*w,i//10*(h+44); hoja.paste(Image.open(f"{T}/{i}.png"),(x,y+44)); g.text((x+10,y+7),f"{t:.1f} s",font=f,fill=(20,20,20))
hoja.save(O/f"{v.stem}-cuadros.jpg",quality=90)
(O/f"{v.stem}-mensaje.txt").write_text(f"""Revise este video vertical para Reels de Tornillos y Servicios Ferreteros MG, de Costa Rica. Dura {d:.0f} segundos. La imagen trae 20 cuadros en orden, con el segundo de cada uno.

Guion que dice la mascota:
{guion}

Colores oficiales de la marca: rojo #BB0101, negro #14161A y blanco, con grises de apoyo. El verde solo marca la respuesta correcta. No proponga otros colores.

Dígame, con el segundo exacto y de lo más importante a lo menos importante:
1. Errores técnicos sobre tornillos, normas o números.
2. Faltas de ortografía o frases que no suenen naturales en Costa Rica (se trata de usted).
3. Textos tapados, pequeños, difíciles de leer o que duren muy poco.
4. Si los primeros 3 segundos enganchan y si alguna parte se siente lenta.
5. Los 3 cambios que más lo mejorarían.
Si algo ya está bien, no proponga cambiarlo.
""",encoding="utf-8"); print("listo",O)
