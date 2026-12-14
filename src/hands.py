"""Articulated forearms, custom finger poses, real brush contact and two paint drops."""
from atelier import *
from cues import put,qput,where
from types import SimpleNamespace
from paths import *

# Rigid palms have different relaxed and tripod-grip poses, with separate knuckle and nail detail.
def finger(name,path,r,p,rad,nail=False):
    pts=cat(path,5)
    dx=(pts[-1]-pts[-2]).normalized()
    pts.extend([pts[-1]+dx*rad*t for t in [.3,.56,.77,.91,.975]])
    def profile(t):
        i=t*(len(pts)-1)
        if i>len(pts)-6:return rad*.85*[.948,.803,.626,.419,.099][min(4,round(i-(len(pts)-5)))]
        return rad*(1.11-.26*t+.048*sin(3.65*pi*t))
    obj0,fr=sweep(name,pts,profile,None,r.plain,p,n=12,subs=1,hint=(0,-1,0))
    if nail:
        c=mat(r.name+' • fingertip',mix(r.tone,'f6beab',.38),.43,sss=.11)
        b=pts[-6];t=(pts[-6]-pts[-8]).normalized();u=V((0,-1,.46));nor=(u-u.dot(t)*t).normalized()
        uv=nor.cross(t).normalized()
        n=ball('Nail',b+nor*(rad*.802)-t*rad*.08,(rad*.587,rad*.129,rad*.746),c,p,n=18)
        n.rotation_mode='QUATERNION';n.rotation_quaternion=M([uv,nor,t]).transposed().to_quaternion()
    return obj0
def brush(r):
    g=r.g;rt=group('Brush • '+r.name);r.brush=rt
    metal=mat('Polished nickel','d3d8d8',.227,metal=.92)
    crimp=mat('Warm ferrule','e7a552',.242,metal=.78)
    lacquer=mat('Paintbrush '+r.name,'d44531' if g else '309680',.35,coat=.26)
    ivory=mat('Ivory enamel','fff1ce',.32,coat=.16)
    point=mat('Ultramarine wet','06467a' if g else '1068a9',.251,coat=.32,spec=.38)
    lathe('Handle',[(.235,.029),(.302,.031),(.377,.034),(.462,.0355),(.571,.035),(.85,.029),(.988,.024),(1.034,.019),(1.044,.014),(1.05,.004)],lacquer,rt,n=25,subs=1)
    for z in [.771,.804,.959]:
        torus('Lacquer stripe',(0,0,z),.03045 if z<.90 else .025,.00298 if z<.89 else .005,ivory,rt,n=32)
    lathe('Ferrule',[(.139,.032),(.143,.038),(.155,.04),(.238,.036),(.267,.036),(.273,.036),(.28,.035),(.284,.029)],metal,rt,n=28,subs=1)
    for z in [.16,.248,.265]:torus('Collar',(0,0,z),.04 if z<.21 else .037,.0036,crimp,rt,n=28)
    bristle=lathe('Blue tip',[(.0,.0013),(.012,.011),(.038,.023),(.073,.036),(.096,.039),(.133,.035),(.15,.035),(.156,.03)],point,rt,n=28,subs=1)
    for i in range(20):
        a=tau*i/20
        path=cubic([(.003*sin(a),-.003*cos(a),.005),(.033*sin(a+.10),-.033*cos(a+.10),.044),(.044*sin(a),-.044*cos(a),.089),(.033*sin(a),-.033*cos(a),.148)],10)
        curve('Horsehair',path,.0015,mat('Indigo','113f71',.344,coat=.12),rt,lambda t:.13+.94*sin(pi*t)**.62,res=1)
    grip=group('Hand • tripod',rt,(0,0,.406),(0,-.594,.0))
    # The local +X side is the wrist. The index wraps the shaft above the middle finger.
    ball('Palm',(.165,.039,.006),(.148,.116,.114),r.plain,grip,rot=(.1,.066,.26),n=30,subs=1)
    ball('Heel of hand',(.221,.073,.016),(.124,.110,.114),r.plain,grip,n=26,subs=1)
    finger('Index',[(.178,-.006,.060),(.131,-.053,.085),(.056,-.081,.097),(.001,-.082,.08),(-.037,-.056,.044),(-.039,-.021,.008)],r,grip,.039,True)
    finger('Middle',[(.179,-.034,.007),(.121,-.071,.015),(.051,-.083,.001),(-.018,-.064,-.018),(-.049,-.048,-.045),(-.051,-.008,-.070)],r,grip,.038,True)
    finger('Ring',[(.192,-.038,-.04),(.15,-.068,-.047),(.09,-.085,-.071),(.053,-.064,-.10),(.034,-.026,-.114),(.045,.009,-.115)],r,grip,.035,True)
    finger('Pinky',[(.204,-.026,-.064),(.178,-.058,-.091),(.13,-.068,-.128),(.112,-.039,-.146),(.108,-.008,-.145),(.123,.018,-.135)],r,grip,.029,True)
    ball('Thenar',(.124,.102,.025),(.108,.083,.087),r.plain,grip,rot=(-.27,-.07,.34),n=22)
    finger('Thumb',[(.146,.104,.034),(.105,.114,.042),(.048,.097,.05),(.003,.066,.036),(-.020,.052,.005)],r,grip,.049,False)
    r.grip=grip
def resting_hand(r):
    palm=r.anchor=group('Hand • rest')
    ball('Palm rest',(0,0,.034),(.132,.157,.071),r.plain,palm,n=24,subs=1)
    for i,(x,y,rad) in enumerate([(-.088,-.224,.034),(-.024,-.254,.037),(.043,-.241,.035),(.102,-.206,.029)]):
        finger('Resting finger',[(x*.86,-.049,.044),(x,-.111,.045),(x*1.08,y*.735,.032),(x*1.19,y,.001)],r,palm,rad,True)
    finger('Resting thumb',[(-.072,.059,.018),(-.121,.011,.016),(-.151,-.057,.012),(-.174,-.123,.000)],r,palm,.045)
def dress_arm(r,s):
    arm=SimpleNamespace(side=s)
    up=arm.up=group('Upper arm | '+str(s))
    fore=arm.fore=group('Forearm | '+str(s))
    # Canonical limb length 1. The motion curves retarget it at the elbow.
    lathe('Upper arm',[(.001,.086),(.05,.126),(.19,.138),(.51,.119),(.81,.112),(.944,.111),(1.0,.108),(1.055,.089),(1.093,.06),(1.119,.001)],r.plain,up,n=24,subs=1)
    lathe('Short sleeve',[(-.179,.014),(-.151,.102),(-.09,.162),(.005,.184),(.135,.188),(.254,.18),(.333,.167),(.413,.18),(.457,.174),(.48,.162),(.476,.146),(.453,.142)],r.tee,up,n=28,subs=1)
    lathe('Piping',[(.391,.178),(.4,.182),(.439,.185),(.465,.177),(.469,.169)],r.cream if r.g else r.trim,up,n=30,subs=1,cap=False)
    torus('Chain stitch',(0,0,.366),.175,.0046,r.trim if r.g else r.cream,up,n=32)
    if r.g:
        for u in [.145,.212]:torus('Shirt detail',(0,0,u),.186 if u<.16 else .183,.008,r.cream,up,n=32)
    lathe('Forearm',[(-.129,.003),(-.111,.059),(-.070,.091),(-.012,.106),(.11,.118),(.292,.122),(.516,.106),(.842,.087),(.981,.084),(1.026,.086),(1.067,.071),(1.121,.021)],r.plain,fore,n=28,subs=1)
    if r.g and s==-1:
        for i,c in enumerate(['ffb32f','109596','ee5941']):
            torus('Friendship bracelet',(0,0,.789+i*.031),.093,.0124,mat('Cotton '+c,c,.67,sheen=.16),fore,n=34)
        ball('Bracelet bead',(.072,-.062,.827),(.022,.022,.031),r.cream,fore,n=14)
    return arm
def arms(r):
    collection(r.name+' | gestures')
    r.sign=-1 if r.g else 1
    brush(r);resting_hand(r)
    r.arms=[dress_arm(r,r.sign),dress_arm(r,-r.sign)]
def brushpose(r,t):
    # A short lift between two strokes is a separate gesture with a curved path.
    g=r.g;s=r.sign
    active=(0,1,4,5,2,3) if g else (6,7,8,9)
    lean=.56+.042*sin(2.35*t);twist=.486+.078*sin(1.5*t)
    for i in active:
        a,b,wh,mark,knots=GESTURES[i]
        if a<=t<=b:
            x,y,z=at(i,t);v=(t-a)/(b-a)
            return V(world(x,y,-.004-.10*z)),lean+.044*sin(2*pi*v),twist+.073*cos(pi*v)
    links=[(0,1),(2,3),(3,4),(4,5)] if g else [(6,7),(7,8),(8,9)]
    for i,j in links:
        a=GESTURES[i][1];b=GESTURES[j][0]
        if a<t<b:
            q=(t-a)/(b-a);k=smooth(q)
            x,y,z=at(i,a);u,v,w=at(j,b)
            h=.013+min(.15,(b-a)*.43)
            p=V(world(lerp(x,u,k),lerp(y,v,k),sin(pi*q)*h-.004))
            return p,lean+.068*sin(q*pi),twist-.073*cos(q*pi)+.053*sin(pi*q)
    def tr(sec,i,where0,h=.0,p=.58,u=.47):
        x,y,z=at(i,GESTURES[i][where0]);return (sec,*world(x,y,h),p,u)
    if g:
        path=[tr(-.2,0,0,.12),tr(.12,0,0,-.005),tr(2.40,1,1,-.004),tr(2.59,1,1,.116,.64,.52),
           (3.20,-.87,.02,.24,.67,.44),(3.88,-.94,.005,.185,.61,.56),(4.7,-1.038,.057,.177,.72,.43),
           (5.68,-.958,-.07,.185,.58,.36),(6.24,-.89,-.107,.233,.653,.51),(7.6,-.972,-.162,.181,.56,.31),
           (8.735,-.90,-.131,.203,.57,.53),(9.03,-1.041,-.076,.392,.71,.44),(9.42,-.958,-.103,.314,.683,.33),
           (10.16,-.825,-.195,.373,.51,.31),(10.86,-.978,-.065,.263,.687,.43),(12.7,-1.075,-.012,.165,.76,.412),
           (14.91,-1.061,-.016,.149,.75,.41),(16.91,-1.054,-.011,.171,.75,.51),
           (17.41,-.915,-.02,.311,.636,.471),(18.07,-.816,-.087,.364,.697,.361),
           tr(18.54,2,0,.186,.584,.43),tr(18.85,2,0,-.006),tr(22.72,5,1,-.004,.57,.447),tr(22.783,5,1,.054,.586,.424),
           (23.065,-.812,-.227,.211,.741,.415),(23.39,-.934,-.142,.271,.71,.524),(24.19,-.994,-.127,.232,.661,.413),(25.02,-1.063,-.07,.166,.607,.501),
           (26.04,-.858,-.194,.262,.651,.392),(26.68,-.731,-.255,.313,.7,.46),(27.609,-.611,-.259,.228,.594,.599),
           (28.27,-.803,-.244,.239,.65,.50),(29.74,-1.032,-.069,.185,.621,.361),(31.24,-1.116,-.009,.21,.54,.24),
           (32.14,-1.044,-.02,.166,.59,.41),(35.31,-1.17,.024,.142,.66,.41),(36.05,-1.251,.056,.205,.606,.51),
           (37.32,-1.22,.055,.283,.614,.47),(38.18,-1.35,.08,.165,.72,.3),(39.23,-1.50,.12,.167,.71,.31),(44,-1.51,.11,.166,.72,.31)]
    else:
        path=[(0,1.24,-.02,.17,.71,.54),(2.6,1.2,-.012,.183,.704,.462),(3.536,1.102,-.063,.239,.65,.31),
            (4.09,.984,-.097,.306,.73,.35),(4.77,.973,-.065,.26,.611,.34),(5.18,1.04,-.235,.398,.51,.68),
            (5.73,1.166,-.464,.329,.283,.924),(6.079,1.156,-.457,.175,.244,.884),
            (6.4,1.108,-.474,.19,.302,.957),(6.53,1.051,-.447,.24,.329,1.08),
            (6.847,1.084,-.437,.368,.365,.91),(7.22,.966,-.413,.527,.393,.38),
            (7.744,.47,-.452,.572,.657,.362),(8.123,.026,-.472,.505,.845,.37),
            (8.40,-.127,-.466,.454,.909,.42),(8.69,-.137,-.466,.47,.882,.363),
            (8.882,-.043,-.398,.566,.773,.395),(9.051,.406,-.306,.353,.91,.376),(9.323,.816,-.222,.285,.815,.455),
            (9.703,.90,-.141,.271,.685,.358),(10.8,1.025,-.025,.237,.713,.50),
            (11.97,1.133,-.028,.148,.69,.52),(13.09,1.159,-.056,.181,.62,.466),(14.14,1.107,-.043,.133,.744,.426),
            (16.89,1.104,-.029,.138,.745,.468),(18.56,1.246,.037,.198,.70,.42),
            (22.86,1.263,.013,.16,.64,.41),(23.74,1.185,.018,.284,.53,.46),(24.683,1.106,.007,.227,.592,.327),
            (25.6,1.08,-.02,.182,.622,.473),(27.1,1.03,-.10,.138,.637,.419),
            (28.02,1.107,-.256,.446,.274,.41),(28.54,1.163,-.461,.194,.24,.726),
            (29.12,1.114,-.447,.277,.348,.756),(29.789,1.086,-.433,.384,.363,.611),
            (30.472,.966,-.383,.423,.5,.446),(30.83,.909,-.38,.437,.596,.39),
            (31.31,.59,-.36,.504,.741,.447),(31.59,.315,-.362,.452,.79,.362),(31.974,.319,-.352,.316,.684,.371),
            (32.201,.38,-.356,.37,.608,.364),tr(32.483,6,0,.14),tr(32.65,6,0,-.006),
            tr(35.35,9,1,-.004),tr(35.51,9,1,.137),(35.991,.873,-.23,.34,.615,.469),
            (36.56,1.012,-.065,.312,.643,.369),(37.06,1.159,-.116,.265,.613,.322),
            (37.71,1.23,-.073,.220,.69,.581),(38.6,1.29,.036,.163,.69,.48),(44,1.31,.043,.164,.71,.471)]
    x,y,z,u,v=where(path,t)
    return V((x,y,z)),u,v
def animate_hands(r,f,t,torso):
    s=r.sign;g=r.g;sz=1 if g else .925
    pos,lean,turn=brushpose(r,t)
    # Local Z follows the brush from its point; the hand is mirrored along its own X.
    rot=E((0,s*lean,s*turn),'XYZ');size=V((s*sz,sz,sz))
    put(r.brush,'location',f,pos);put(r.brush,'rotation_euler',f,rot);put(r.brush,'scale',f,size)
    end=V((0,0,.406))+E((0,-.594,0)).to_matrix()@V((.293,.091,.024))
    hand=pos+rot.to_matrix()@V((end.x*sz*s,end.y*sz,end.z*sz))
    if g:
        x,y,z,a,b=where([(0,-.294,.296,.051,.12,.01),(2.69,-.266,.271,.052,.155,0),
            (3.681,-.328,.304,.053,.214,.0),(7.53,-.338,.324,.052,.23,0),(8.79,-.344,.306,.052,.191,0),
            (9.10,-.374,.348,.171,.297,.2),(9.64,-.334,.331,.106,.223,.094),
            (10.16,-.29,.307,.138,.301,.14),(11.18,-.315,.334,.053,.203,0),
            (16.844,-.313,.315,.056,.187,.01),(18.763,-.272,.293,.054,.111,0),
            (22.82,-.262,.264,.054,.105,0),(24.29,-.306,.343,.064,.134,.021),
            (26.34,-.326,.298,.059,.241,.01),(27.59,-.182,.267,.135,.407,.167),
            (28.8,-.243,.259,.096,.286,.090),(30.81,-.238,.287,.056,.264,0),
            (34.89,-.23,.296,.052,.27,0),(36.302,-.202,.318,.063,.448,.016),
            (37.572,-.169,.32,.056,.39,.01),(38.5,-.207,.38,.068,.237,0),(44,-.205,.361,.062,.28,.01)],t)
    else:
        x,y,z,a,b=where([(0,.338,.373,.052,.18,0),(3.07,.323,.341,.078,.24,.032),
            (3.926,.34,.253,.082,.143,.063),(4.69,.28,.247,.051,.165,0),
            (6.325,.241,.237,.051,.179,.0),(8.719,.216,.217,.06,.23,.02),
            (9.105,.286,.352,.157,.194,.234),(9.494,.33,.345,.068,.16,.052),
            (10.94,.325,.365,.053,.191,0),(12.27,.316,.396,.067,.232,.027),
            (13.805,.367,.38,.053,.195,.0),(17.9,.326,.326,.053,.198,0),
            (20.236,.234,.27,.051,.121,.0),(22.759,.21,.28,.054,.15,0),
            (23.69,.214,.259,.091,.26,.141),(24.55,.273,.303,.06,.163,.012),
            (28.35,.307,.293,.051,.194,0),(29.873,.272,.305,.071,.231,.017),
            (31.336,.219,.26,.05,.182,.0),(35.286,.195,.252,.052,.137,0),
            (36.7,.194,.285,.075,.319,.097),(37.4,.143,.299,.055,.322,.012),
            (38.44,.278,.364,.064,.311,.01),(44,.267,.356,.065,.238,.01)],t)
    anchor=V((x,y,z-.002));r0=E((.059-b,.021*s,-s*a),'XYZ')
    # For the resting hand, thumb points toward the middle of the picture.
    put(r.anchor,'location',f,anchor);put(r.anchor,'rotation_euler',f,r0);put(r.anchor,'scale',f,(s*sz,sz,sz))
    hand2=anchor+r0.to_matrix()@V((s*.005,.106*sz,.056*sz))
    for i,(arm,wrist) in enumerate(zip(r.arms,(hand,hand2))):
        side=arm.side
        sh=torso@V((side*.404,.01,-.006))
        # Two-link solve with the elbow close to the tabletop.
        line=wrist-sh;d=line.length;u=line.normalized()
        # The back of the table is at y=.455. A resting elbow behind
        # that edge can descend freely. A raised elbow rolls out, keeping
        # both segments at the same length instead of compressing the sleeve.
        guide=V((side*(.932 if not i else .218),.013,-.916))
        v=(guide-guide.dot(u)*u).normalized()
        L=sz*(.775 if g else .736)
        radius=sqrt(max(.0045,L*L-(d*.5)**2))
        mid=sh.lerp(wrist,.5);el=mid+v*radius
        if not i:
            margin=.137-.22*ease(el.y,.49,.845)
            if el.z<margin:
                up=V((0,0,1))-u*u.z
                if up.length>.01:
                    up.normalize()
                    a=min(1.,max(-1.,(margin-mid.z)/(radius*up.z)))
                    cross=up.cross(u).normalized()
                    if cross.dot(v)<0:cross=-cross
                    el=mid+radius*(a*up+sqrt(max(0.,1.-a*a))*cross)
        span=((arm.up,sh,el),(arm.fore,el,wrist))
        for joint,start,end in span:
            tangent=end-start;length=tangent.length
            put(joint,'location',f,start);qput(joint,f,tangent.to_track_quat('Z','Y'))
            put(joint,'scale',f,(sz*1.062,sz*1.062,length))
def drops():
    collection('Wet paint | two impacts')
    blue=mat('Cobalt • liquid','096fba',.129,spec=.52,coat=.68)
    rng=random.Random(10)
    for i,(hit,cx,cy,rx,ry,side) in enumerate(BLOBS):
        end=V(world(cx,cy,.003))
        start=V((-.092,-.467,.46)) if not i else V((.315,-.362,.433))
        radius=.075 if not i else .055
        bead=lathe('Falling blue', [(-.98,.12),(-.94,.4),(-.66,.84),(-.26,1.),(.04,.976),(.35,.79),(.70,.456),(1.26,.173),(1.53,.001)],blue,n=28,subs=1)
        b0=8.107 if not i else 31.46;b1=8.386 if not i else 31.704
        for f in range(round((b0-.2)*24)+1,round((hit+.38)*24)+1):
            t=(f-1)/24
            if t<=b1:
                x,_,_=brushpose(SimpleNamespace(g=False,sign=1),t)
                growth=ease(t,b0,b1)
                sz=radius*growth
                loc=x+V((-.01*growth,0,-1.202*sz))
                sc=(sz*.943,sz*.943,sz*1.21)
            elif t<hit:
                k=(t-b1)/(hit-b1);a=brushpose(SimpleNamespace(g=False,sign=1),b1)[0]+V((-.010,0,-radius*1.202))
                loc=V((lerp(a.x,end.x,k),lerp(a.y,end.y,k),lerp(a.z,end.z+radius*.72,k*k)))
                sc=(radius*(1-.11*k),)*2+(radius*(1+.25*k),)
            else:
                k=ease(t,hit,hit+.145)
                loc=end+V((0,0,(1-k)*radius*.378))
                sc=(radius*(1.+1.72*k),radius*(1+.948*k),radius*.74*(1-k))
                if k>=.998:sc=(.000003,)*3
            put(bead,'location',f,loc);put(bead,'scale',f,tuple(max(.000001,q) for q in sc))
        for j in range(12):
            d=ball('Crown splash',(0,0,0),.005,blue,n=16)
            a=tau*j/12.+rng.uniform(-.069,.069);r0=rng.uniform(.007,.019)*(.8 if i else 1.)
            h=rng.uniform(.034,.133)*(.84 if i else 1);life=rng.uniform(.174,.276)
            for f in range(round((hit-.0833333)*24)+1,round((hit+.4167)*24)+1):
                t=(f-1)/24.;k=clamp((t-hit)/life);b=.15+1.015*k
                p=end+V((cos(a)*rx*b,sin(a)*ry*b,h*4*k*(1-k)))
                rad=max(.00001,r0*sin(pi*k)**.46)
                put(d,'location',f,p);put(d,'scale',f,(rad,rad,rad*(1+sin(pi*k)*.59)))
