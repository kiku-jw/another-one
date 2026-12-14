"""Reproducible Russian dialogue, original score and three-dimensional foley mix."""
from pathlib import Path
import sys,subprocess,json,re
import numpy as np
from scipy import signal
import soundfile as sf
p=Path(__file__).resolve().parents[1];output=p/'audio'/'master';output.mkdir(exist_ok=True)
fs=48000;N=fs*44;time=np.arange(N)/fs
lines=json.loads((p/'voices/timing.json').read_text())
def wav(path):
 x,s=sf.read(p/path,always_2d=True,dtype='float64');assert s==fs and len(x)==N
 return x
def gain(a):return np.power(10.,a*.05)
def db(a):return 20*np.log10(np.maximum(abs(a),1e-8))
def curve(points):
 k=np.array(points,float);y=np.interp(time,k[:,0],k[:,1]);return gain(y)
def master_limiter(stereo):
 # Soft linked limiter has identical gain in both channels, with predictive lookahead.
 from scipy.ndimage import maximum_filter1d,uniform_filter1d
 ratio=np.max(np.abs(stereo),axis=1)/gain(-1.91)
 rat=maximum_filter1d(ratio,size=1079,origin=240)
 limiter=np.minimum(1.,1./np.maximum(rat,.00001))
 limiter=uniform_filter1d(limiter,size=423)
 return limiter

def mixdown():
 raw=wav('voices/dialogue.flac')[:,0];score=wav('music/score.wav')
 amb=wav('audio/foley/ambience.wav');fx=wav('audio/foley/effects.wav')
 dialogue=np.zeros((N,2)); drypan=np.zeros((N,2))
 turn=[.45,1.,1.39,-.11,-1.32,2.06,.4,.96,1.21,-.25,.72,.21]
 for i,line in enumerate(lines):
    j=slice(line['start_sample'],line['end_sample'])
    # Near-centre dialogue, wide enough for two people, mono safe on a phone.
    pan=(-.072 if line['speaker']=='girl' else .074)
    drypan[j,:]=raw[j,None]*np.array([1-pan,1+pan])[None,:]*gain(turn[i])
 # Hold soft syllables above the brush and the last flute phrase on a small mono speaker.
 ride=curve([(0,0),(2.208,0),(2.367,1.15),(2.788,1.15),(3,0),(5.966,0),(6.18,1.23),
    (7.06,1.23),(7.25,0),(36.817,0),(36.87,1.65),(36.953,1.65),(37.04,0),(44,0)])
 drypan*=ride[:,None]
 # The walls and tabletop: separate early taps at each ear and a short late field.
 rng=np.random.default_rng(4791)
 for k in (0,1):
    tt=np.arange(int(.42*fs))/fs
    ir=rng.normal(0,1,len(tt))*np.exp(-tt*19.5)*(tt>.029)
    ir=signal.sosfilt(signal.butter(2,[204,7050],btype='bandpass',fs=fs,output='sos'),ir)
    ir*=.052/np.sqrt(np.sum(ir**2))
    for delay,ampl in [(.0124,.054),(.0219,-.029),(.0282,.036),(.041,.016),(.0578,-.014)]:
        ir[int((delay+.00053*k)*fs)]+=ampl
    room=signal.oaconvolve(drypan[:,1-k],ir,mode='full')[:N]
    dialogue[:,k]=drypan[:,k]+room
 # Manually ride the music at phrase boundaries rather than pumping between syllables.
 musical=curve([(0,-7.65),(.45,-8.1),(.799,-13.10),(2.144,-13.24),(2.315,-14.84),(2.77,-14.89),(3.14,-9.2),(3.42,-8.9),
     (3.91,-14.65),(4.89,-14.25),(5.25,-11.32),(5.64,-15.14),(6.189,-16.89),(6.957,-16.94),(7.59,-7.75),
     (8.625,-7.5),(8.72,-9.9),(10.25,-9.4),(10.865,-9.63),(11.19,-7.8),(11.58,-9.3),(12.45,-9.1),(13.47,-8.65),
     (14.07,-8.875),(14.77,-6.25),(16.9,-7.15),(17.65,-13.5),(18.45,-13.5),(18.91,-8.1),(20.22,-8.47),
     (21.533,-9.27),(22.76,-7.46),(23.37,-10.689),(24.131,-10.33),(24.625,-6.91),(24.99,-8.84),
     (25.475,-10.05),(26.03,-9.56),(26.45,-9.7),(26.88,-9.86),(27.717,-10.72),(28.18,-7.83),(28.74,-6.09),(29.64,-7.13),
     (30.68,-6.79),(31.064,-10.54),(31.53,-10.49),(32.03,-8.71),(32.43,-7.80),(34.609,-7.98),
     (35.579,-7.28),(36.08,-8.24),(36.764,-9.04),(37.32,-8.95),(37.96,-5.89),(39.04,-6.883),(40.27,-7.62),
     (41.73,-6.18),(43.93,-5.56)])
 music=score*musical[:,None]; air=amb*gain(1.72)
 paint=fx*curve([(0,.43),(5.58,.57),(6.31,-.45),(6.78,.52),(8.576,.24),(8.738,-1.25),(9.013,-1.26),
     (9.384,.23),(18.26,.4),(18.743,2.9),(22.785,3.62),(23.191,.72),(30.932,.93),(31.746,-.02),
     (31.99,-.16),(32.241,.19),(32.627,3.16),(35.62,2.63),(36.09,.93),(44,.84)])[:,None]
 for i,v in enumerate(lines):
    def level(a):
        samples=np.concatenate([a[round(w['start']*fs):round(w['end']*fs)] for w in v['words']])
        return db(np.mean(samples*samples)**.5)
    print(i+1, v['text'], 'voice / rest',round(level(dialogue),2),round(level(music+paint+air),2),'margin',round(level(dialogue)-level(music+paint+air),2))
 for a,name in ((dialogue,'Voices'),(music,'Score'),(paint,'Foley'),(air,'Room')):
    sf.write(output/(name+'.wav'),a,fs,subtype='PCM_24')
 premix=dialogue+music+paint+air
 sf.write(output/'premix.wav',premix,fs,subtype='FLOAT')
 # The last 600ms of the music already resolve to silence. Only fade the very edge of the room.
 def meter(path):
    t=subprocess.run(['ffmpeg','-hide_banner','-i',str(path),'-af','loudnorm=I=-16.5:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True,check=True).stderr
    return json.loads(t[t.rfind('{'):t.rfind('}')+1])
 initial=meter(output/'premix.wav')
 print('R128 pre',initial)
 master=premix*gain(-16.5-float(initial['input_i']))
 limiter=master_limiter(master)
 master*=limiter[:,None]
 master[-int(.25*fs):]*=np.linspace(1,0,int(.25*fs))[:,None]
 master[:168]*=np.linspace(0,1,168)[:,None]
 sf.write(output/'Mix-RU.wav',master,fs,subtype='PCM_24')
 final=meter(output/'Mix-RU.wav')
 print('R128 master',final,'lowest gain',round(db(np.min(limiter)),3),'L/R r=',np.corrcoef(master.T)[0,1])
 (output/'levels.json').write_text(json.dumps({'original':initial,'master':final},indent=2))
if __name__=='__main__':mixdown()
