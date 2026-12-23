"""Voz y música del anuncio de pernos: frases nuevas + final ya grabado. Uso: python3 ritmo_pernos.py"""
import json,subprocess,wave,pathlib,numpy as np
H=pathlib.Path(__file__).parent; N=H/"piezas-pernos"; V=H/"piezas"; SR=44100; MAXP=.20
dec=lambda p,c:np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(p),"-f","f32le","-ac",str(c),"-ar",str(SR),"-"],capture_output=True).stdout,"f4").reshape(-1,c).copy()
def wav(p,y): o=wave.open(str(p),"wb"); o.setparams((y.shape[1],2,SR,0,"NONE","")); o.writeframes((np.clip(y,-1,1)*32767).astype("<i2").tobytes())
VEL=1.08   # la parte nueva va un poco más ágil
subprocess.run(["ffmpeg","-v","error","-y","-i",str(N/"voz-nueva.mp3"),"-af",f"atempo={VEL}","/tmp/_v.wav"],check=True); x=dec("/tmp/_v.wav",1)[:,0]; al=json.load(open(N/"voz-nueva.json"))["alignment"]
for k in("character_start_times_seconds","character_end_times_seconds"): al[k]=[t/VEL for t in al[k]]
# letras sin etiquetas; la risa mueve la boca
C=[];tag=None
for c,a,b in zip(al["characters"],al["character_start_times_seconds"],al["character_end_times_seconds"]):
    if c=="[": tag=a
    elif c=="]":
        if a>.5: C+=[("a" if i%2 else "e",tag+i*(b-tag)/4,tag+(i+1)*(b-tag)/4) for i in range(4)]
        tag=None
    elif tag is None: C.append((c,a,b))
# recorta pausas largas
n=int(.01*SR); e=np.sqrt((x[:len(x)//n*n].reshape(-1,n)**2).mean(1)); q=e<.012*max(1,e.max()/.3); cuts=[]; i=0
while i<len(q):
    j=i
    while j<len(q) and q[j]: j+=1
    if (j-i)*.01>MAXP: m=(i+j)*.005; L=(j-i)*.01-MAXP; cuts.append((m-L/2,m+L/2))
    i=max(j,i+1)
m1=lambda t:t-sum(min(max(t-a,0),b-a) for a,b in cuts)
f=200; out=[];p=0
for a,b in cuts+[(len(x)/SR,)*2]:
    s=x[int(p*SR):int(a*SR)].copy(); s[:f]*=np.linspace(0,1,f)[:len(s[:f])]; s[-f:]*=np.linspace(1,0,f)[-len(s[-f:]):]; out.append(s); p=b
front=np.concatenate(out)
# final ya grabado, desde "Mándenos"
v=dec(V/"voz2.wav",1)[:,0]; C2=json.load(open(V/"chars2.json")); W2=json.load(open(V/"words2.json")); t0=W2[20][1]
g=np.arange(t0-.2,t0+.01,.005); a=float(min(g,key=lambda t:np.abs(v[int((t-.01)*SR):int((t+.01)*SR)]).mean())); tail=v[int(a*SR):].copy(); tail[:f]*=np.linspace(0,1,f)
rms=lambda s:np.sqrt((s[np.abs(s)>.02]**2).mean()); front*=rms(tail)/rms(front); GAP=.10
y=np.concatenate([front,np.zeros(int(GAP*SR),"f4"),tail]); d=len(front)/SR+GAP-a; C=[(c,round(m1(s),3),round(m1(z),3)) for c,s,z in C]
W=[];cur=None
for c,s,z in [k for k in C]+[(" ",0,0)]:
    if c==" ":
        if cur: W.append(cur)
        cur=None
    elif cur: cur=(cur[0]+c,cur[1])
    else: cur=(c,s)
W=[(w,t) for w,t in W if w.strip("ae")!="" ]
W=[(w.replace("eaea",""),t) for w,t in W]
C+=[(c,round(s+d,3),round(z+d,3)) for c,s,z in C2 if s>=t0-.01]; W+=[(w,round(t+d,3)) for w,t in W2[20:]]
json.dump(C,open(N/"chars.json","w")); json.dump(W,open(N/"words.json","w")); wav(N/"voz.wav",y[:,None])
# música: repite cuatro compases más
z=dec(V/"mus.mp3",2); g=z.mean(1); n=int(.8*SR); best=(-1,)
for L in np.arange(7.0,7.6,.002):
    for s in np.arange(3,10,.5):
        i=int(s*SR); j=int((s+L)*SR); u,w=g[i:i+n:8],g[j:j+n:8]; c=float((u*w).sum()/np.sqrt((u*u).sum()*(w*w).sum()+1e-9))
        if c>best[0]: best=(c,float(s),float(L))
c,s,L=best; i=int(s*SR); j=int((s+L)*SR); h=int(.03*SR); r=np.linspace(0,1,h)[:,None]
M=np.concatenate([z[:j],z[j:j+h]*(1-r)+z[i:i+h]*r,z[i+h:]]); wav(N/"mus.wav",M)
print("voz",len(y)/SR,"desfase",d,"música",len(M)/SR,"empalme",best,"cortes",len(cuts)); print([(i,)+w for i,w in enumerate(W)])
