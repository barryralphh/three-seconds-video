import json,math,subprocess,wave
import numpy as np
from anim import LINES,FPS
clips=[];D=[]
for i,l in enumerate(LINES):
    subprocess.run(['python','-m','piper','-m','en_US-ljspeech-high','-f',f'{i}.wav','--',l],check=True)
    w=wave.open(f'{i}.wav'); R=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768; w.close()
    d=math.ceil(max(2.0,len(x)/R+.5)*FPS)/FPS; D.append(d); clips.append(x)
a=np.zeros(int(sum(D)*R)+R); s=0; rng=np.random.default_rng(1)
def add(at,x):
    i=int(at*R); a[i:i+len(x)]+=x[:len(a)-i]
def noise(sec,vol,smooth):
    n=np.convolve(rng.standard_normal(int(sec*R)),np.ones(smooth)/smooth,'same')
    return n*np.sin(np.linspace(0,math.pi,len(n)))*vol*math.sqrt(smooth)
for i,(x,d) in enumerate(zip(clips,D)):
    add(s+.15,x)
    if i in (4,6,7): add(s+d*.15,noise(.7,.12,8))
    if i==5:
        t=np.linspace(0,1,int(R*.9)); add(s,np.sin(2*math.pi*(900*t-350*t*t))*.12*(1-t))
    if i in (12,13): add(s+d*.35,noise(d*.6,.22,90))
    s+=d
json.dump(D,open('dur.json','w'))
w=wave.open('voice.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R)
w.writeframes((np.clip(a,-1,1)*32000).astype(np.int16).tobytes()); w.close()
