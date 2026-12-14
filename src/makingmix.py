"""Twenty-four seconds of the same score, with a pocket of isolated sound effects.
Frame numbers in the output are zero based. Movie frames start at one.
"""
import json, subprocess, pathlib, numpy as np, soundfile as sf
from scipy.ndimage import maximum_filter1d,uniform_filter1d
P=pathlib.Path(__file__).resolve().parents[1];W=P/'work'
SR=48000; NS=SR//24; N=24*SR
def read(f):
 x,r=sf.read(P/f,dtype='float32',always_2d=True)
 assert x.shape==(44*SR,2) and r==SR
 return x
def meter(file):
 text=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',str(file),'-af','loudnorm=I=-16.6:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True,check=True).stderr
 return json.loads(text[text.rfind('{'):text.rfind('}')+1])
def gain(d):return 10**(d/20.)
def env(anchors):
 p,q=zip(*anchors)
 return gain(np.interp(np.arange(N)/SR,p,q))[:,None]
def fade(x,sec_in,sec_out):
 a=int(sec_in*SR);b=int(sec_out*SR)
 if a:x[:a]*=np.sin(np.arange(a)/a*np.pi*.5)[:,None]**2
 if b:x[-b:]*=np.cos(np.arange(b)/b*np.pi*.5)[:,None]**2
 return x
def segment(dst,source,first_out,first_source,frames,db=0,fadein=.012,fadeout=.018):
 a=NS*first_out;b=NS*(first_source-1)
 n=min(NS*frames,len(dst)-a,len(source)-b)
 dst[a:a+n]+=fade(source[b:b+n].copy()*gain(db),fadein,fadeout)
def main():
 music=read('music/score.wav')
 score=np.zeros((N,2),np.float32)
 # Bar I and the reprise. Keep the first beat of the coda across the cut to the paper.
 score[:8*SR]=fade(music[:8*SR].copy(),.01,.61)
 score[12*SR:]=fade(music[32*SR:].copy(),.17,.19)
 score*=env([(0,-6.4),(1.3,-6.1),(3.7,-6.95),(4.21,-7.7),(6.78,-7.7),(7.192,-14.6),
    (7.85,-17.0),(11.94,-7.7),(12.29,-9.4),(14.79,-9.75),(16.36,-7.6),(16.88,-8.8),
    (17.11,-12.3),(18.29,-11.6),(18.73,-6.95),(19.7,-5.96),(21.2,-6.7),(23.92,-5.8)])
 room,fx,vo=[read('audio/master/'+name+'.wav') for name in ('Room','Foley','Voices')]
 air=np.zeros_like(score);marks=np.zeros_like(air);speech=np.zeros_like(air)
 takes=[(0,35,95),(95,347,97),(192,155,104),(296,446,110),(406,861,170)]
 for k,(o,f,n) in enumerate(takes):
  segment(air,room,o,f,n,0,.044,.094)
  segment(marks,fx,o,f,n,[1.8,1.4,1.8,2.9,.52][k])
 # Small tails on 'Смотри' and the smile. The first two lines are intentionally omitted
 # during the opening model comparison. The cut through the pot starts after the warning.
 segment(speech,vo,95,347,100,.1,.08,.06)
 # Let the last vowel of «говорила» ring across the cut to the paintbrush.
 segment(speech,vo,192+49,155+49,115-49,.02,.012,.058)
 segment(speech,vo,406,861,170,.35)
 # Lift the little tap and brush separately from the large wet impact.
 marks*=env([(7.35,0),(7.98,1.32),(9.99,1.69),(10.213,.34),(10.32,-2.35),(10.565,-2.5),(11.08,0),(23.9,0)])
 bed=marks+air+speech
 x=bed+score
 fade(x,.023,.31)
 # The moving line in the film uses the actual isolated effects and dialogue samples.
 a=192*NS;end=296*NS
 waveform=[]
 for r in [bed[a:end],marks[a:end],speech[a:end]]:
  wave=np.max(abs(r.reshape(260,-1,2)),axis=(1,2));v=(wave/max(abs(bed[a:end]).max(),1e-5))**.48
  waveform.append(np.round(v,4).tolist())
 (P/'titles/wave.json').write_text(json.dumps(dict(mix=waveform[0],fx=waveform[1],voice=waveform[2]),separators=(',',':')))
 path=W/'making-mix.wav';sf.write(path,x,SR,subtype='FLOAT')
 pre=meter(path);x*=gain(-16.5-float(pre['input_i']))
 ratio=maximum_filter1d(np.max(abs(x),axis=1)/gain(-2.08),size=1081,origin=189)
 limiter=uniform_filter1d(np.minimum(1.,1./np.maximum(ratio,.00001)),size=415)
 x*=limiter[:,None]
 sf.write(path,x,SR,subtype='PCM_24')
 post=meter(path)
 print('Making of',post,float(limiter.min()),float(np.corrcoef(x.T)[0,1]))
 assert -18<float(post['input_i'])<-15 and float(post['input_tp'])<-.96
 (W/'making-levels.json').write_text(json.dumps(dict(premix=pre,master=post),indent=2))
if __name__=='__main__':main()
