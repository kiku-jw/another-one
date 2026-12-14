"""Verify the encoded version, decoding every picture, caption and audio sample."""
from pathlib import Path
import sys,numpy as np,cv2,subprocess as sp,json,collections
import soundfile as sf
from scipy import signal
from finish import w,d,root,subs,CUES
CUTS=[35,130,155,200,218,262,347,446,497,556,596,686,757,782,861,927]
def run(*args):
 return sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','3',*map(str,args)])
def db(a):return 20*np.log10(np.maximum(a,1e-12))
def scrutinize(path,aux=False):
 meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',path]))
 video,sound=meta['streams'][:2];fps=round(eval_rate(video['avg_frame_rate']))
 assert fps in (12,24) and abs(eval_rate(video['r_frame_rate'])-fps)<1e-5
 assert video['codec_name']=='h264' and video['pix_fmt']=='yuv420p'
 assert sound['channels']==2 and sound['codec_name']=='aac'
 if fps==24:assert video['width']==1280 and video['height']==720
 seconds=24 if aux else 44
 assert abs(float(video['duration'])-seconds)<.01 and abs(float(sound['duration'])-seconds)<.024
 if not aux:
  strip=meta['streams'][2];assert strip['codec_name']=='mov_text' and not strip['disposition']['default'] and not strip['disposition']['forced']
  cues=run('-i',path,'-map','0:s:0','-f','srt','-').decode().strip()
  assert cues==subs().read_text().strip()
  print('Russian dialogue subtitles round trip, default off,',len(CUES),'cues')
 else:assert len(meta['streams'])==2
 video_bytes=run('-i',path,'-map','0:v:0','-vf','scale=192:108:flags=area:out_range=full,format=rgb24','-f','rawvideo','-')
 frames=np.frombuffer(video_bytes,np.uint8).reshape(-1,108,192,3)
 assert len(frames)==seconds*fps
 deviation=np.std(frames,axis=(1,2,3));brightness=frames.mean(axis=(1,2,3))
 delta=np.abs(np.diff(frames.astype('int16'),axis=0)).mean(axis=(1,2,3))
 print('Display',video['width'],video['height'],fps,len(frames),'luma range',round(brightness.min()),round(brightness.max()),'min spread',round(deviation.min(),1))
 assert brightness.min()>10 and brightness.max()<246 and deviation.min()>7
 count=diff=0
 for x in delta:
  if x<.022:count+=1;diff=max(count,diff)
  else:count=0
 print('Longest hold',diff,'frames')
 if not aux:
  step=24//fps; cuts=[int(np.ceil((f-1)/step)) for f in CUTS]
  indices=sorted(range(1,len(frames)),key=lambda i:delta[i-1],reverse=True)
  print('Top cut candidates',[(1+j*step,round(float(delta[j-1]),1)) for j in indices[:18]])
  firsts=[(1+j*step,round(float(delta[j-1]),1)) for j in indices if j not in cuts][:10]
  print('Largest within-shot changes',firsts)
  print('Weakest programmed cut',min((round(float(delta[n-1]),3),n*step+1) for n in cuts))
  assert diff<round(.55*fps)
  assert firsts[0][1]<40
 # R128 and stereo true peak, plus alignment against the authored waveform.
 data=np.frombuffer(run('-i',path,'-map','0:a:0','-ac','2','-ar','48000','-f','f32le','-'),np.float32).reshape(-1,2)
 assert np.isfinite(data).all() and abs(len(data)-seconds*48000)<=1024 and np.max(abs(data))<1
 proc=sp.run(['ffmpeg','-nostdin','-hide_banner','-i',path,'-map','0:a:0','-af','loudnorm=I=-16.5:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True,check=True)
 report=proc.stderr;stats=json.loads(report[report.rfind('{'):report.rfind('}')+1])
 print('Audio',len(data),'samples',stats['input_i'],'LUFS',stats['input_tp'],'dBTP. LR correlation',round(np.corrcoef(data.T)[0,1],3))
 assert float(stats['input_tp'])<-.7 and -21<float(stats['input_i'])<-13
 attack=[8.75,32] if not aux else [8+(8.75-154/24)]
 for t in attack:
  a=round(48000*t)
  index=np.argmax(np.max(abs(data[a-1920:a+2160]),axis=1))-1920
  print('Accent',round(t,4),'s. Tallest transient in window',round(1000*index/48000,2),'ms from beat')
 master= w/'making-mix.wav' if aux else root/'audio/master/Mix-RU.wav'
 ref,sr=sf.read(master,dtype='float32',always_2d=True);assert sr==48000
 residual=[]
 for t in ([1,8,15,22] if aux else [1,7,8.75,17,23,32,36,40]):
  a=int((t-.32)*sr);b=a+sr
  r=ref[a:b].mean(1);x=data[a-2048:b+2048].mean(1)
  c=signal.correlate(x,r,mode='valid',method='fft')
  lag=np.argmax(c)-2048
  assert abs(lag)<48,(t,lag)
  aligned=data[a+lag:b+lag].mean(1)
  corr=float(np.corrcoef(r,aligned)[0,1]);assert corr>.97,(t,corr)
  residual.append((t,int(lag),round(corr,6)))
 print('AAC alignment versus uncompressed mix in samples, correlation',residual)
 out=w/'qa'/(path.stem+'-metrics.json');out.parent.mkdir(parents=True,exist_ok=True)
 out.write_text(json.dumps({'file':path.name,'frames':len(frames),'fps':fps,'minStd':float(deviation.min()),'r128':stats,'lag':residual,'duration':seconds,'maxHoldFrames':diff},indent=2))
 print('PASS measurements',path.name)
def eval_rate(v):
 a,b=v.split('/');return int(a)/int(b)
if __name__=='__main__':scrutinize(Path(sys.argv[1]),'--making' in sys.argv)
