import csv
from pathlib import Path
import hashlib
import numpy as np
import soundfile as sf
from scipy import signal
from render import SR,N,DIR,peak,rms

def load(filename,size=None):
    path=DIR/filename
    data,rate=sf.read(path,always_2d=True)
    assert rate==SR and data.shape[1]==2 and (size is None or size==len(data)), filename
    assert sf.info(path).subtype=='PCM_24' and not np.any(~np.isfinite(data)),filename
    return data
def dbv(x):
    return 20*np.log10(max(1e-9,x))
def check():
    mix,amb,fx=[load(file+'.wav',N) for file in ('foley','ambience','effects')]
    delta=peak(mix-amb-fx)
    print('Stem sum maximum error, LSB:',delta*(2**23))
    assert delta<=1.01/2**23
    assert abs(dbv(peak(mix))+5)<.01
    assert peak(mix[[0,-1]])<.000001
    for name,y in [('foley',mix),('ambience',amb),('effects',fx)]:
        tp=max(peak(signal.resample_poly(ch,4,1)) for ch in y.T)
        assert tp<1
        print('%s: %d frames, peak %.2f dBFS, TP %.2f dBTP, RMS %.2f dBFS, stereo corr %.3f, mean %.1e'%
           (name,len(y),dbv(peak(y)),dbv(tp),dbv(rms(y)),np.corrcoef(y.T)[0,1],y.mean()))
    rebuilt=np.zeros_like(fx)
    rows=list(csv.DictReader((DIR/'cues.csv').open()))
    for row in rows:
        if row['source'].startswith('shots/'):
            shot=load(row['source'])
            n=int(row['start_sample'])
            assert abs(n/SR-float(row['start_s']))<1/SR
            assert abs((n+len(shot))/SR-float(row['with_room_end_s']))<1/SR
            assert abs(dbv(peak(shot))-float(row['peak_dBFS']))<.01
            if row['track']=='effects': rebuilt[n:n+len(shot)]+=shot
            if Path(row['source']).stem in ('splat','plop','rim','eye','small_eye'):
                at=np.argmax(np.abs(shot).max(axis=1))/SR
                print('%s onset %.3f s, peak %.4f s'%(row['source'],n/SR,n/SR+at))
                assert at<.035
    assert len(rows)==len(list((DIR/'shots').glob('*.wav')))+1
    print('Verified %s cues, FX from shots maximum error, LSB: %.2f'%(len(rows),peak(fx-rebuilt)*2**23))
    assert peak(fx-rebuilt)<=3/2**23
    print('Mix SHA256',hashlib.sha256((DIR/'foley.wav').read_bytes()).hexdigest())
if __name__=='__main__': check()
