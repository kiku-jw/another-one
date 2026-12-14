"""The windblown fringe and tied-up copper bun are sculpted as flowing ribbons."""
from atelier import *
def hair(r):
    rng=random.Random(238 if r.g else 206)
    name=r.name
    outer=mat(name+' • strands',r.hair2,.435,spec=.30,sheen=.068,vc=True)
    solid=mat(name+' • roots',r.hair1,.50,spec=.27,sheen=.048)
    brilo=[mat(name+' • wisp '+str(i),mix(r.hair1,r.hair3,q),.446,spec=.285,sheen=.043) for i,q in enumerate([.015,.21,.39,.65])]
    def lock(points,width,height=None,c=.5,hint=(0,-1,.15),twist=.0,taper=(.4,.6),n=24,glints=3,tag='Tress',p=None,mess=0):
        pts=cat(points,4)
        if height is None:height=.74*width
        a,b=taper
        shape=lambda t: max(.008,sin(t*pi)**(lerp(a,b,t))*(1.16-.39*t))
        wr=lambda t:width*shape(t)
        hr=lambda t:height*shape(t)
        variation=rng.random()*6
        def facet(k,t):
            return 1+.028*sin(k*7+1.7*t+variation)+.019*sin(k*11+t*2+variation)+mess*sin(4*k-4*t+variation)
        vs,fr=profile_path(pts,wr,hr,hint,n,twist,facet)
        colors=[]
        for i in range(len(pts)):
            t=i/(len(pts)-1)
            for j in range(n):
                q=tau*j/n
                v=(.80+.16*sin(5*q+2*t+variation)+.095*sin(11*q-t+variation))*(.52+.32*sin(t*pi)+.19*t)
                colors.append(mix(r.hair1,r.hair3,clamp(c*v)))
        o=mesh(tag,vs,grid(n,len(pts),True),outer,p if p else r.head,colors,1 if n<21 else 0)
        for j in range(glints):
            a=pi*(.135+.74*(j+rng.uniform(.15,.85))/glints)
            aa=a+rng.uniform(-.17,.17)
            rr=rng.uniform(.0019,.0048)
            pnts=[]
            for k,(pt,x,y) in enumerate(fr):
                t=k/(len(fr)-1)
                w=lerp(a,aa,smooth(t))+.024*sin(8*t+variation)
                f=facet(w,t)*1.00
                pnts.append(pt+f*(x*cos(w)+y*sin(w)))
            curve('Hair light',pnts,rr,brilo[rng.choice([0,1,2,3])],p if p else r.head,radii=lambda f:.045+sin(pi*f)**.74,res=1)
        return o
    def cap():
        h=25;n=88;vs=[]
        for j in range(h):
            t=j/(h-1)
            for i in range(n):
                a=tau*i/n;edge=.475+.073*sin(a*3+.3) if r.g else .537+.045*sin(3*a-.51)
                e=lerp(-.578,edge,ease(cos(a),-.32,.77))
                e-=.158*ga(abs(sin(a))-.823,cos(a)-.545,.22,.33)
                angle=lerp(math.asin((e-.10)/1.138),pi/2-.001,t)
                q=cos(angle);w=1.021 if r.g else 1.037
                vs.append((w*q*sin(a),.08-1.027*q*cos(a),.105+1.153*sin(angle)))
        o=mesh(name+' • Hairline',vs,grid(n,h,True),solid,r.head,subs=1)
        thick=o.modifiers.new('Soft silhouette','SOLIDIFY');thick.thickness=.055
    cap()
    if r.g:
        # Ribbed locks wrap back from the temples around an offset crest.
        for i in range(15):
            k=(i+.5)/15;ang=.9+4.45*k;pts=[]
            for f in np.linspace(0,1,8):
                z0=-.48+.84*ease(cos(ang),-.47,.67);theta=lerp(math.asin((z0-.1)/1.14),1.36,f)
                x=1.012*sin(ang+.21*f)*cos(theta)-.22*f*f
                y=.09-1.028*cos(ang+.21*f)*cos(theta)+.22*f*f
                z=.10+1.134*sin(theta)
                pts.append((x,y,z))
            lock(pts,.183,.088,c=rng.uniform(.14,.39),hint=lambda a,t:(a.x,a.y-.08,a.z-.1),taper=(.32,.48),n=16,glints=2)
        pony=group('Ribbon • follow through',r.head,(-.307,.235,1.082),(.19,-.28,-.24));r.pony=pony
        gold=mat('Golden cotton','ffac2b',.69,spec=.22,sheen=.17,noise=(105,.13,.0025))
        ball('Hair ribbon',(0,0,.028),(.38,.345,.126),gold,pony,n=40)
        for i in range(18):
            a=tau*i/18
            ball('Gather',(sin(a)*.30,cos(a)*.30,.015+.019*sin(a*3)),(.116,.131,.106),gold,pony,rot=(0,.12*sin(a),-a),n=14,subs=1)
        ball('Chignon',(-.028,.03,.384),(.564,.493,.46),solid,pony,n=36)
        for i in range(13):
            a=i*tau/13;pts=[]
            for t in np.linspace(0,1,8):
                ang=a+.92*t;d=.57*sin(pi*(t*.83+.103))
                pts.append((-.024+sin(ang)*d,cos(ang)*d*.92,.389-.448*cos(pi*t)))
            lock(pts,.153,.089,rng.uniform(.225,.52),hint=lambda pt,t:(pt.x,pt.y,pt.z-.38),twist=.15,taper=(.48,.5),n=18,glints=2,p=pony)
        lock([(-.415,.19,.402),(-.526,-.17,.49),(-.33,-.394,.693),(.11,-.353,.788),(.36,-.175,.617),(.47,.145,.325)],.169,.105,.51,p=pony,hint=(0,-1,.63))
        lock([(-.437,.028,.465),(-.422,-.075,.736),(-.214,-.107,.87),(.135,.006,.776),(.45,.057,.46)],.155,.102,.48,p=pony,hint=(0,-1,.87),glints=4)
        # Asymmetric side-swept fringe. Shape is preserved above the eyebrows.
        lock([(.35,-.26,1.06),(.15,-.665,1.002),(-.19,-.921,.840),(-.51,-.884,.677),(-.755,-.670,.456),(-.945,-.364,.214),(-.93,-.24,-.111)],.239,.145,.52,hint=(0,-1,.36),twist=.15,taper=(.27,.64),glints=6)
        lock([(.416,-.333,1.00),(.227,-.765,.866),(-.012,-.948,.67),(-.363,-.966,.542),(-.652,-.811,.50),(-.796,-.654,.35)],.126,.086,.49,hint=(0,-1,.15),taper=(.35,.69),glints=4)
        lock([(.335,-.202,1.033),(.164,-.514,1.155),(-.238,-.664,1.111),(-.64,-.659,.928),(-.883,-.449,.64),(-.987,-.135,.324)],.19,.124,.432,hint=(0,-1,.7),taper=(.23,.54),glints=5)
        lock([(.303,-.274,1.048),(.492,-.624,.835),(.65,-.75,.67),(.814,-.583,.463),(.941,-.344,.25),(.891,-.288,-.075)],.172,.151,.46,hint=(.6,-1,.32),glints=4)
        lock([(.234,-.19,1.117),(.51,-.347,1.04),(.813,-.412,.79),(.957,-.286,.496),(.969,-.13,.204)],.183,.103,.42,hint=(.85,-1,.52),glints=4)
        for s in [-1,1]:
            lock([(s*.833,-.316,.545),(s*.902,-.411,.211),(s*.878,-.35,-.018),(s*.81,-.372,-.233),(s*.84,-.373,-.365),(s*.92,-.371,-.403)],.066,.055,.41,hint=(s*.43,-1,0),twist=.25,taper=(.27,.89))
        # Tortoiseshell barrette and a single daisy.
        clip=group('Petal clip',r.head,(.748,-.894,.671),(.39,.30,.62))
        petal=mat('Petals','ffefba',.47,sss=.09)
        for j in range(6):
            a=j*tau/6
            ball('Daisy',(sin(a)*.087,-.035,cos(a)*.087),(.047,.036,.087),petal,clip,rot=(.16,a,0),n=18,subs=1)
        ball('Pollen',(0,-.077,0),(.073,.043,.071),mat('Golden pollen','ff9b18',.56,noise=(12,.12,.007)),clip,n=22)
        for k in range(4):
            pts=cubic([(.152-k*.039,-.912,.71),(-.13,-1.056,.384-.014*k),(-.511,-.993,.508-.02*k),(-.676,-.764,.38-.021*k)],28)
            curve('Fine strand',pts,.0037 if k!=1 else .005,brilo[k],r.head,lambda t:.065+sin(pi*t)**.55,res=1)
    else:
        # Loose curls taper in two rows and turn off-centre in front.
        for i in range(16):
            a=.64+5.0*(i+.5)/16
            edge=-.489+.83*ease(cos(a),-.57,.68)
            nodes=[]
            for t in np.linspace(0,1,7):
                b0=lerp(math.asin((edge-.10)/1.17),1.48,t);u=a-.28*t
                nodes.append((1.024*sin(u)*cos(b0),.081-1.021*cos(u)*cos(b0),.108+1.16*sin(b0)))
            lock(nodes,.195,.122,rng.uniform(.151,.35),hint=lambda pt,t:(pt.x,pt.y-.08,pt.z-.1),n=16,glints=1,taper=(.54,.28),mess=.046)
        for i in range(8):
            t=i/7;x=-.95+1.9*t
            z=1.31-.50*x**2+.038*sin(11*t);y=-.12+.20*x*x
            pts=[(x*.69,y+.51,z-.28),(x*.85-.095,y+.23,z-.049),(x-.064,y-.1,z+.012),(x+.062,y-.32,z-.065),(x+.049,y-.496,z-.272)]
            lock(pts,.236,.197,rng.uniform(.19,.39),hint=(0,-.79,.91),twist=.62,n=18,glints=3,mess=.054)
        front=[
            ([(-.61,-.214,.859),(-.89,-.43,.717),(-.98,-.425,.52),(-.964,-.345,.237),(-.809,-.368,.022)],.173,.35),
            ([(-.24,-.417,1.034),(-.555,-.68,.915),(-.808,-.634,.755),(-.835,-.682,.514),(-.72,-.704,.392),(-.607,-.773,.488)],.216,.39),
            ([(.15,-.238,1.086),(-.15,-.632,1.046),(-.441,-.848,.819),(-.596,-.873,.623),(-.553,-.866,.447),(-.43,-.908,.342)],.209,.404),
            ([(.37,-.312,1.059),(.21,-.67,.992),(-.025,-.864,.83),(-.212,-.977,.64),(-.211,-1.011,.478),(-.059,-.969,.343),(.026,-.923,.433)],.228,.464),
            ([(.568,-.352,1.036),(.488,-.656,.896),(.326,-.862,.739),(.213,-.953,.56),(.241,-.967,.456),(.361,-.85,.335)],.182,.42),
            ([(.744,-.239,.837),(.735,-.557,.775),(.593,-.76,.631),(.533,-.815,.492),(.593,-.76,.351),(.72,-.651,.362)],.165,.33),
            ([(.796,-.132,.80),(.941,-.366,.615),(.888,-.539,.413),(.849,-.468,.20),(.931,-.277,.077)],.163,.32)]
        for i,(pts,w,c) in enumerate(front):
            pts=[(x,y,z+(.176 if 1<=i<=5 else .065)*ease(1.15-z,.0,.73)) for x,y,z in pts]
            lock(pts,w,w*.764,c,hint=(.11,-1,.51),twist=.46,taper=(.29,.70),glints=5,mess=.062,n=28)
        lock([(-.593,.035,1.034),(-.501,-.109,1.355),(-.317,-.149,1.475),(-.09,-.212,1.455),(.074,-.222,1.344)],.129,.09,.365,hint=(0,-.51,1),glints=3)
        lock([(-.652,-.21,.937),(-.57,-.283,1.173),(-.786,-.213,1.313),(-.888,-.182,1.245),(-.894,-.223,1.15)],.093,.083,.37,hint=(0,-.47,1),glints=3)
