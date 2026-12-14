"""Picture conform, optional Russian subtitles and 48 kHz audio. Frame 1 starts at 0 s."""
from pathlib import Path
import argparse,subprocess,json,sys
root=Path(__file__).resolve().parents[1]
w=root/'work';d=root/'delivery';d.mkdir(exist_ok=True)
CUES=[
 (.81,3.12,'Бабушка так любит море!'),
 (3.88,5.25,'А можно я?'),
 (5.65,7.25,'Только аккуратно.'),
 (8.95,9.70,'Ой!'),
 (9.745,11.18,'Я же говорила!'),
 (11.68,12.70,'Прости.'),
 (12.81,14.62,'Я всё испортил.'),
 (17.70,18.75,'Смотри!'),
 (23.43,24.58,'Кит!'),
 (25.40,28.06,'А можешь сделать ещё одну кляксу?'),
 (29.66,30.95,'Ещё одну?'),
 (31.08,31.88,'Да!'),
 (36.02,37.91,'Это же мы с тобой!')]
def tm(s):
 t=round(s*1000)
 return '%02d:%02d:%02d,%03d'%(t//3600000,t//60000%60,t//1000%60,t%1000)
def subs():
 last=-1;q=''
 for n,(start,end,txt) in enumerate(CUES,1):
  assert start>last and end>start and (end-start)*17>=len(txt),(txt,start,end)
  q+=f'{n}\n{tm(start)} --> {tm(end)}\n{txt}\n\n';last=end
 out=d/'Another-One.ru.srt';out.write_text(q,encoding='utf8');return out
def run(cmd):
 print(' '.join(map(str,cmd)),flush=True)
 subprocess.run(list(map(str,cmd)),check=True,cwd=root)
def optional_captions(path):
 """A single subtitle track is auto-enabled by some mov muxers. Leave it selectable."""
 import mmap,struct
 with path.open('r+b') as f, mmap.mmap(f.fileno(),0) as data:
  def child(a,b,kind):
   while a+8<=b:
    size,tag=struct.unpack_from('>I4s',data,a);head=8
    if size==1:size=struct.unpack_from('>Q',data,a+8)[0];head=16
    if size==0:size=b-a
    assert a+size<=b and size>=head
    if tag==kind:yield a+head,a+size
    a+=size
  found=0
  for moov in child(0,len(data),b'moov'):
   for track in child(*moov,b'trak'):
    media=next(child(*track,b'mdia'))
    h,_=next(child(*media,b'hdlr'))
    if data[h+8:h+12] in [b'sbtl',b'text',b'subt']:
     found+=1
     a,b=next(child(*track,b'tkhd'))
     assert b-a>=80 and data[a] in (0,1)
     data[a+3]&=0xfe
  assert found==1,found
  data.flush()
def conform(proof=False,raw=False,folder=None):
 caption=subs()
 fps=12 if proof else 24;directory=w/(folder or ('proof' if proof else 'reel'))
 frames=[directory/('%04d.png'%i) for i in range(1,1057,24//fps)]
 assert all(f.exists() and f.stat().st_size>1000 for f in frames),'Incomplete picture sequence'
 out=w/'Preview.mp4' if proof else d/'Another-One.mp4'
 args=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-filter_complex_threads','2']
 if proof:args+=['-framerate',fps,'-pattern_type','glob','-i',str(directory/'*.png')]
 else:args+=['-framerate',fps,'-start_number','1','-i',str(directory/'%04d.png')]
 args+=['-i','audio/master/Mix-RU.wav','-i',caption]
 # Compose in RGB so warm paper and coloured lettering are not resampled twice.
 source='[0:v]';fc=''
 if not proof:
  fc='[0:v]scale=1280:720:flags=lanczos+accurate_rnd,format=rgb24[scaled];'
  source='[scaled]'
 if not raw:
  # The animated overlay starts on frame 927. Tail holds the last cel.
  first=w/'verse'/'element-00.png';assert first.exists(),first
  args+=['-framerate',24,'-start_number','0','-i',str(first.parent/'element-%02d.png')]
  scale='scale=448:252:flags=lanczos,' if proof else 'scale=1280:720:flags=lanczos,'
  fc+='[3:v]'+scale+'format=rgba,setpts=PTS-STARTPTS+926/24/TB[overlay];'+source+'[overlay]overlay=x=0:y=0:eof_action=repeat:repeatlast=1:format=rgb:alpha=straight[picture];'
  source='[picture]'
 fc+=source+'scale=iw:ih:in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p[film]'
 args+=['-filter_complex',fc,'-map','[film]','-map','1:a:0','-map','2:s:0','-map_metadata','-1',
    '-c:v','libx264','-threads:v','4','-crf','16','-preset','fast',
    '-profile:v','high','-level:v','4.1','-maxrate','28M','-bufsize','32M','-g',str(fps*2),
    '-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
    '-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-c:s','mov_text','-disposition:s:0','0',
    '-metadata:s:a:0','language=rus','-metadata:s:s:0','language=rus','-metadata:s:s:0','handler_name=Русские субтитры',
    '-metadata','title=Ещё одну?','-metadata','comment=Лина, Тим и открытка для бабушки. В финале — отрывок из Эфесянам 4:32, Библия. Перевод «Новый мир».',
    '-movflags','+faststart','-t','44.0',out]
 run(args)
 optional_captions(out)
 data=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-of','json','-show_streams','-show_format',out]))
 v,a,t=data['streams'][:3]
 assert (v['width'],v['height'])==((448,252) if proof else (1280,720))
 assert v['codec_name']=='h264' and v['avg_frame_rate']==f'{fps}/1' and int(v['nb_frames'])==fps*44
 assert a['codec_name']=='aac' and a['channels']==2 and a['sample_rate']=='48000'
 assert t['codec_name']=='mov_text' and t['disposition']['default']==0
 assert abs(float(v['duration'])-44)<.01 and abs(float(a['duration'])-44)<.02
 print(out.name,v['nb_frames'],v['width'],v['height'],a['duration'],t['nb_frames'])
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--proof',action='store_true');ap.add_argument('--raw',action='store_true')
 ap.add_argument('--subs',action='store_true');ap.add_argument('--frames');a=ap.parse_args()
 if a.subs:print(subs())
 else:conform(a.proof,a.raw,a.frames)
