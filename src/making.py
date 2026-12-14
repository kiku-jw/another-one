"""Assemble matched model/beauty renders, authored overlays, and the 24 s sound edit.
No frames from the reference series enter this production.
"""
from pathlib import Path
import os,sys,subprocess,math,argparse
from PIL import Image,ImageOps
P=Path(__file__).resolve().parents[1];W=P/'work';D=P/'delivery'
WIDTH=1920;HEIGHT=1080
MAP=((0,35),(95,347),(192,155),(296,446),(406,861))
def source_frame(k):
 o,f=next(pair for pair in reversed(MAP) if k>=pair[0])
 return f+k-o
def smooth(f,a,b):
 x=min(1,max(0,(f-a)/(b-a)))
 return x*x*(3-2*x)
def overlay(k):
 return W/'making'/('element-%03d.png'%k)
def picture(f,group,proof):
 path=W/group/('%04d.png'%f)
 if proof and not path.exists():path=W/'screen'/('%04d.png'%(f|1))
 with Image.open(path) as q:
  x=q.convert('RGB')
  if proof and group=='clay' and path.parent.name!='clay':x=ImageOps.grayscale(x).convert('RGB')
  if x.size!=(WIDTH,HEIGHT):
   assert proof or (x.width>=640 and x.width*9==x.height*16)
   x=x.resize((WIDTH,HEIGHT),Image.Resampling.LANCZOS)
  return x
def make(k,proof=False):
 f=source_frame(k);width=round(WIDTH*smooth(k,16,79))
 if width:im=picture(f,'reel',proof)
 else:im=picture(f,'clay',proof)
 if 0<width<WIDTH:
  clay=picture(f,'clay',proof)
  im.paste(clay.crop((width,0,WIDTH,HEIGHT)),(width,0))
 with Image.open(overlay(k)) as q:
  assert q.size==(WIDTH,HEIGHT) and q.mode=='RGBA'
  im.paste(q,mask=q.getchannel('A'))
 return im
def encode():
 target=D/'Behind-the-scenes.mp4'
 assert all(overlay(i).is_file() for i in range(576)), 'Render titles/making.command first'
 assert all((W/'clay'/('%04d.png'%f)).is_file() for f in range(35,114))
 cmd=['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-framerate','24','-i','pipe:0',
  '-i',str(W/'making-mix.wav'),'-map','0:v','-map','1:a','-map_metadata','-1',
  '-vf','scale=1280:720:in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p',
  '-c:v','libx264','-threads:v','4','-crf','16','-preset','fast','-profile:v','high','-level:v','4.1','-maxrate','28M','-bufsize','32M','-g','48',
  '-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
  '-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-metadata:s:a:0','language=rus',
  '-metadata','title=Как ожила открытка','-metadata','comment=Как сделан мультфильм «Ещё одну?». Модели, мимика, звук и движение кисти.',
  '-movflags','+faststart','-t','24',str(target)]
 with subprocess.Popen(cmd,stdin=subprocess.PIPE) as pipe:
  for k in range(576):
   if not k%48:print(k,source_frame(k),flush=True)
   pipe.stdin.write(make(k).tobytes())
  pipe.stdin.close()
  assert pipe.wait()==0
 print('Encoded',target,target.stat().st_size)
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('--samples',nargs='+',type=int,help='Review overlays. A missing render may be replaced by the half-rate proof only during a test.')
 a=ap.parse_args()
 if a.samples:
  out=W/'making-look';out.mkdir(exist_ok=True)
  for k in a.samples:
   im=make(k,proof=True);im.resize((960,540),Image.Resampling.LANCZOS).save(out/('%03d.jpg'%k),quality=93)
 else:encode()
