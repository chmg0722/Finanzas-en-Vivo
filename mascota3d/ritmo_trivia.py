"""Voz y música de la trivia. Uso: python3 ritmo_trivia.py [CARPETA]"""
import sys,json,subprocess,wave,pathlib,numpy as np
H=pathlib.Path(__file__).resolve().parent; N=H/(sys.argv[1] if len(sys.argv)>1 else "piezas-trivia"); V=H/"piezas"; SR=44100; VEL=1.10; MAXP=.17
def dec(p,c,af="anull"): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(p),"-af",af,"-f","f32le","-ac",str(c),"-ar",str(SR),"-"],capture_output=True).stdout,"f4").reshape(-1,c).copy()
def wav(p,y): o=wave.open(str(p),"wb"); o.setparams((y.shape[1],2,SR,0,"NONE","")); o.writeframes((np.clip(y,-1,1)*32767).astype("<i2").tobytes())
x=dec(N/"voz.mp3",1,f"atempo={VEL}")[:,0]; al=json.load(open(N/"voz.json"))["alignment"]; C=[]; tag=False
for c,a,b in zip(al["characters"],al["character_start_times_seconds"],al["character_end_times_seconds"]):
    if c=="[": tag=True
    if not tag: C.append((c,a/VEL,b/VEL))
    if c=="]": tag=False
W=[];cur=None
for c,a,b in C+[(" ",0,0)]:
    if c==" ":
        if cur: W.append(cur)
        cur=None
    else: cur=(cur[0]+c,cur[1]) if cur else (c,a)
ix=lambda w:next(i for i,(q,_) in enumerate(W) if q.startswith(w)); i3,i1,iB=ix("Tres"),ix("uno"),ix("¡Es")
n=int(.01*SR); e=np.sqrt((x[:len(x)//n*n].reshape(-1,n)**2).mean(1)); q=e<.014*max(1,e.max()/.3); ed=[]; i=0   # (inicio, fin, duración nueva)
ns=lambda t:t*1.0
while i<len(q):
    j=i
    while j<len(q) and q[j]: j+=1
    d=(j-i)*.01
    if d>MAXP:
        a,b=i*.01,j*.01; pausa=MAXP
        if abs(b-W[i3][1])<.30: pausa=.95                 # tiempo para leer las opciones
        elif W[i3][1]-.10<a<W[iB][1]: pausa=1.0          # cuenta regresiva con aire
        if abs(b-W[iB][1])<.35: pausa=1.0
        if abs(b-W[iB+3][1])<.30: pausa=1.15             # la respuesta se queda en pantalla
        if i==0: pausa=.08
        if j>=len(q): pausa=.25
        if abs(d-pausa)>.02: ed.append((a,b,pausa))
    i=max(j,i+1)
out=[];p=0;f=150
def seg(a,b):
    s=x[int(a*SR):int(b*SR)].copy(); k=min(f,len(s)//2); s[:k]*=np.linspace(0,1,k); s[-k:]*=np.linspace(1,0,k); return s
for a,b,d in ed:
    m=.06 if b-a>.14 and d>.13 else .03; out+=[seg(p,a+m),np.zeros(max(0,int((d-2*m)*SR)),"f4")]; p=b-m
out.append(seg(p,len(x)/SR)); y=np.concatenate(out)
def m1(t):
    s=0
    for a,b,d in ed:
        if t>=b-.05: s+=d-(b-a)
        elif t>a: return a+s+min(t-a,d)
    return t+s
en=lambda t:next((b for a,b,d in ed if a+.02<t<b),t)   # si la palabra cae en un silencio, empieza donde vuelve la voz
C=[(c,round(m1(a),3),round(m1(b),3)) for c,a,b in C]; W=[(w,round(m1(en(t)),3)) for w,t in W]
t0=W[iB+3][1]; g=np.arange(t0-.22,t0+.03,.005); cor=float(min(g,key=lambda t:np.abs(y[int((t-.012)*SR):int((t+.012)*SR)]).mean())); EX=1.0   # la respuesta se queda en pantalla
A,B=y[:int(cor*SR)].copy(),y[int(cor*SR):].copy(); A[-300:]*=np.linspace(1,0,300); B[:300]*=np.linspace(0,1,300); y=np.concatenate([A,np.zeros(int(EX*SR),"f4"),B])
mv=lambda t:round(t+EX,3) if t>=t0-.03 else t
C=[(c,mv(a),mv(b) if a>=t0-.03 else min(b,cor)) for c,a,b in C]; W=[(w,mv(t)) for w,t in W]; 
# la letra de la respuesta va pegada a "¡Es la", y el silencio que sigue no pasa de 1.75 s
if W[iB+2][1]>W[iB+1][1]+.6: q=W[iB+1][1]+.17; C=[(c,q if W[iB+2][1]-.02<=a<t0+EX-.03 else a,q+.25 if W[iB+2][1]-.02<=a<t0+EX-.03 else b) for c,a,b in C]; W[iB+2]=(W[iB+2][0],round(q,3))
fin=W[iB+3][1]-.04; k=fin
while k>W[iB][1] and np.sqrt((y[int((k-.02)*SR):int(k*SR)]**2).mean())<.012: k-=.01
if fin-k>1.75:
    so=fin-k-1.75; m=k+.9; y=np.concatenate([y[:int(m*SR)],y[int((m+so)*SR):]]); r=lambda t:round(t-so,3) if t>=m+so-.01 else t; C=[(c,r(a),r(b)) for c,a,b in C]; W=[(w,r(t)) for w,t in W]; print("silencio recortado",round(so,2))
json.dump(W,open(N/"words.json","w")); json.dump(C,open(N/"chars.json","w")); y*=.13/np.sqrt((y[np.abs(y)>.02]**2).mean()); wav(N/"voz.wav",y[:,None])
print("voz",len(y)/SR); print([(i,)+w for i,w in enumerate(W)])
# música: repite cuatro compases más que la del anuncio de pernos
z=dec(H/"piezas-pernos/mus.wav",2); L=7.264; a=6.0; i=int(a*SR); j=int((a+L)*SR); h=int(.03*SR); q=np.linspace(0,1,h)[:,None]
M=np.concatenate([z[:j],z[j:j+h]*(1-q)+z[i:i+h]*q,z[i+h:]]); wav(N/"mus.wav",M); print("música",len(M)/SR)
