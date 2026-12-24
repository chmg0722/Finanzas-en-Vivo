"""Mete "¡Y en barra lisa, grado cuarenta y sesenta!" en la voz del anuncio de pernos, antes de "Cortados". Uso: python3 ritmo_pernos.py && python3 barra_lisa.py"""
import json,subprocess,wave,pathlib,numpy as np
N=pathlib.Path(__file__).resolve().parent/"piezas-pernos"; SR=44100; VEL=1.08
def dec(p,af="anull"): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(p),"-af",af,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout,"f4").copy()
W=json.load(open(N/"words.json")); C=json.load(open(N/"chars.json")); assert W[29][0]=="Cortados,","la frase ya está puesta"
y=dec(N/"voz.wav"); x=dec(N/"voz-barra.mp3",f"atempo={VEL}"); al=json.load(open(N/"voz-barra.json"))["alignment"]; s="".join(al["characters"]); i,j=s.index("¡Y en"),s.index(" Cortados"); st,en=al["character_start_times_seconds"],al["character_end_times_seconds"]
def calla(v,a,b):   # el punto más silencioso entre a y b
    g=np.arange(a,b,.005); return float(min(g,key=lambda t:np.abs(v[int((t-.012)*SR):int((t+.012)*SR)]).mean()))
a=calla(x,st[i]/VEL-.25,st[i]/VEL+.02); b=calla(x,en[j-1]/VEL-.12,st[j+1]/VEL+.12); z=x[int(a*SR):int(b*SR)].copy(); f=200; z[:f]*=np.linspace(0,1,f); z[-f:]*=np.linspace(1,0,f); rms=lambda q:np.sqrt((q[np.abs(q)>.02]**2).mean()); z*=rms(y)/rms(z)
c=calla(y,W[29][1]-.22,W[29][1]+.01); g0,g1=.05,.10; L=g0+len(z)/SR+g1; n=int(c*SR); A,B=y[:n].copy(),y[n:].copy(); A[-f:]*=np.linspace(1,0,f); B[:f]*=np.linspace(0,1,f); y=np.concatenate([A,np.zeros(int(g0*SR),"f4"),z,np.zeros(int(g1*SR),"f4"),B])
m=lambda t:round(t/VEL-a+c+g0,3); I=[(s[k],m(st[k]),m(en[k])) for k in range(i,j)]; w=[]; k=i
for p in s[i:j].split(" "): w.append((p,m(st[k]))); k+=len(p)+1
d=W[29][1]-.03; C=[q for q in C if q[1]<d]+I+[(h,round(u+L,3),round(v+L,3)) for h,u,v in C if u>=d]; W=W[:29]+w+[(q,round(t+L,3)) for q,t in W[29:]]
json.dump(C,open(N/"chars.json","w")); json.dump(W,open(N/"words.json","w")); o=wave.open(str(N/"voz.wav"),"wb"); o.setparams((1,2,SR,0,"NONE","")); o.writeframes((np.clip(y,-1,1)*32767).astype("<i2").tobytes()); print("se agregan",round(L,2),"s; voz",len(y)/SR,W[26:40])
