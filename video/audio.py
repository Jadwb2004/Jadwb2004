import numpy as np, wave
SR=44100; D=60
n=SR*D; t=np.arange(n)/SR
out=np.zeros(n,np.float32)
def note(f,start,dur,vol=0.2,kind='tri'):
    i0=int(start*SR); L=int(dur*SR)
    if i0>=n: return
    L=min(L,n-i0); tt=np.arange(L)/SR
    ph=2*np.pi*f*tt
    w=(2/np.pi)*np.arcsin(np.sin(ph)) if kind=='tri' else np.sin(ph)
    env=np.minimum(1,tt*80)*np.exp(-tt*5/ dur*1.0)
    out[i0:i0+L]+=(w*env*vol).astype(np.float32)
# bouncy oud-ish tune in D minor-ish / Arabic hijaz flavor
scale=[293.66,311.13*1.0,369.99,392.0,440.0,466.16,554.37,587.33]  # D Eb F# G A Bb C# D
bpm=132; beat=60/bpm
mel=[0,2,3,4,3,2,1,0, 4,5,6,7,6,5,4,3, 2,3,4,2,3,1,0,0, 4,4,5,4,3,2,1,0]
for bar in range(int(D/beat)):
    s=bar*beat
    idx=mel[bar%len(mel)]
    note(scale[idx],s,beat*0.9,0.16)
    if bar%2==0: note(scale[idx]*0.5,s,beat*0.45,0.10,'sin')
    # bass on beats
    bass=[146.83,146.83,196.0,220.0][(bar//4)%4]
    note(bass,s,beat*0.5,0.22 if bar%2==0 else 0.12,'sin')
    # tick percussion
    i0=int(s*SR); L=int(0.04*SR)
    k=np.random.RandomState(bar).randn(L)*np.exp(-np.arange(L)/(0.008*SR))
    out[i0:i0+L]+=(k*(0.10 if bar%2 else 0.05)).astype(np.float32)
def sfx(start,f0,f1,dur,vol=0.3):
    i0=int(start*SR);L=int(dur*SR);tt=np.arange(L)/SR
    f=f0+(f1-f0)*tt/dur
    out[i0:i0+L]+=(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*4/dur)*vol).astype(np.float32)
sfx(4.3,900,200,0.5)      # shock
sfx(13.3,1000,250,0.5)
for k in range(8): sfx(12.5+k*0.04,1500+k*80,500,0.08,0.1)  # lentil scatter
sfx(5.8,300,500,0.3,0.2)
sfx(33.5,500,120,0.4,0.25)  # skid
for tt_ in (33.5,34.3,35.1,38.5,39.6,40.8): sfx(tt_,500,900,0.25,0.2)
for k in range(3): sfx(47.5+k*1.2,600,1400,0.35,0.25)  # aha
for k in range(4): sfx(54.4+k*0.45,500+k*150,900+k*150,0.3,0.25)
sfx(8.0,200,2000,0.9,0.12)
fade=np.minimum(1,(D-t)/1.5)
out*=fade
out=np.clip(out/np.abs(out).max()*0.8,-1,1)
w=wave.open('music.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR)
w.writeframes((out*32767).astype(np.int16).tobytes());w.close()
