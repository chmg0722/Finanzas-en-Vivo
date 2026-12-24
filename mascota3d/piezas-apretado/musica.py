"""Une la música: triste hasta "¿La solución?", silencio en el susto y alegre hasta el final. Uso: python3 musica.py triste.mp3 alegre.mp3"""
import sys,json,subprocess,wave,pathlib,numpy as np
N=pathlib.Path(__file__).resolve().parent; SR=44100; OFF=.10
def dec(p): x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-af","silenceremove=start_periods=1:start_threshold=-50dB","-f","f32le","-ac","2","-ar",str(SR),"-"],capture_output=True).stdout,"f4").reshape(-1,2).copy(); return x*(.14/np.sqrt((x**2).mean()))
W=json.load(open(N/"words.json")); C=json.load(open(N/"chars.json")); t=lambda w:next(b for a,b in W if a==w)+OFF
DUR=C[-1][2]+.1+3.06; y=np.zeros((int(DUR*SR)+SR,2),"f4"); a,b=dec(sys.argv[1]),dec(sys.argv[2]); s=int((t("¿La")-.12)*SR)
print("triste",len(a)/SR,"alegre",len(b)/SR,"hace falta",s/SR,DUR-s/SR); a=a[:s]; f=int(.25*SR); a[-f:]*=np.linspace(1,0,f)[:,None]; g=np.ones(len(a)); c0,c1=int((t("¡Ay!")-.30)*SR),int((t("y")-.15)*SR); g[c0:c1]=0; r=int(.06*SR); g[c0-r:c0]=np.linspace(1,0,r); r=int(.4*SR); g[c1:c1+r]=np.linspace(0,1,r)[:len(g[c1:c1+r])]; y[:len(a)]=a*g[:,None]*.95; b=b[:len(y)-s]; y[s:s+len(b)]+=b*1.1
h=int(1.1*SR); y[:h]*=(.25+.75*np.linspace(0,1,h)**2)[:,None]   # entra suave para que se oiga el inicio
o=wave.open(str(N/"mus.wav"),"wb"); o.setparams((2,2,SR,0,"NONE","")); o.writeframes((np.clip(y,-1,1)*32767).astype("<i2").tobytes()); print("total",len(y)/SR)
