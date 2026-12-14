"""A small deterministic offline sampler for our chamber score.
Run in this directory with numpy, scipy and soundfile installed.
"""
from pathlib import Path
from functools import lru_cache
import re
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import map_coordinates, spline_filter1d
R = 48000
L = 44*R
music = np.zeros((L,2))
room = np.zeros_like(music)
random = np.random.default_rng(2190)
used=set()
# Prefix, bass rolloff, high rolloff, seat, stereo width, reverb send, release (s)
seats = {
  'piano': ('UR1_',36,6200,.14,.75,.29,.40),
  'harp': ('KSHarp_',51,7900,-.40,.43,.32,.55),
  'bell': ('glock_',415,8100,.34,.3,.54,.54),
  'wood': ('Marimba_',80,3950,.31,.35,.31,.19),
  'plvc': ('pizzT_',38,4900,.32,.58,.28,.23),
  'plvn': ('VlnEns_Pizz_',127,6700,-.31,.62,.34,.16),
  'vc': ('susvib_',41,4150,.28,.65,.39,.25),
  'va': ('ViolaEns_susvib_',95,4460,.062,.68,.40,.25),
  'vn': ('VlnEns_susVib_',140,5060,-.34,.72,.46,.25),
  'cl': ('DCClar_susLong',105,6150,.1,.34,.285,.09),
  'cl.': ('DCClar_stac',101,5450,.1,.34,.32,.10),
  'fl': ('LDFlute_susvib',187,6270,-.15,.37,.34,.1),
  'fl.': ('LDFlute_stac',175,6750,-.15,.37,.36,.09),
  'bn.': ('PSBassoon_',57,3970,.21,.38,.32,.1),
}
bows={'vc','va','vn'}
wind={'cl','fl'}
def pitch(name):
    if type(name)!=str: return name
    m=re.fullmatch('([A-G])([#b]?)([0-9])',name)
    return 12*(int(m[3])+1)+'C D EF G A B'.index(m[1])+{'':0,'#':1,'b':-1}[m[2]]

bank = {k:{} for k in seats}
for f in sorted(Path('samples').rglob('*.wav')):
    k=next(k for k,s in seats.items() if f.name.startswith(s[0]))
    n=pitch(re.search('_([A-G]#?[0-9])(?:_|$)',f.stem)[1])
    if k not in {'harp','piano'}: n+=12
    bank[k].setdefault(n,[]).append(f)
def db(x):
    return np.power(10,x/20)

@lru_cache(None)
def load(k,f):
    used.add(str(f))
    x,s=sf.read(f,dtype='float32',always_2d=True,frames=5*48000)
    _,lo,hi,*_=seats[k]
    x=signal.sosfilt(signal.butter(2,[lo,hi],btype='bandpass',fs=s,output='sos'),x,axis=0)
    if x.shape[1]==1: x=np.repeat(x,2,axis=1)
    # Locate the musical front, particularly on the long bow attacks.
    step=int(.005*s)
    nwin=len(x)//step
    rms=np.sqrt(np.mean(x[:nwin*step].reshape(nwin,step*2)**2,axis=1))
    crest=np.max(np.convolve(rms,np.ones(14)/14))
    if k in bows or k in wind or k.endswith('.'):
        first=int(np.nonzero(rms>crest*(.30 if k in bows else .23))[0][0])*step
    else:
        first=int(np.nonzero(rms>crest*.085)[0][0])*step
    return spline_filter1d(x/crest,order=3,axis=0,output=np.float32),s,first

def note(k,t,name,d,v,*,pan=0,leg=False,arc=1,rel=None):
    n=pitch(name)
    base=min(bank[k],key=lambda z: abs(z-n))
    choices=bank[k][base]
    fn=choices[random.integers(len(choices))]
    x,s,first=load(k,fn)
    _,lo,hi,seat,width,depth,release=seats[k]
    release=release if rel is None else rel
    # The glockenspiel sits at A=443, the harp plays slightly under A=440.
    corr={'harp':.086,'bell':-.10,'piano':.012,'plvn':.034}.get(k,0)
    step=s/R*2**((n-base+corr+random.normal(0,.016))/12)
    if leg and k in wind|bows: first+=int(s*(.30 if k in bows else .11))
    lead=min(.08 if k in bows else .023 if k in wind else .009,first/(step*R))
    if k in bows: lead+=.030
    start=max(0,first-int(lead*R*step))
    t+=random.normal(0,.006 if k not in bows else .014)
    t-=lead
    v*=db(random.normal(0,.39))*.01
    if k in bows: v*=.90
    if k=='bell': v*=.395
    if k=='cl.': v*=.67
    if k=='cl' and n<60: v*=.72
    if k=='plvn': v*=.89
    duration=d+lead+release
    size=min(int(R*duration),int((len(x)-start-1)/step))
    pos=start+step*np.arange(size)
    y=np.column_stack([map_coordinates(ch,[pos],order=3,prefilter=False) for ch in x.T])
    u=np.arange(size)/R
    attack=(.165 if not leg else .149) if k in bows else .044 if k in wind else .0025 if k.endswith('.') else .0007
    env=np.sin(np.pi/2*np.minimum(1,u/attack))**2
    if k in wind|bows:
        z=np.clip((u-lead)/d,0,1)
        if k in bows: env*=np.interp(z,[0,.25,.65,1],[.65,.9,arc,.71*arc])
        else: env*=np.interp(z,[0,.30,.60,1],[.92,1,arc,.72*arc])
    env*=np.sin(np.pi/2*np.minimum(1,(u[-1]-u)/release))**2
    a=y.mean(axis=1)
    b=(y[:,0]-y[:,1])*.5*width
    p=seat+pan+random.normal(0,.022)
    y=np.column_stack([(a+b)*np.sqrt(1-p),(a-b)*np.sqrt(1+p)])*(v*env[:,None])
    i=int(t*R)
    idx=slice(max(0,i),min(L,i+size))
    clip=y[max(0,-i):min(size,L-i)]
    music[idx]+=clip
    room[idx]+=depth*clip

def save():
    # Early reflections, then a diffuse tail with progressively shorter treble decay.
    t=np.arange(int(R*2.9))/R
    for ch in range(2):
        ir=random.normal(0,1,len(t))
        tap=np.zeros_like(ir)
        for ms,a in [(18,.21),(24,.16),(32,-.13),(37,.12),(46,.090),(54,-.064),(77,.055)]:
            tap[int(R*.001*(ms+random.uniform(-2.7,2.7)))]=a
        air=signal.sosfilt(signal.butter(2,[150,7200],btype='bandpass',fs=R,output='sos'),ir)*np.exp(-6.91*t/1.38)
        body=signal.sosfilt(signal.butter(2,[105,2700],btype='bandpass',fs=R,output='sos'),ir)*np.exp(-6.91*t/2.23)
        tail=(body+.32*air)*np.clip((t-.027)/.047,0,1)
        ir=tap+tail/np.linalg.norm(tail)*.61
        music[:,ch]+=signal.oaconvolve(.65*room[:,ch]+.35*room[:,1-ch],ir)[:L]
    t=np.arange(L)/R
    # Restore silence just before the hit. Ease out, preserving final release.
    music[:]*=np.interp(t,[0,.007,8.42,8.63,8.695,10.01,10.185,41.9,43.45,43.99],[0,1,1,.53,0,0,1,1,.59,0])[:,None]
    # Gentle linked transient compression, no hard clipping.
    p=np.max(abs(music),axis=1)
    a=signal.fftconvolve(p*p,np.hanning(2880)/1440,mode='same')
    g=(1+(np.maximum(a,0)/.98)**2)**(-.097)
    out=music*g[:,None]
    out=out/np.max(abs(out))*db(-2.65)
    print(len(used),'sample files, peak',round(20*np.log10(np.max(abs(out))),2),'rms',round(10*np.log10(np.mean(out**2)),2))
    for i in range(44):
        x=out[i*R:i*R+R]
        print(i,round(20*np.log10(1e-7+np.max(abs(x))),1),round(10*np.log10(1e-12+np.mean(x**2)),1))
    sf.write('render.wav',out,R,subtype='PCM_24')
    Path('render.wav').replace('score.wav')
    Path('used.txt').write_text('\n'.join(sorted(used))+'\n')
