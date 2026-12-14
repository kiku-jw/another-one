"""Print a cue sheet and an additive M&E plus one stereo stem for each actor.

The illustrated short itself always has just one audio programme. These stems
are useful if a live reader wants to replace one or both roles in an editor.
"""
from pathlib import Path
import csv, json
import numpy as np, soundfile as sf
from mix import master_limiter, gain

P=Path(__file__).resolve().parents[1]
MASTER=P/'audio'/'master'
DEST=P/'audio'/'dubbing'
NOTES=[
 'Улыбнись, вспоминая бабушку.',
 'Взгляни на Лину. Хочется тоже порисовать.',
 'Мягко, ещё глядя на Тима.',
 'Коротко вздрогни, когда брызнет краска.',
 'В голосе слышна обида. Ты так старалась для бабушки!',
 'После «Прости» сделай паузу. На последних словах опусти глаза.',
 'Тихая радость. Кажется, есть идея!',
 'Узнай кита, как только появилась улыбка.',
 'Спроси с улыбкой, на одном дыхании. На слове «сделать» взгляни на открытку.',
 'С недоверием. Только что ведь просили быть аккуратным.',
 'Улыбнись и коротко кивни в ответ.',
 'Узнай в двух китах себя и Лину.',
]
ROLES={'girl':'Лина','boy':'Тим'}

def cue_sheet(actors):
 assert len(NOTES)==len(actors)==12
 rows=[]
 for line,note in zip(actors,NOTES):
  a,b=line['words'][0]['start'],line['words'][-1]['end']
  rows.append([ROLES[line['speaker']],f'{a:.2f}',f'{b:.2f}',1+round(a*24),line['text'],note])
 return rows

def make():
 DEST.mkdir(exist_ok=True)
 actors=json.loads((P/'voices/timing.json').read_text())
 with (DEST/'lines.csv').open('w',newline='',encoding='utf-8-sig') as out:
  w=csv.writer(out);w.writerow(['Роль','Начало речи, с','Конец речи, с','Ближайший кадр','Реплика','Подсказка'])
  w.writerows(cue_sheet(actors))
 n=44*48000;denom=2**23
 def read(dir,name):
  x,s=sf.read(dir/(name+'.wav'),always_2d=True,dtype='float64')
  assert s==48000 and x.shape==(n,2) and np.isfinite(x).all()
  return x
 m=read(MASTER,'Mix-RU')
 dry=read(MASTER,'Voices')
 bed=read(MASTER,'Score')
 for k in ('Room','Foley'):bed+=read(MASTER,k)
 level=json.loads((MASTER/'levels.json').read_text())['original']['input_i']
 adjust=gain(-16.5-float(level))
 mult=master_limiter((bed+dry)*adjust)*adjust
 mult[-12000:]*=np.linspace(1,0,12000);mult[:168]*=np.linspace(0,1,168)
 estimate=(bed+dry)*mult[:,None]
 # The unmastered stems are 24-bit files. Validate reconstruction before
 # printing, assigning their small rounding residual only to the active part.
 err=np.max(np.abs(estimate-m));assert err<.000003,err
 del estimate
 bed*=mult[:,None];dry*=mult[:,None]
 tag=np.zeros(n,np.int8)
 for k,line in enumerate(actors):
  stop=actors[k+1]['start_sample'] if k+1<len(actors) else n
  tag[line['start_sample']:min(stop,line['end_sample']+20160)]=1 if line['speaker']=='girl' else 2
 original=np.rint(m*denom).astype(np.int32)
 backing=np.rint(bed*denom).astype(np.int32)
 backing[tag==0]=original[tag==0]
 speech=original-backing
 assert abs(speech/denom-dry).max()<.000003
 def write(name,values):
  assert np.abs(values).max()<denom
  sf.write(DEST/(name+'.wav'),values*256,48000,subtype='PCM_24')
 write('Music-and-effects',backing)
 for k,name in enumerate(['Lina','Tim'],1):
  write(name,np.where((tag==k)[:,None],speech,0))
 combined=read(DEST,'Music-and-effects')
 for name in ('Lina','Tim'):combined+=read(DEST,name)
 assert np.array_equal(combined,m)
 print('Verified 12 cues, exact 24-bit stereo sum, 44 seconds. Premaster quantization',err)
if __name__=='__main__':make()
