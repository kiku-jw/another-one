"""Sound design for Ещё одну? | 48 kHz, no recordings or external assets.
Run from the foley directory with ../../.venv/bin/python -B render.py.
"""
from pathlib import Path
import csv
import zlib
import numpy as np
from scipy import signal
from scipy.interpolate import PchipInterpolator
import soundfile as sf

SR=48000
LENGTH=44
N=SR*LENGTH
TAU=2*np.pi
DIR=Path(__file__).resolve().parent
SHOTS=DIR/'shots'
SHOTS.mkdir(exist_ok=True)
rng=np.random.default_rng(20261213)
def seed(name):
    global rng
    rng=np.random.default_rng(zlib.crc32(name.encode()))
def db(n): return 10**(n/20)
def timeline(d): return np.arange(round(SR*d))/SR
def peak(x): return np.max(np.abs(x))
def norm(x): return x/max(1e-9,peak(x))
def rms(x): return np.sqrt(np.mean(x*x))
def unit(x): return x/max(1e-9,rms(x))
def band(x,l=0,h=0,order=2):
    if l and h:
        return signal.sosfilt(signal.butter(order,[l,h],fs=SR,btype='bandpass',output='sos'),x)
    return signal.sosfilt(signal.butter(order,l or h,fs=SR,btype='highpass' if l else 'lowpass',output='sos'),x)
def noise(t,l,h,order=2):
    n=len(t)
    return unit(band(rng.standard_normal(n+2600),l,h,order)[-n:])
def curve(t,values):
    if isinstance(values[0],(tuple,list)):
        x,y=zip(*values)
    else:
        x,y=np.linspace(0,1,len(values)),values
    return PchipInterpolator(x,y)(t/max(t[-1],1/SR))
def drift(t,rate=16):
    return curve(t,rng.standard_normal(max(4,round(t[-1]*rate)+1)))
def sine(f,phase=0): return np.sin(TAU*np.cumsum(f)/SR+phase)
def decay(t,d,rise=.0003):
    return (1-np.exp(-t/rise))*np.exp(-t/d)
def edges(t,a=.001,b=.002):
    return np.sin(np.minimum(t/a,1)*np.pi/2)**2*np.sin(np.minimum((t[-1]-t)/b,1)*np.pi/2)**2
def add(x,at,y,gain=1.):
    n=round(at*SR)
    m=min(len(x)-n,len(y))
    if m>0: x[n:n+m]+=y[:m]*gain

def resonances(t,modes):
    y=0*t
    for f,g,tau in modes:
        y+=g*np.sin(TAU*t*f*rng.uniform(.989,1.011))*decay(t,tau,.00013)
    return norm(y)
def table_tap(soft=1):
    t=timeline(.135)
    body=resonances(t,[(154,.32,.019),(231,.58,.012),(365,.68,.013),
                         (520,.48,.008),(892,.23,.008),(1262,.09,.006)])
    y=body+.33*noise(t,140,1100)*decay(t,.009)+.15*noise(t,1100,3200)*decay(t,.004)
    return norm(band(y,70,2400/soft))*edges(t,.0002,.003)
def ceramic():
    t=timeline(.54)
    # The brush handle excites the rim, then rocks against the outside.
    y=.47*resonances(t,[(757,.05,.052),(1685,1.,.049),(1714,.26,.048),
           (2977,.56,.039),(4273,.21,.026),(7645,.13,.01)])
    y+=.29*noise(t,1300,8200)*decay(t,.0028,.00008)
    add(y,0,table_tap(.75),.47)
    add(y,.038,table_tap(),.063)
    return norm(y)*edges(t,.00013,.004)

def bubble(f,d=None,bend=.24):
    """An air pocket briefly compresses as it closes in the liquid."""
    d=d or np.clip(7/f,.003,.020)
    t=timeline(d*7)
    freq=f*(1+bend*(1-np.exp(-t/(d*1.5)))+.006*drift(t,190))
    amp=decay(t,d,min(d/4,.0021))
    y=sine(freq)*amp+.12*sine(2.012*freq)*amp**1.5+.115*noise(t,f*.5,min(f*2,18000))*amp
    return norm(y)*edges(t,.00015,.002)
def droplet(size=1):
    t=timeline(.455)
    y=np.zeros_like(t)
    # Paper flexes first. Wet fan, meniscus, and discrete beads have different attacks.
    add(y,0,table_tap(1.4),.39)
    for lo,hi,amp,tau,at in [(220,800,.51,.023,0),(750,2600,.62,.017,.0004),
                 (1600,7100,.48,.012,.00025),(5000,10800,.11,.008,0),
                 (720,1700,.26,.028,.021),(2800,5700,.12,.036,.013)]:
        z=noise(t,lo,hi)*decay(t,tau*size,.00065)*np.exp(.46*drift(t,370))
        add(y,at,norm(z),amp)
    for at,f,amp,tau,bend in [(0.003,245,.72,.024,.58),(.011,372,.48,.018,.57),
                       (.0195,587,.365,.021,.58),(.026,917,.176,.007,.41),
                       (.035,420,.28,.017,.39),(.046,1590,.13,.006,.44),
                       (.062,1010,.18,.014,.43),(.081,670,.13,.012,.48)]:
        add(y,at*size,bubble(f/size,tau*size,bend),amp)
    for j in range(33):
        delay=min(.168,rng.exponential(.033)+.005)
        f=np.exp(rng.uniform(np.log(670),np.log(5800)))
        g=rng.uniform(.025,.145)*np.exp(-delay/.070)
        add(y,delay*size,bubble(f,None,rng.uniform(.11,.63)),g)
    for delay,f,g in [(.093,1800,.10),(.137,945,.139),(.184,1450,.057)]:
        add(y,delay*size,bubble(f/size,.005,.38),g)
    return norm(y)*edges(t,.0001,.004)

def brush(duration,pressure,wet=.48):
    t=timeline(duration)
    speed=curve(t,pressure)
    # Fibres drag across a fixed rough surface. The spatial grain rate follows the stroke.
    v=np.clip((.45+speed*.77)*np.exp(.11*drift(t,17)),.22,1.85)
    idx=np.cumsum(v)
    space=np.arange(int(idx[-1])+3)/SR
    paper=np.interp(idx,space*SR,.5*noise(space,200,930)+noise(space,1150,3800)+.5*noise(space,3500,8200))
    body=noise(t,165,465)*.18+noise(t,450,1150)*.37+noise(t,1110,1880)*.23
    dry=noise(t,3300,7700)*.24+noise(t,7400,12200)*.09
    clumps=np.exp(.15*drift(t,53)+.11*drift(t,165))
    tooth=rng.standard_normal(len(t))*(rng.random(len(t))<(.0024+speed*.008))
    tooth=unit(band(tooth,870,6100))
    # The longitudinal rasp comes from individual rows of paper grain.
    rough=np.sin(np.cumsum(v*(97+17*drift(t,14)))*TAU/SR)
    fine=np.sin(np.cumsum(v*(163+58*drift(t,39)))*TAU/SR)
    fibers=paper*(1+.37*rough+.23*fine)
    y=(.39*fibers+body+dry+tooth*.23)*clumps
    y=band(y,145,9700-2850*wet)
    y*=speed*edges(t,.009,.025)
    y=norm(np.tanh(y*.46))
    add(y,0,table_tap(1.8),.45+wet*.12)
    # Little air pockets break in the belly of a loaded brush.
    for _ in range(int((duration*48+7)*wet)):
        at=rng.uniform(.002,duration*.86)
        f=np.exp(rng.uniform(np.log(530),np.log(2880)))
        add(y,at,bubble(f,None,.15),wet*rng.uniform(.075,.23)*(.68+.48*speed[int(at*SR)]))
    add(y,.004,bubble(rng.uniform(530,880),.008,.21),wet*.34)
    return norm(y)*edges(t,.00023,.005)
def dab(duration):
    t=timeline(duration)
    y=.37*brush(duration,[.24,1,.40,.25,.15,.47,0],.9)
    add(y,.002,droplet(.63),.69)
    add(y,duration-.063,bubble(1120,.004,.39),.24)
    return norm(y)*edges(t,.00011,.006)
def dunk():
    t=timeline(.819)
    y=.33*brush(.819,[.10,.92,.3,.52,.85,.47,.35,.65,.5,0],.96)
    add(y,.016,droplet(.8),.40)
    for at,f,g in [(.044,401,.26),(.072,854,.21),(.103,458,.15),(.297,1220,.13),
                   (.413,793,.21),(.435,440,.18),(.48,1012,.14),(.662,825,.13)]:
        add(y,at,bubble(f,.013,.4),g)
    add(y,.46,ceramic(),.092)
    return norm(y)*edges(t,.0003,.008)
def lift():
    t=timeline(1.1)
    y=(.17*noise(t,330,970)+.13*noise(t,1320,3440)+.052*noise(t,3500,6860))
    y*=curve(t,[0,.64,.86,.52,.28,.22,.16,.12,.02,.11,.12,.0])*np.exp(.19*drift(t,85))
    for at,f,g in [(.046,800,.15),(.137,1260,.17),(.182,494,.29),(.215,809,.32),
                   (.254,1415,.19),(.273,1990,.12),(.43,650,.11),(.808,1540,.08),(.997,988,.095),
                   (1.022,1160,.103),(1.058,1650,.11)]:
        add(y,at,bubble(f,.009,.46),g)
    return norm(y)*edges(t,.008,.009)
def arc(duration,bright=False):
    t=timeline(duration)
    # Slow-motion gesture. Reverse the tiny suction at release and open out to air.
    y=(.39*noise(t,148,410)+.17*noise(t,410,880)+.11*noise(t,820,2060)+.034*noise(t,2500,6200))
    y*=curve(t,[0,.31,.43,.28,.26,.39,.52,.88,1,.61,.0])
    y=norm(y)
    if not bright:
        add(y,0,bubble(660,.023,.37),.34)
        add(y,.018,bubble(1090,.013,.48),.19)
    add(y,duration-.132,bubble(590 if bright else 320,.018,.45)[::-1],.18)
    return norm(y)*edges(t,.006,.006)
def sleeve(d,p):
    t=timeline(d)
    y=.66*noise(t,150,540)+.44*noise(t,640,1470)+.18*noise(t,1400,3700)+.082*noise(t,3800,7100)
    y*=np.exp(.21*drift(t,66)+.17*drift(t,122))
    y+=.31*noise(t,280,1150)*np.exp(.44*drift(t,26))
    y*=curve(t,p)*edges(t,.018,.032)
    return norm(y)

def room(outside):
    seed('window' if outside else 'studio')
    t=timeline(.54 if not outside else 1.22)
    result=[]
    for ear in (-1,1):
        x=np.zeros_like(t)
        for at,p,g in [(5.2,.31,.19),(8.4,-.72,.14),(11.8,.05,-.117),(16.3,.88,.072),
                        (19.5,-.9,-.088),(26.1,-.41,.057),(33.9,.69,.043),(41.6,-.22,-.037)]:
            delay=(at*(3.26 if outside else 1)-p*ear*.31)/1000
            x[round(delay*SR)]=g*(1+ear*p*.33)
        x=band(x,105,4500 if outside else 6300)
        late=noise(t,155,3600)*np.exp(-t/(.122 if outside else .055))
        late+=noise(t,1400,5200)*np.exp(-t/(.065 if outside else .028))*.43
        late*=edges(t,.079 if outside else .026,.025)
        x+=late/np.linalg.norm(late)*(.48 if outside else .206)
        result.append(x)
    return result

def spatial(x,pan,outside=0,send=1):
    # Headroom and phase are maintained in mono. The direct ray rolls off at the far ear.
    t=np.arange(len(x))
    pos=pan if np.isscalar(pan) else np.interp(t,[0,len(t)-1],pan)
    roomir=garden_ir if outside else room_ir
    out=np.zeros((len(x)+len(roomir[0])-1,2))
    for ch,sign in enumerate((-1,1)):
        delayed=np.interp(t-np.maximum(0,-pos*sign)*.00048*SR,t,x,left=0)
        dull=band(delayed,0,4250)
        direct=delayed+(dull-delayed)*np.maximum(0,-pos*sign)*.6
        out[:len(x),ch]=direct*np.sqrt(1+sign*pos)
        out[:,ch]+=signal.fftconvolve(x,roomir[ch])*send
    return out
def garden_call(notes,tone=1):
    # Airflow and trills are coherent within each phrase. Coordinates are time, length,
    # pitch shape (kHz), amplitude and any amplitude tremolo (Hz).
    t=timeline(max(a+d for a,d,*_ in notes)+.025)
    out=t*0
    for at,d,shape,level,tr in notes:
        z=timeline(d)
        f=curve(z,shape)*1000*tone
        f*=1+.005*drift(z,125)+.011*np.sin(TAU*z*rng.uniform(23,50))
        env=curve(z,[0,.77,1,.86,.85,.68,0])*np.exp(.091*drift(z,95))
        if tr: env*=.68+.32*np.sin(TAU*tr*z+.6*np.sin(93*z))
        x=sine(f)+.082*sine(f*2.003)+.019*noise(z,1700,7300)
        x+=.055*sine(f*(1.037+.011*drift(z,124)))+.026*noise(z,2300,5250)
        add(out,at,x*env,level)
    return norm(band(out,1220,6000))
def birds(which):
    phrases=[
        [(0,.076,[3.29,3.79,4.18,3.26,2.87],.51,0),(.155,.179,[2.89,3.46,3.69,3.9,3.48,2.42],1,34),
         (.397,.067,[3.29,3.68,3.81,2.97],.73,0),(.541,.13,[3.05,3.67,3.24,2.84,2.4],.72,52)],
        [(0,.167,[2.2,2.72,2.91,2.78,2.24],.8,21),(.228,.1,[2.19,2.78,3.05,2.87],1,0),
         (.346,.13,[2.74,2.87,2.65,2.32,2.48],.65,42),(.63,.094,[3.2,3.61,3.68,3.11],.54,0)],
        [(0,.11,[3.55,4.03,4.35,3.2],1,48),(.23,.12,[3.55,4.05,4.19,3.27],.64,46)],
        [(0,.07,[2.92,3.46,3.82,3.75],.54,0),(.126,.13,[3.75,3.6,3.2,2.6],.75,27),
         (.321,.19,[2.9,3.55,3.42,3.29,2.71,2.2],1,38)],
        [(0,.152,[2.67,2.88,3.27,3.46,3.41,2.8],1,0),(.21,.184,[3.19,3.52,3.57,3.48,3.05],.71,39),
         (.44,.079,[3.03,3.43,3.13,2.79],.68,0),(.555,.069,[3.12,3.53,3.11,2.85],.55,0),
         (.717,.12,[3.59,3.7,3.16,2.6],.43,0)]
    ]
    return garden_call(phrases[which],rng.uniform(.91,1.07))
def atmosphere():
    seed('late afternoon')
    t=np.arange(N)/SR
    mod=curve(t,[.85,1,.88,.79,.84,1.04,1.03,.78,.8,.97,.79,.73,.9,1,.92])
    flow=(noise(t,78,262)*.72+noise(t,212,547)*.50+noise(t,441,1290)*.24+noise(t,1190,3700)*.09)*mod
    outside=curve(t,[.78,.89,1,.86,.51,.63,.45,.65,.98,1,.89,.60,.44,.72,.91,.69,.47,.63,.55,.8,.98,.92,1])
    leaves=(noise(t,1720,5060)*.102+noise(t,860,2170)*.193+noise(t,4070,8800)*.041)
    leaves*=outside*np.exp(.18*drift(t,1.45)+.039*drift(t,21))
    out=np.zeros((N,2))
    for ch in (0,1):
        air=noise(t,118,585)*.36+noise(t,450,1600)*.15+noise(t,1800,5800)*.061
        diffuse=noise(t,130,350)*.18+noise(t,1500,4200)*.086
        out[:,ch]=flow+leaves*(.78+.37*ch)+air*mod+diffuse*outside
    return out*db(-47.6)/rms(out)

def wav(path,a):
    sf.write(DIR/path,a,SR,subtype='PCM_24')

def main():
    global room_ir,garden_ir
    room_ir,garden_ir=room(False),room(True)
    ambient=atmosphere()
    effects=np.zeros_like(ambient)
    events=[]
    def event(at,name,desc,level,pan,fn,*args,far=False,send=1):
        seed(name)
        source=fn(*args)
        y=spatial(band(source,68,12900),pan,far,send)
        y=norm(y)*db(level)
        add(ambient if far else effects,at,y)
        events.append((at,name,desc,'ambience' if far else 'effects',level,pan,len(source),y))
    for j,(at,idx,level,pos) in enumerate([
                    (.41,0,-41.5,.43),(1.58,2,-48,-.39),(2.68,3,-45.5,.38),
                    (6.8,2,-51,.51),(11.97,1,-51,-.46),(14.76,4,-42.2,.47),
                    (15.91,2,-46,-.34),(16.68,3,-45.4,.4),(19.32,2,-52,.5),
                    (23.32,3,-49,-.35),(27.53,1,-50,.45),(30.46,2,-49,.3),
                    (34.81,3,-50,-.38),(38.75,4,-44.2,.36),(40,2,-46.5,-.48),
                    (41.16,0,-43,.39),(42.47,3,-46,.37)]):
        event(at,'bird_%02d'%(j+1),'Птицы за окном',level,pos,birds,idx,far=True,send=1.17)
    event(.12,'sea_1','Кисть проводит первую волну',-18,(-.28,-.02),brush,.68,[.12,.86,1,.8,.45,.28,.63,.91,.74,.28,0],.48)
    event(1.45,'sea_2','Второй изгиб волны',-19,(-.23,.09),brush,.95,[.1,.63,.9,.55,.34,.6,1,.93,.59,.36,.13,0],.59)
    event(2.411,'sea_lift','Кончики щетины отрываются',-32,.09,bubble,1035,.003,.18)
    event(3.821,'lean','Мальчик наклоняется, шуршит рукав',-25,(.5,.22),sleeve,1.22,[0,.58,.84,.21,.07,.32,.48,1,.44,.37,.18,.27,0])
    event(5.70,'blue','Кисть опускается в краску',-17,.26,dunk)
    event(6.53,'rim','Деревянный черенок задевает край баночки',-18.5,.27,ceramic,send=1.22)
    event(7,'lift','Напитанная водой кисть поднимается',-20.5,(.28,.12),lift)
    event(8.10,'fall','Капля вытягивается и падает',-25,(.12,.02),arc,.64,send=1.33)
    event(8.75,'splat','Большая клякса на открытке',-5,.02,droplet,1,send=.91)
    event(8.952,'flinch','Мальчик отдёргивает руку',-30,(.18,.34),sleeve,.454,[0,.71,1,.4,.3,.11,0])
    event(12.82,'shift','Тихий шорох рукава',-34,.31,sleeve,.65,[0,.33,.95,.51,.65,.32,.03,0])
    event(16.97,'look','Девочка переводит взгляд и тянется к кисти',-29,(-.35,-.21),sleeve,.67,[0,.25,.68,1,.42,.21,.29,0])
    event(18.85,'tail_1','Первая лопасть хвоста',-17.8,(-.23,-.04),brush,.782,[.15,.92,.89,.51,.26,.39,.8,1,.73,.24,0],.52)
    event(19.723,'tail_2','Вторая лопасть хвоста',-18.8,(-.05,-.19),brush,.777,[.2,.55,.68,.77,1,.8,.51,.38,.5,.24,0],.62)
    event(20.8,'eye','Точечный мазок, глаз кита',-18.4,.095,dab,.486)
    event(21.62,'smile','Улыбка большого кита',-18.5,(.004,.19),brush,1.1,[.1,.47,.85,.99,.88,.63,.45,.39,.66,.92,.69,.38,.16,0],.55)
    event(22.83,'reveal','Кисть отходит от бумаги',-23,.19,bubble,921,.009,.38,send=1.42)
    event(25.37,'turn','Мальчик поворачивается',-34,.24,sleeve,.48,[0,.3,.66,1,.64,.18,0])
    event(30.927,'ready','Мальчик протягивает кисточку',-28.2,(.41,.18),sleeve,.488,[0,.57,.95,.41,.24,.37,0])
    event(31.5,'swoop','Вторая капля в воздухе',-25,(.22,.10),arc,.47,True)
    event(32,'plop','Клякса поменьше',-9.1,.1,droplet,.76,send=.94)
    event(32.65,'small_1','Хвост китёнка, начало',-19.5,(.08,.18),brush,.518,[0,.92,.78,.47,.91,.44,0],.71)
    event(33.24,'small_2','Хвост китёнка, короткий мазок',-20.5,(.18,.06),brush,.392,[.12,.46,.95,.57,.32,0],.55)
    event(33.859,'small_eye','Глаз китёнка',-21,.205,dab,.285)
    event(34.358,'small_smile','Улыбка китёнка',-19,(.13,.26),brush,.992,[.05,.53,.86,.72,.4,.5,.91,.82,.21,0],.58)
    event(35.63,'still','Руки отходят от открытки',-30,(-.09,-.31),sleeve,.427,[0,.38,.98,.66,.19,0])

    t=np.arange(N)/SR
    space=np.interp(t,[0,7.2,8.12,8.74,8.9,10.1,17.3,18.5,22.85,23.68,30.82,31.72,32.15,33.4,37.65,39.6,44],
                        [1,1,.68,.4,.54,1,1,.89,.72,1,1,.67,.85,1,1,1.1,1.06])
    space*=edges(t,.115,1.15)
    ambient*=space[:,None]
    gain=db(-5)/peak(ambient+effects)
    ambient*=gain
    effects*=gain
    for name,y in [('foley',ambient+effects),('ambience',ambient),('effects',effects)]:
        wav(name+'.wav',y)
        print(name,'peak %.2f dBFS, RMS %.2f dBFS, corr %.2f'%(20*np.log10(peak(y)),20*np.log10(rms(y)),np.corrcoef(y.T)[0,1]))
    with (DIR/'cues.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f)
        w.writerow(['start_s','start_sample','gesture_end_s','with_room_end_s','track','event','source','peak_dBFS','pan_Lneg_Rpos'])
        w.writerow(['0.000','0','44.000','44.000','ambience','Комната, лёгкий ветер за окном','render.py / atmosphere','','stereo'])
        for at,name,desc,track,level,pan,n,y in sorted(events):
            if track=='ambience':
                y=y[:N-round(SR*at)]*space[round(SR*at):round(SR*at)+len(y),None]
            path='shots/'+name+'.wav'
            wav(path,y*gain)
            w.writerow(['%.3f'%at,round(at*SR),'%.3f'%(at+n/SR),'%.6f'%(at+len(y)/SR),track,desc,path,'%.2f'%(20*np.log10(peak(y)*gain)),str(pan)])

if __name__=='__main__': main()
