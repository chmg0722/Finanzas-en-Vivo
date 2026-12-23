# da más tiempo al teléfono y alarga la música repitiendo compases completos
import json,subprocess,wave,numpy as np
D='/tmp/claude-0/s/449254629112/scratchpad/ad2/'; SR=44100
w=wave.open(D+'voz.wav'); x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype('f4')/32768
C=json.load(open(D+'chars.json')); W=json.load(open(D+'words.json'))
def valle(t,r=.12):   # punto más silencioso cerca de t
    c=np.arange(t-r,t+.03,.005); return float(min(c,key=lambda q:np.abs(x[int((q-.01)*SR):int((q+.01)*SR)]).mean()))
a,b=valle(W[25][1]),valle(W[35][1]); K=.86; P=1.1
seg=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'atempo={K}','-f','f32le','-'],input=x[int(a*SR):int(b*SR)].tobytes(),capture_output=True).stdout,'f4').copy()
f=300; seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f); A=x[:int(a*SR)].copy(); A[-f:]*=np.linspace(1,0,f); B=x[int(b*SR):].copy(); B[:f]*=np.linspace(0,1,f)
y=np.concatenate([A,seg,np.zeros(int(P*SR),'f4'),B]); d2=len(seg)/SR-(b-a)+P
m=lambda t:t if t<=a else a+(t-a)/K if t<b-.04 else t+d2
json.dump([(c,round(m(s),3),round(m(e),3)) for c,s,e in C],open(D+'chars2.json','w')); json.dump([(q,round(m(t),3)) for q,t in W],open(D+'words2.json','w'))
o=wave.open(D+'voz2.wav','wb'); o.setparams((1,2,SR,0,'NONE','')); o.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes())
z=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+'mus.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,'f4').reshape(-1,2)
g=z.mean(1); n=int(.8*SR); best=(-1,)
for L in np.arange(3.2,4.2,.002):
    for s in(7.,8.,9.,10.,11.,12.):
        i=int(s*SR); j=int((s+L)*SR); u,v=g[i:i+n:8],g[j:j+n:8]; c=float((u*v).sum()/np.sqrt((u*u).sum()*(v*v).sum()+1e-9))
        if c>best[0]: best=(c,s,L)
c,s,L=best; i=int(s*SR); j=int((s+L)*SR); h=int(.03*SR); r=np.linspace(0,1,h)[:,None]
q=np.concatenate([z[:j],z[j:j+h]*(1-r)+z[i:i+h]*r,z[i+h:]]); o=wave.open(D+'mus2.wav','wb'); o.setparams((2,2,SR,0,'NONE','')); o.writeframes((np.clip(q,-1,1)*32767).astype('<i2').tobytes())
print('corte',round(a,2),round(b,2),'voz',len(y)/SR,'música',len(q)/SR,'parecido',best)
