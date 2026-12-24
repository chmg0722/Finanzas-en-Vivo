"""Arreglo propio de "Jingle Bells" (1857, dominio público) con instrumentos libres de FluidR3. Uso: python3 villancico.py salida.wav SEGUNDOS"""
import sys,subprocess,random,mido
out,dur=sys.argv[1],float(sys.argv[2]); INTRO,COLA=4,3.4; BPM=60*(INTRO+64+COLA)/dur; TB=480; random.seed(3); K=5   # tono de fa
E,F,G,C,D_=64,65,67,60,62
A=[(E,1),(E,1),(E,2)]*2+[(E,1),(G,1),(C,1.5),(D_,.5),(E,4),(F,1),(F,1),(F,1.5),(F,.5),(F,1),(E,1),(E,1),(E,.5),(E,.5)]
MEL=A+[(E,1),(D_,1),(D_,1),(E,1),(D_,2),(G,2)]+A+[(G,1),(G,1),(F,1),(D_,1),(C,4)]
c,f,g7,d7=(0,4,7),(5,9,12),(7,11,14,17),(2,6,9,12); AC=[c,c,c,c,f,c,d7,g7,c,c,c,c,f,c,g7,c]
ev=[]; P={}
def nota(ch,n,t,d,v): t+=random.uniform(0,.012); ev.append((t,1,ch,int(n),max(1,min(127,int(v+random.uniform(-4,4)))))); ev.append((t+d,0,ch,int(n),0))
for ch,(pr,vol,pan,rev) in {0:(8,112,64,70),1:(9,92,78,80),2:(0,88,50,50),3:(48,70,64,80),4:(32,98,64,25),5:(60,72,40,75),6:(52,60,86,90),7:(14,84,64,90),8:(45,84,92,50),9:(0,96,64,50)}.items(): P[ch]=(pr,vol,pan,rev)
# entrada: cascabeles y campanitas que bajan
for i,n in enumerate((79,76,72,67,76,72,67,64)): nota(1,n+K,i*.5,1,78-i*2)
nota(7,60+K,0,4,70); nota(3,55+K,0,4,52); nota(3,64+K,0,4,52)
t=INTRO
for i,(n,d) in enumerate(MEL):
    s2=t>=INTRO+32; nota(0,n+12+K,t,d*.95,98); nota(1,n+12+K,t,d*.9,66 if s2 else 50)
    if s2: nota(5,n+K,t,d*.92,72); nota(3,n+12+K,t,d*.97,58)
    t+=d
for b,ch in enumerate(AC):
    t0=INTRO+b*4; s2=b>=8; r=36+ch[0]+K; r-=12 if r>48 else 0
    nota(4,r,t0,1.7,92); nota(4,r+7 if r+7<52 else r-5,t0+2,1.7,84)
    for n in ch: nota(3,48+n+K,t0,3.95,54 if s2 else 46); nota(6,60+n+K,t0,3.95,46) if s2 else None
    for q in(1,3): [nota(2,60+n%12+K,t0+q,.45,66) for n in ch]
    for q in range(8): nota(8,60+ch[(0,1,2,1)[q%4]%len(ch)]+K,t0+q*.5,.3,50 if s2 else 42)
for q in range(int((INTRO+64)*2)): nota(9,83,q*.5,.2,86 if q%2==0 else 54)   # cascabeles
for b in range(8,16): nota(9,81,INTRO+b*4,.5,50)
fin=INTRO+64
for n in(48,55,60,64,67,72): nota(3,n+K,fin,COLA,62)
for n in(60,67,72): nota(7,n+K,fin,COLA,86)
for i,n in enumerate((60,64,67,72,76,79,84)): nota(1,n+12+K if n<76 else n+K,fin+i*.09,2.5,76)
nota(4,41,fin,COLA,95); nota(9,83,fin,.3,110)
m=mido.MidiFile(ticks_per_beat=TB); tr=mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo",tempo=mido.bpm2tempo(BPM)))
for ch,(pr,vol,pan,rev) in P.items():
    if ch!=9: tr.append(mido.Message("program_change",channel=ch,program=pr))
    for cc,v in((7,vol),(10,pan),(91,rev)): tr.append(mido.Message("control_change",channel=ch,control=cc,value=v))
x=0
for t,on,ch,n,v in sorted(ev): k=int(t*TB); tr.append(mido.Message("note_on" if on else "note_off",channel=ch,note=n,velocity=v,time=max(0,k-x))); x=max(x,k)
m.save(out+".mid"); subprocess.run(["fluidsynth","-ni","-q","-g","0.6","-r","44100","-o","synth.reverb.room-size=0.7","-o","synth.reverb.level=0.55","-F",out+".raw.wav","/usr/share/sounds/sf2/FluidR3_GM.sf2",out+".mid"],check=True,stdout=subprocess.DEVNULL)
subprocess.run(["ffmpeg","-v","error","-y","-i",out+".raw.wav","-af",f"highpass=f=45,loudnorm=I=-16:TP=-2,apad,atrim=0:{dur},afade=t=out:st={dur-.9}:d=0.9","-ar","44100",out],check=True); [__import__("os").remove(out+x) for x in(".mid",".raw.wav")]; print("bpm",round(BPM,1))
