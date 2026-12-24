"""Arreglo propio de "Auld Lang Syne" (tradicional, dominio público). Uso: python3 musica_ano.py salida.wav SEGUNDOS s1,s2,s3,s4,s5 ENTRADA  (campanadas de la cuenta y momento del grito)"""
import sys,subprocess,random,mido,os
out,dur=sys.argv[1],float(sys.argv[2]); CU=[float(x) for x in sys.argv[3].split(",")]; T0=float(sys.argv[4]); random.seed(5)
BPM=106; b=60/BPM; C,D,F,G,A,c,d=60,62,65,67,69,72,74
MEL=[(C,1),(F,1.5),(F,.5),(F,1),(A,1),(G,1.5),(F,.5),(G,1),(A,1),(F,1.5),(F,.5),(A,1),(c,1),(d,3),(d,1),(c,1.5),(A,.5),(A,1),(F,1),(G,1.5),(F,.5),(G,1),(A,1),(F,1.5),(D,.5),(D,1),(C,1),(F,4)]
AC=[(5,9,12)]*2+[(0,4,7,10)]*2+[(5,9,12)]*2+[(10,14,17)]*2+[(5,9,12)]*2+[(0,4,7,10)]*2+[(2,5,9),(0,4,7,10)]+[(5,9,12)]*2
ev=[]
def nota(ch,n,t,l,v): t+=random.uniform(0,.008); ev.append((t,1,ch,int(n),max(1,min(127,int(v+random.uniform(-3,3)))))); ev.append((t+l,0,ch,int(n),0))
P={0:(56,96,58,60),1:(61,84,74,65),2:(48,86,64,80),3:(33,100,64,20),4:(14,96,64,90),5:(9,92,80,80),6:(0,92,46,45),7:(47,110,64,60),8:(45,84,90,50),9:(0,104,64,45)}
for i,t in enumerate(CU): nota(4,72,t,1.0,96); nota(8,48+(0,2,4,5,7)[i],t,.3,86); nota(7,41,t,.8,60+i*10); nota(9,76,t+.0,.2,70)
t=CU[-2]
while t<T0-.04: nota(9,38,t,.05,18+70*((t-CU[-2])/(T0-CU[-2]))**1.6); t+=.075
for n in(53,57,60,65): nota(2,n,CU[0]-.2,T0-CU[0],50)
nota(9,49,T0,2,112); nota(7,41,T0,1.4,120); nota(9,36,T0,.3,118); [nota(5,n,T0+i*.05,1.2,84) for i,n in enumerate((77,81,84,89,93))]
t=T0
for i,(n,l) in enumerate(MEL):
    s2=i>=15; nota(0,n+(0 if not s2 else 0),t,l*b*.93,92); nota(5,n+12,t,l*b*.9,62); nota(2,n+12,t,l*b*.98,56 if s2 else 44)
    if s2: nota(1,n-12,t,l*b*.93,70)
    t+=l*b
q0=T0+b; fin=q0+28*b
for i,ac in enumerate(AC):
    t=q0+i*2*b
    if t>=fin-.01: break
    r=36+ac[0]; r-=12 if r>45 else 0; nota(3,r,t,b*.9,96); nota(3,r+7,t+b,b*.9,84)
    for n in ac: nota(2,48+n,t,2*b*.97,46)
    for k in range(2): [nota(6,60+n%12,t+(k+.5)*b,.22,66) for n in ac]; nota(9,46 if k else 42,t+(k+.5)*b,.1,58); nota(9,42,t+k*b,.1,50)
    nota(9,36,t,.2,92); nota(9,38,t+b,.2,80); nota(9,54,t+b,.2,58)
    if i in(8,): nota(9,49,t,2,90)
for i in range(8): nota(9,38,fin-b+i*b/8,.05,44+i*7)
COLA=max(1.5,dur-fin-.1)
for ch,ns,v in((2,(53,60,65,69,72,77),64),(1,(53,57,60),74),(0,(65,69,72),84),(4,(65,72),88)): [nota(ch,n,fin,min(COLA,2.6),v) for n in ns]
nota(3,29,fin,COLA,100); nota(9,49,fin,3,108); nota(9,36,fin,.3,110); nota(7,41,fin,1.4,112); [nota(5,n,fin+i*.07,1.6,78) for i,n in enumerate((65,69,72,77,81,84,89))]
TB=480; m=mido.MidiFile(ticks_per_beat=TB); tr=mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo",tempo=mido.bpm2tempo(60)))
for ch,(pr,vol,pan,rev) in P.items():
    if ch!=9: tr.append(mido.Message("program_change",channel=ch,program=pr))
    for cc,v in((7,vol),(10,pan),(91,rev)): tr.append(mido.Message("control_change",channel=ch,control=cc,value=v))
x=0
for t,on,ch,n,v in sorted(ev): k=int(max(0,t)*TB); tr.append(mido.Message("note_on" if on else "note_off",channel=ch,note=n,velocity=v,time=max(0,k-x))); x=max(x,k)
m.save(out+".mid"); subprocess.run(["fluidsynth","-ni","-q","-g","0.6","-r","44100","-o","synth.reverb.room-size=0.7","-o","synth.reverb.level=0.5","-F",out+".raw.wav","/usr/share/sounds/sf2/FluidR3_GM.sf2",out+".mid"],check=True,stdout=subprocess.DEVNULL)
subprocess.run(["ffmpeg","-v","error","-y","-i",out+".raw.wav","-af",f"highpass=f=40,loudnorm=I=-16:TP=-2,apad,atrim=0:{dur},afade=t=out:st={dur-.9}:d=0.9","-ar","44100",out],check=True); [os.remove(out+x) for x in(".mid",".raw.wav")]; print("melodía termina en",round(fin,2),"de",dur)
