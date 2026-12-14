"""Procedural pigment and timing fields for the reveal shader. No image inputs."""
from pathlib import Path
import numpy as np
import cv2,math,sys
from paths import *
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter
p=Path(__file__).resolve().parent
output=p.parent/'work'/'paper';output.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(136)
nx,ny=2160,1416
x,y=np.meshgrid(np.linspace(-W/2,W/2,nx,dtype=np.float32),np.linspace(H/2,-H/2,ny,dtype=np.float32))
def noise(n):
 return cv2.resize(rng.standard_normal((int(n*H/W+1),n),dtype=np.float32),(nx,ny),interpolation=cv2.INTER_CUBIC)
grain=noise(1560);rough=noise(275);mid=noise(43);cloud=noise(14);rice=noise(690);speck=noise(78)
warp=.00085*grain+.00155*rough+.0022*mid+.0028*speck
X=x+warp*.46;Y=y+warp*.43
def smooth(a):
 b=np.clip(a,0,1);return b*b*(3-2*b)
def co(h):return np.array([int(h[i:i+2],16) for i in range(0,6,2)],np.float32)
def lay(a,b,m):
 if isinstance(b,str):b=co(b)
 return a+(b-a)*np.clip(m[...,None],0,1)
def edge(d,feather=.0024):
 return smooth(.5-d/feather)
def dot(x0,y0,rx,ry=None,angle=0):
 dx=X-x0;dy=Y-y0;ry=ry if ry else rx
 a=dx*math.cos(angle)+dy*math.sin(angle);b=-dx*math.sin(angle)+dy*math.cos(angle)
 return (np.hypot(a/rx,b/ry)-1)*min(rx,ry)
def heart(xx,yy,s,rot=-.18):
 u=(X-xx)/s;v=(Y-yy)/s
 a=math.cos(rot)*u+math.sin(rot)*v;b=-math.sin(rot)*u+math.cos(rot)*v
 return (np.hypot(a,b-.63*np.sqrt(abs(a)+.0004))-1)*s
def stroke(knots,begin=-1,end=-1,idx=None,power=1):
 d=np.full_like(x,20);ti=np.full_like(x,48.)
 for f in np.linspace(0.,1.,max(65,int(900*np.linalg.norm(np.diff(np.array(knots),axis=0),axis=1).sum()))):
  t=begin+(end-begin)*f
  xx,yy,r=at(idx,t) if idx is not None else point(knots,f)
  r*=power;xi=int((.5+xx/W)*nx);yi=int((.5-yy/H)*ny);b=int((r+.022)*nx/W)
  rect=np.s_[max(0,yi-b):yi+b+1,max(0,xi-b):xi+b+1]
  q=np.hypot(x[rect]-xx,y[rect]-yy)-r
  np.minimum(d[rect],q,out=d[rect])
  np.minimum(ti[rect],np.where(q<.003,t,48.),out=ti[rect])
 return d,ti
def write(a,name):
 cv2.imwrite(str(output/(name+'.png')),cv2.cvtColor(np.clip(a,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_PNG_COMPRESSION,4])
# Rag paper, aquamarine washes, a sun and a few inked seagulls.
rag=grain*2.75+rough*1.47+rice*2.6+speck*.87+mid*1.4+cloud*.9
base=co('fff9e9')+rag[...,None]
water=np.maximum(abs(X)-.814+.025*(mid+.45*speck),np.maximum(Y+.241+.019*np.cos(16*X)+.006*np.cos(X*35)+.015*mid,-Y-.485+.014*mid))
base=lay(base,'56c6d8',edge(water,.016)*(.48+.082*rough+.057*grain+.142*mid+.159*cloud+.08*rice))
for i in range(12):
 yy=rng.uniform(-.457,-.256);cx=rng.uniform(-.49,.55);wd=rng.uniform(.19,.38)
 a=np.linspace(-1,1,5)
 pts=[(cx+t*wd,yy+.037*math.sin(t*6+i),.003+.032*(1-t*t)) for t in a]
 d,_=stroke(pts)
 base=lay(base,['72d7da','1395bc','2473b8','5ed5ba'][i%4],edge(d+.65*warp,.009)*(.51+.093*cloud+.068*grain+.063*mid+.061*rice))
for j in range(2):
 yy=-.278-.129*j
 for i in range(6):
  cx=-.708+.255*i+j*.072
  if i==2 and not j: continue
  pts=[(cx-.127,yy,.0018),(cx-.065,yy+.025,.0055),(cx,yy+.01,.0077),(cx+.059,yy-.039,.0054),(cx+.123,yy,.002)]
  d,_=stroke(pts);base=lay(base,'fffdf1',edge(d+.5*warp,.0024)*.95)
for i in range(31):
 xx=rng.uniform(-.76,.72); yy=rng.uniform(-.438,-.27)
 base=lay(base,'fffcf2',edge(dot(xx,yy,rng.uniform(.004,.012)))*.74)
sunx,suny=-.659,.307
sd=dot(sunx,suny,.098,.10)+warp*.6
base=lay(base,'ffb624',edge(sd,.004)*(.97+.061*mid+.069*rough+.026*grain))
base=lay(base,'fa6a22',edge(sd,.008)*(.23+.21*(Y-suny)*-8+.07*cloud))
for a in np.arange(11)*math.tau/11:
 vec=np.array([math.cos(a),math.sin(a)]);h=np.array([sunx,suny]);q=h+vec*rng.uniform(.145,.166)
 vals=dot(q[0],q[1],rng.uniform(.021,.042),.0077,a)
 base=lay(base,'ffa930',edge(vals,.0024)*(.85+.1*mid))
for xx,yy,r in [(.603,.274,.063),(.718,.351,.044),(-.506,.107,.035)]:
 for side in [-1,1]:
  a=[(xx+side*r*t,yy+r*.479*math.sin(t*2.46),r*(.10-.084*t))for t in np.linspace(0,1,5)]
  d,_=stroke(a);base=lay(base,'28536c',edge(d+.26*warp)*.85)
# Handwritten dedication in licensed Cyrillic lettering.
font=ImageFont.truetype(str(p.parent/'titles'/'public'/'Caveat.ttf'),274)
if hasattr(font,'set_variation_by_axes'):font.set_variation_by_axes([610])
mask=Image.new('L',(nx,ny));draw=ImageDraw.Draw(mask)
draw.text((nx*.484,ny*.176),'Бабушке',font=font,anchor='mm',fill=255)
f=np.array(mask,dtype=np.float32)/255
base=lay(base,'135674',f*(.96+.054*grain+.036*rough))
base=lay(base,'ee4842',edge(heart(.413,.34,.044,-.15))*(.94+.035*grain+.08*mid))
base=base+(rice*1.47+grain*.68)[...,None]
write(base,'Ivory')
# Three separate pigment layers and a 16-bit time map to draw with the 3D brush.
A=base.copy();B=base.copy();C=base.copy()
times=np.full((ny,nx,3),60,np.float32)
for t,cx,cy,rx,ry,side in BLOBS:
 u=(x-cx)/rx;v=(y-cy)/ry;ang=np.arctan2(v,u)
 radius=np.hypot(u,v)
 q=radius-1+.030*np.sin(5*ang+.54)+.025*np.cos(7*ang-.29)+.016*np.sin(13*ang+.62)+warp*5.3+.013*cloud+.013*mid
 m=edge(q,.016)
 tone=lay(co('0c6aaf'),'36b9d3',np.clip(.43+.29*v+.16*cloud+.13*mid+.089*speck+.019*grain+.034*rough,0,1))
 if side<0:tone=lay(tone,'08a4b6',np.full_like(x,.35))
 tone=lay(tone,'07457f',.61*np.exp(-((q+.022)/.033)**2))
 tone=lay(tone,'7cdee4',smooth((-v-.55)*3)*.48)
 tone=tone+(2.4*grain+1.1*rice+2.3*rough)[...,None]
 A=lay(A,tone,m)
 ti=t+.022+.116*smooth(radius+.024*mid)
 times[:,:,0]=np.where(m>.012,ti,times[:,:,0])
 # The stray drops double as a little spout.
 for a,b,c,d,an in [(-.14,1.27,.104,.195,.57),(.145,1.39,.094,.177,-.55),(.33,1.22,.052,.074,-.25),(-.425,1.325,.049,.070,.48),(.02,1.64,.032,.045,.36),(1.25,-.391,.06,.083,0),(1.31,.02,.037,.045,.14),(-1.17,.28,.042,.058,.33),(.85,.892,.027,.041,.25),(-.75,.93,.034,.045,.35)]:
  m=edge(dot(cx+a*rx*side,cy+b*ry,c*rx,d*ry,an*side),.0026)
  A=lay(A,'148dbd' if side==1 else '0b9fae',m*(.94+.048*grain+.082*cloud))
  times[:,:,0]=np.where(m>.01,t+.154+.050*abs(b),times[:,:,0])
B=A.copy();C=A.copy()
for i,(t,end,who,mark,pts) in enumerate(GESTURES):
 d,ti=stroke(pts,t,end,i)
 if mark=='sea':
  m=edge(d+.65*warp,.005)
  A=lay(A,'087da7' if i==0 else '0488b5',m*(.85+.089*cloud+.08*rough+.067*grain))
  times[:,:,0]=np.where(m>.01,np.minimum(ti,end),times[:,:,0])
 elif 'tail' in mark:
  m=edge(d+.45*warp,.0035)
  q=lay(co('07599d' if who=='G' else '086298'),'28b6c8',.49+.192*cloud+.129*mid+.065*rough+.05*rice+.075*grain)
  B=lay(B,q,m)
  times[:,:,1]=np.where(m>.01,np.minimum(times[:,:,1],np.minimum(ti,end)),times[:,:,1])
 else:
  m=edge(d+.16*warp,.0017)
  C=lay(C,'102d50',m)
  if mark=='eye':
   gl=dot((.101 if who=='G' else -.215),(.028 if who=='G' else -.036),.0088 if who=='G' else .006)
   C=lay(C,'fffdec',edge(gl,.002)*m)
  times[:,:,2]=np.where(m>.01,np.minimum(ti,end),times[:,:,2])
write(A,'Sea');write(B,'Tail');write(C,'Ink')
cv2.imwrite(str(output/'Cue.png'),cv2.cvtColor(np.rint(times/60*65535).astype(np.uint16),cv2.COLOR_RGB2BGR))
preview=base
for i,l in enumerate((A,B,C)): preview=lay(preview,l,np.float32(times[:,:,i]<45))
write(preview,'Card')
