"""Voz de un episodio contado: recorta silencios y deja pausas a gusto.
Uso: python3 ritmo_historia.py CARPETA [velocidad 1.10] [silencio máximo .17]. En la carpeta van voz.mp3, voz.json y pausas.json: [[palabra, n-ésima vez, segundos de pausa antes], ...]"""
import sys,json,subprocess,wave,pathlib,numpy as np
N=pathlib.Path(__file__).resolve().parent/sys.argv[1]; SR=44100; VEL=float(sys.argv[2]) if len(sys.argv)>2 else 1.10; MAXP=float(sys.argv[3]) if len(sys.argv)>3 else .17
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(N/"voz.mp3"),"-af",f"atempo={VEL}","-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout,"f4").copy()
al=json.load(open(N/"voz.json"))["alignment"]; C=[]; tag=False
for c,a,b in zip(al["characters"],al["character_start_times_seconds"],al["character_end_times_seconds"]):
    if c=="[": tag=True
    if not tag: C.append([c,a/VEL,b/VEL])
    if c=="]": tag=False
W=[]; cur=None
for c,a,b in C+[[" ",0,0]]:
    if c==" ":
        if cur: W.append(cur)
        cur=None
    else: cur=[cur[0]+c,cur[1]] if cur else [c,a]
P={[i for i,(q,_) in enumerate(W) if q.strip("¡¿")==w][n]:p for w,n,p in json.load(open(N/"pausas.json"))}
n=int(.01*SR); e=np.sqrt((x[:len(x)//n*n].reshape(-1,n)**2).mean(1)); q=e<.014*max(1,e.max()/.3); ed=[]; i=0
while i<len(q):
    j=i
    while j<len(q) and q[j]: j+=1
    a,b=i*.01,j*.01
    if b-a>.10:
        k=min(P,key=lambda k:abs(W[k][1]-b)); cerca=abs(W[k][1]-b)<.40; p=.08 if i==0 else .25 if j>=len(q) else P[k] if cerca else min(b-a,MAXP)
        if abs(p-(b-a))>.02: ed.append((a,b,p,W[k][0] if cerca else ""))
    i=max(j,i+1)
print("cortes",[(round(a,2),round(b,2),p,w) for a,b,p,w in ed])
def seg(a,b): s=x[int(a*SR):int(b*SR)].copy(); k=min(150,len(s)//2); s[:k]*=np.linspace(0,1,k); s[-k:]*=np.linspace(1,0,k); return s
out=[]; p=0
for a,b,d,_ in ed: m=.05 if d>.12 else .03; out+=[seg(p,a+m),np.zeros(max(0,int((d-2*m)*SR)),"f4")]; p=b-m
out.append(seg(p,len(x)/SR)); y=np.concatenate(out)
def m1(t):
    s=0
    for a,b,d,_ in ed:
        if t>=b-.05: s+=d-(b-a)
        elif t>a: return a+s+min(t-a,d)
    return t+s
en=lambda t:next((b for a,b,_,_ in ed if a+.02<t<b),t)
C=[(c,round(m1(a),3),round(m1(b),3)) for c,a,b in C]; W=[(w,round(m1(en(t)),3)) for w,t in W]; json.dump(W,open(N/"words.json","w")); json.dump(C,open(N/"chars.json","w"))
k=int(W[1][1]*SR); g=np.ones(len(y)); h=int(.05*SR); g[:k]=2.0; g[k:k+h]=np.linspace(2.0,1,h); y=y*g   # la primera palabra sale más suave: se refuerza
y*=.13/np.sqrt((y[np.abs(y)>.02]**2).mean()); o=wave.open(str(N/"voz.wav"),"wb"); o.setparams((1,2,SR,0,"NONE","")); o.writeframes((np.clip(y,-1,1)*32767).astype("<i2").tobytes()); print("voz",len(y)/SR); print([(i,)+w for i,w in enumerate(W)])
