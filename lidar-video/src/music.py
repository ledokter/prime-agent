import numpy as np, json, wave
TL=json.load(open('timeline.json')); SR=44100; T=TL['total']; n=int(T*SR)+SR
t=np.arange(n)/SR; out=np.zeros((n,2))
def note(m): return 440*2**((m-69)/12)
# pad: chord changes per scene
chords=[[45,52,57,64,71],[41,48,57,64,67],[43,50,55,62,69],[45,52,60,64,71],[41,48,55,64,69],[43,50,59,62,67],[40,47,55,62,71],[45,52,57,64,69,76]]
pad=np.zeros((n,2))
for i,s in enumerate(TL['scenes']):
    a=int(max(0,s['start']-0.8)*SR); b=min(n,int((s['start']+s['dur']+1.2)*SR)); L=b-a
    tt=np.arange(L)/SR
    env=np.minimum(1,np.minimum(tt/1.2,(L/SR-tt)/1.2)).clip(0,1)
    for j,m in enumerate(chords[i]):
        f=note(m)
        for d,pan in ((-0.12,0.3),(0.12,0.7)):
            ph=np.random.rand()*6.28
            w=np.sin(2*np.pi*f*(1+d/100)*tt+ph)+0.25*np.sin(4*np.pi*f*(1+d/100)*tt+ph)
            w*=0.6+0.4*np.sin(2*np.pi*0.13*tt+j)
            g=0.05/(1+j*0.25)
            pad[a:b,0]+=w*env*g*(1-pan); pad[a:b,1]+=w*env*g*pan
# soft low pulse
bass=np.sin(2*np.pi*55*t)*(0.5+0.5*np.sin(2*np.pi*0.5*t))**4*0.05
out+=pad; out[:,0]+=bass; out[:,1]+=bass
# fades
fade=np.minimum(1,np.minimum(t/2.0,(T+0.5-t)/2.5)).clip(0,1)
out*=fade[:,None]
def add(at,sig,g=1.0):
    s=int(at*SR); e=min(n,s+len(sig)); out[s:e]+=sig[:e-s,None]*g if sig.ndim==1 else sig[:e-s]*g
rng=np.random.default_rng(1)
def whoosh(d=1.0):
    L=int(d*SR); x=rng.standard_normal(L); y=np.zeros(L); a=0.0
    tt=np.arange(L)/L; cut=0.02+0.25*np.sin(np.pi*tt)
    for k in range(L): a+=cut[k]*(x[k]-a); y[k]=a
    return y*np.sin(np.pi*tt)**2*0.35
def blip(f=1800,d=0.18):
    tt=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*f*tt)*np.exp(-tt*28)*0.18
for i,s in enumerate(TL['scenes'][1:],1): add(s['start']-0.55,whoosh(1.0),0.9)
add(0.0,whoosh(1.6),0.8)
# scene 2 tof blips
s=TL['scenes'][2]; P=2.7; t0=0.8; tr=0.95
k=0
while t0+k*P<s['dur']:
    add(s['start']+t0+k*P,blip(2200)); 
    if t0+k*P+2*tr<s['dur']: add(s['start']+t0+k*P+2*tr,blip(1500))
    k+=1
# scene 4 scan pings each revolution (0.5 rev/s from 0.5s)
s=TL['scenes'][4]; u=0.5
while u<s['dur']-0.3: add(s['start']+u,blip(1200,0.5),0.6); u+=2.0
# title hits
add(0.6,blip(900,1.2),0.6); add(TL['scenes'][7]['start']+0.1,blip(880,1.5),0.6)
out/=max(1e-9,np.abs(out).max())*1.4
w=wave.open('music.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype(np.int16).tobytes()); print('ok',T)
