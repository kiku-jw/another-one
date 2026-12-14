"""Two original characters. Shapes are modelled in neutral head space."""
from atelier import *
from types import SimpleNamespace
def skin(r,x,z):
    # Broad gradients in the surface itself, so that the skin reads as
    # one material even where a lid is moving across the cheek.
    q=abs(x)
    rgb=lin(r.tone)
    if not r.g:rgb=mix(rgb,'efb389',.46*ga(x,z+.14,.97,.92))
    rgb=mix(rgb,r.blush,(.47 if r.g else .33)*ga(q-.53,z+.32,.36,.21)+.21*ga(x,z+.296,.158,.137))
    rgb=mix(rgb,r.orbit,.19*ga(q-.37,z-.13,.28,.172)+.072*ga(q-.37,z+.16,.25,.114))
    rgb=mix(rgb,r.nose,.088*ga(x,z+.35,.18,.059))
    rgb=mix(rgb,r.lip,.087*ga(x,z+.554,.27,.095))
    rgb=mix(rgb,r.lite,.19*ga(x,z-.42,.5,.51)+.126*ga(x,z+.747,.3,.19))
    return rgb
def dome(r):
    return (.076,1.078) if r.g else (.094,1.032)
def widths(r,z):
    # Continuous ovoid: wide temples, rounded jaw, and a chin that sits
    # below the mouth rather than receding into the neck.
    mid,height=dome(r)
    f=max(.00001,1-((z-mid)/height)**2)
    jaw=ease(-z,.06,.86)
    w=(.93 if r.g else .967)*f**(.46-(.042 if r.g else .034)*jaw)
    w*=1+(.017 if r.g else .034)*ga(z+.38,0,.36,1)-(.067 if r.g else .028)*jaw
    depth=.953*f**(.464-.054*jaw)
    return w,depth,.043+.076*z-(.199 if r.g else .212)*ease(-z,.393,1.057)
def detail(r,x,z):
    u=abs(x)
    # A short rounded tip and a continuous bridge. Delicate alar planes
    # let the silhouette of the nose show in a three-quarter view.
    d=(.061 if r.g else .057)*ga(x,z+.142,.142,.265)
    d+=(.126 if r.g else .114)*ga(x,z+.269,.131 if r.g else .139,.127)
    d+=.026*ga(u-.115,z+.309,.068,.066)-.008*ga(u-.069,z+.347,.045,.036)
    d-=.005*ga(x,z+.397,.138,.04)
    d+=.006*ga(u-.041,z+.427,.035,.066)
    # Rounded cheeks and the small roll below the lower lip.
    d+=(.061 if r.g else .079)*ga(u-.477,z+.305,.336,.274)
    d+=.081*ga(x,z+.514,.392,.23)+.041*ga(x,z+.702,.326,.178)
    d-=.008*ga(x,z+.638,.162,.05)
    d+=.033*ga(u-.381,z-.225,.333,.118)-.027*ga(u-.371,z-.041,.29,.214)
    d+=.057*ga(u-.363,z+.081,.252,.233)
    return d
def anterior(r,x,z,w,b,cen,c):
    # Slightly flatter through the eyes, then a rounded transition
    # from the outer eye socket to the temple. Same surface for all patches.
    q=(x/w)**2
    zmask=ga(z+.064,0,.57,1)
    shape=1+(.146 if r.g else .22)*q*zmask
    return cen-b*c*shape-detail(r,x,z)*ease(c,0,.48)
def yf(r,x,z):
    w,b,cen=widths(r,z)
    return anterior(r,x,z,w,b,cen,sqrt(max(.00001,1-(x/w)**2)))
def eye_size(r):
    return (.362,-.049,.213,.159,.128) if r.g else (.352,-.076,.211,.161,.129)
def cornea(r,x,z):
    cx,cz,*_=eye_size(r)
    return yf(r,x,z)-.0039-.048*ga(abs(x)-cx,z-cz,.202,.204)
def complexion(g):
    r=SimpleNamespace(g=g,name='Lina' if g else 'Tim')
    if g:
        r.tone='f4af85';r.blush='f57d67';r.lite='ffd0ae';r.orbit='c36e58';r.nose='ba5544';r.lip='bd5043'
        r.hair1='6a2818';r.hair2='973f20';r.hair3='be5e30';r.brow='66241a';r.lash='451722'
    else:
        r.tone='df996e';r.blush='ef836c';r.lite='ffd6a5';r.orbit='ba7060';r.nose='c36b55';r.lip='b9594c'
        r.hair1='301e23';r.hair2='4b2d2a';r.hair3='764329';r.brow='462526';r.lash='4d2826'
    r.m=mat(r.name+' • apricot',r.tone,.55,sss=.158,spec=.215,vc=True)
    r.plain=mat(r.name+' • hand',r.tone,.48,sss=.125,spec=.26)
    r.ear=mat(r.name+' • ears',mix(r.tone,r.blush,.34),.5,sss=.2,spec=.23)
    r.crease=mat(r.name+' • shade',mix(r.tone,r.nose,.6),.56,sss=.12,spec=.22)
    r.browmat=mat(r.name+' • eyebrow',r.brow,.53,spec=.17)
    r.lashmat=mat(r.name+' • velvet',r.lash,.56,spec=.19)
    r.brows=[];r.eyes=[];r.eye_shapes=[];r.mouth=[];r.fringe=[]
    return r
def freckles(r,spots):
    # The pigment belongs to the skin. Paint the spots in head space, with soft, uneven edges.
    nx,ny=1536,432;h=np.zeros((ny,nx),np.float32)
    for i,(x,z,sz) in enumerate(spots):
        u=(.5+x/1.6)*nx;v=((z+.516)/.45)*ny
        y,x=np.mgrid[-22:23,-22:23]
        X=((int(u)+x)-u+.5)/(sz*nx/1.6);Y=((int(v)+y)-v+.5)/(sz*.84*ny/.45)
        a=np.arctan2(Y,X)
        t=np.clip((1.+.081*np.cos(3*a+i)+.05*np.sin(5*a+2*i)-np.hypot(X,Y))/.34,0,1)
        q=.48+.068*sin(1.71*i)
        h[int(v)+y,int(u)+x]=np.maximum(h[int(v)+y,int(u)+x],q*t*t*(3-2*t))
    im=bpy.data.images.new('Sun specks | '+r.name,width=nx,height=ny,alpha=True,float_buffer=False)
    im.colorspace_settings.name='Non-Color'
    pix=np.ones((ny,nx,4),np.float32);pix[:,:,:3]=h[...,None]
    im.pixels.foreach_set(pix.ravel());im.update();im.pack()
    m=r.m;input=bs(m).inputs['Base Color'];base=input.links[0].from_socket
    uv=node(m,'ShaderNodeTexCoord',(-1440,730));uv.object=r.head
    xyz=node(m,'ShaderNodeSeparateXYZ',(-1230,730));link(m,uv.outputs['Object'],xyz.inputs[0])
    xz=node(m,'ShaderNodeCombineXYZ',(-1030,730));link(m,xyz.outputs[0],xz.inputs[0]);link(m,xyz.outputs[2],xz.inputs[1])
    op=node(m,'ShaderNodeVectorMath',(-840,730));op.operation='MULTIPLY_ADD';link(m,xz.outputs[0],op.inputs[0])
    op.inputs[1].default_value=(1./1.6,1./.45,0);op.inputs[2].default_value=(.5,.516/.45,0)
    tex=node(m,'ShaderNodeTexImage',(-616,730));tex.image=im;tex.extension='CLIP';link(m,op.outputs[0],tex.inputs[0])
    col=node(m,'ShaderNodeMixRGB',(-158,534));col.blend_type='MULTIPLY'
    link(m,tex.outputs[0],col.inputs[0]);link(m,base,col.inputs[1]);col.inputs[2].default_value=(.36,.166,.126,1)
    link(m,col.outputs[0],input)

def skin_normals(r,obj,n,rows):
    # Smooth the boundary of expression patches into the analytic head surface.
    w=obj.vertex_groups.new(name='Cheek falloff')
    for row,weight in enumerate(rows):
        if weight is None:continue
        for i in range(n):
            edge=ease(abs(cos(i*pi/(n-1))),.865,.991)
            w.add([row*n+i],lerp(weight,1.,edge),'REPLACE')
    blend=obj.modifiers.new('Blend into the cheeks','DATA_TRANSFER')
    blend.object=r.face;blend.use_loop_data=True;blend.data_types_loops={'CUSTOM_NORMAL'}
    blend.loop_mapping='POLYINTERP_NEAREST';blend.vertex_group=w.name
    blend.mix_mode='REPLACE';blend.mix_factor=1.0
    return obj

def headform(r):
    n=204;h=155;v=[];cols=[];mid,height=dome(r)
    for j in range(h+1):
        t=pi*(j/h-.5)*.9999;z=mid+height*sin(t);w,b,cen=widths(r,z)
        for i in range(n):
            u=i/n*2-1;a=pi*(.47*u+.53*u**3);x=w*sin(a)
            y=cen-b*cos(a)
            if cos(a)>0:y=anterior(r,x,z,w,b,cen,cos(a))
            v.append((x,y,z));col=mix(r.tone,skin(r,x,z),smooth((cos(a)+.1)*2))
            cols.append(col)
    f=grid(n,h+1,True);f.extend([tuple(reversed(range(n))),tuple(range(n*h,n*(h+1)))])
    r.face=mesh('Portrait | '+r.name,v,f,r.m,r.head,cols,0)
    marks=[]
    for s in (-1,1):
        ear=group('Ear',r.head,(s*(.903 if r.g else .925),.007,-.183),(0,s*-.19,s*.55))
        ball('Lobe',(0,0,0),(.156,.098,.219),r.ear,ear,n=32)
        ball('Ear • inset',(s*.027,-.079,.018),(.088,.020,.138),r.crease,ear,n=28)
        pts=[(s*(.004+.102*cos(a)),-.089,.016+.157*sin(a)) for a in np.linspace(-.29*pi,.97*pi,28)]
        curve('Ear • helix',pts,.025,r.ear,ear,lambda t:.28+.74*sin(pi*t)**.57)
        pts=[(s*(.015+.037*cos(a)),-.101,.008+.075*sin(a)) for a in np.linspace(-.52*pi,.55*pi,17)]
        curve('Ear • fold',pts,.018,r.ear,ear,lambda t:.23+.77*sin(pi*t)**.6)
        ball('Ear • tragus',(-s*.034,-.093,-.04),(.039,.023,.061),r.ear,ear,n=20)
        if r.g:
            ball('Amber post',(s*.025,-.096,-.125),.036,mat('Sunstone','ffb72f',.28,metal=.16,coat=.3),ear,n=22)
        nos=mat(r.name+' • nares',mix(r.nose,r.brow,.46),.62,sss=.07,spec=.14)
        u=np.linspace(-1,1,16)
        pts=[(s*(.071+.022*t),-.0015+yf(r,.071+.022*t,-.344-.005*t*t+.004*t),-.344-.005*t*t+.004*t) for t in u]
        curve('Nostril',pts,.0082,nos,r.head,lambda t:.08+.92*sin(pi*t)**.7)
        spots=[(.295,-.29,.012),(.36,-.323,.014),(.448,-.282,.010),(.507,-.345,.016),(.58,-.306,.011),(.415,-.372,.008),(.54,-.264,.008),(.195,-.287,.007)] if r.g else []
        for i,(x,z,sz) in enumerate(spots):
            x=x*s+.009*sin(i+s);z+=.018*sin(4*i+s);y=yf(r,x,z)
            marks.append((x,z,sz))
    if r.g:freckles(r,marks)
def paint_iris(r):
    """Original iris, radial striation, sclera and painted catchlights in object space."""
    name='Sea glass' if r.g else 'Chestnut'
    if name in bpy.data.images:return bpy.data.images[name]
    n=640
    v,u=np.mgrid[0:n,0:n];x=(u/(n-1)-.5)*.98;z=(v/(n-1)-.5)*.98
    rad=.140 if r.g else .141
    y=np.hypot(x,z)/rad;theta=np.arctan2(z,x)
    rng=np.random.default_rng(84)
    def sm(a):
        a=np.clip(a,0,1);return a*a*(3-2*a)
    def blend(a,b,t):
        t=np.clip(t,0,1)[...,None];return (1-t)*a+t*b
    def co(c):return np.array(lin(c)[:3])
    sc=blend(co('fff9ec'),co('e5c4b5'),sm((np.hypot(x,z)-.16)/.23)*.75)
    iris=blend(co('092934' if r.g else '381927'),co('3f9e99' if r.g else 'ac6532'),sm(.36-z/rad*.68))
    phase=np.sin(theta*19+y*2)+np.sin(theta*36-y*3)
    striae=(np.sin(theta*91+phase*2+y*7)+np.sin(theta*127+phase*2.5-y*3)+np.sin(theta*172+y*5)+.7*np.cos(theta*281+y*7.5))*.036
    iris*=1+(striae+.037*rng.standard_normal(y.shape))[...,None]
    iris=blend(iris,co('8da66a' if r.g else 'b67541'),sm((.81-y+.026*phase)*6)*.71)
    iris=blend(iris,co('09202b' if r.g else '3c2122'),sm((y-.8)*6.4)*.96)
    iris=blend(iris,co('110f20' if r.g else '180e1b'),sm((.674-y)*21))
    c=blend(sc,iris,sm((1-y)*37))
    for x0,z0,sx,sy,col,w in [(-.047,.051,.027,.03,(1.85,1.83,1.79),1),(-.009,.073,.007,.007,(1,1,1),.94),(.056,-.052,.009,.008,(.99,.89,.79),.78)]:
        mask=np.hypot((x-x0)/sx,(z-z0)/sy)
        c=blend(c,np.array(col),sm((1-mask)*7.5)*w)
    c=blend(c,co('9cb9d1'),.103*np.exp(-((x+.003)/.103)**2-((z-.057)/.036)**2))
    pix=np.ones((n,n,4),np.float32);pix[:,:,:3]=c
    im=bpy.data.images.new(name,width=n,height=n,alpha=True,float_buffer=True);im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(pix.ravel());im.update();im.pack()
    return im
def eye_mat(r,s,ctrl):
    m=mat(r.name+' • iris '+str(s),'fffafa',.265,spec=.18,coat=.08)
    n=bs(m);a=node(m,'ShaderNodeTexCoord',(-1020,260));a.object=ctrl
    sep=node(m,'ShaderNodeSeparateXYZ',(-840,260));link(m,a.outputs['Object'],sep.inputs[0])
    c=node(m,'ShaderNodeCombineXYZ',(-670,260));link(m,sep.outputs['X'],c.inputs[0]);link(m,sep.outputs['Z'],c.inputs[1])
    mul=node(m,'ShaderNodeVectorMath',(-500,260));mul.operation='MULTIPLY_ADD'
    mul.inputs[1].default_value=(1/.98,1/.98,0);mul.inputs[2].default_value=(.5,.5,0)
    link(m,c.outputs[0],mul.inputs[0])
    im=node(m,'ShaderNodeTexImage',(-295,300));im.image=paint_iris(r);im.extension='EXTEND'
    link(m,mul.outputs[0],im.inputs[0])
    vc=node(m,'ShaderNodeVertexColor',(-352,10));vc.layer_name='Pigment'
    shadow=node(m,'ShaderNodeMixRGB',(-47,178));shadow.blend_type='MULTIPLY';shadow.inputs[0].default_value=1.
    link(m,im.outputs[0],shadow.inputs[1]);link(m,vc.outputs[0],shadow.inputs[2])
    link(m,shadow.outputs[0],n.inputs['Base Color'])
    link(m,shadow.outputs[0],n.inputs['Emission Color']);n.inputs['Emission Strength'].default_value=.125
    return m
def pose_part(name,table,faces,m,p,colors=None,subs=1,indices=None):
    base=next(iter(table));o=mesh(name,table[base],faces,m,p,colors,subs)
    if indices is not None:o.data.polygons.foreach_set('material_index',np.asarray(indices,dtype=np.int32))
    for s,verts in table.items():
        if s!=base:keys(o,s,verts)
    return o
def eyes(r,s):
    cx,cz,rx,upper,lower=eye_size(r)
    ctrl=group('Eye aim '+str(s),r.head,(s*(cx-.012),-.85,cz+.004));r.eyes.append(ctrl)
    wm=eye_mat(r,s,ctrl)
    styles={'Rest':(1,.0,.0),'Big':(1.16,.0,0),'Smile':(.76,.034,0),'Droop':(.73,-.009,-.059),'Frown':(.81,.0,.064),'Shut':(.001,-.031,0),'Laugh':(.003,.022,.0)}
    n=49;vsteps=11;pad=7
    # Eight nested rows blend the lid into the cheeks. Iris projection stays put when blinking.
    ev={};lv={};uv={};lb={};ub={};lashes=[{}, {}, {}];clu=[];cll=[]
    for st,(op,shift,slant) in styles.items():
        eye=[];low=[];up=[];el=[];eu=[]
        def section(t):
            cap=(max(0,1-t*t))**.52; x=s*(cx+t*rx)
            mid=cz+(.012 if r.g else .004)*t+shift*cap+.81*slant*t*cap
            ht=upper*(1-.035*t)*cap
            bt=lower*(1-.017*t)*cap
            low=mid-bt*op; top=mid+ht*op
            if st=='Shut':top-=.017*cap;low-=.017*cap
            if st=='Laugh':top+=.045*cap;low+=.045*cap
            return x,low,top,cap
        def depth(x,z):
            return cornea(r,x,z)
        for j in range(vsteps):
            u=j/(vsteps-1)
            for i in range(n):
                t=-cos(pi*i/(n-1));x,l,h,cap=section(t);z=lerp(l,h,u)
                eye.append((x,depth(x,z),z))
        for j in range(pad):
            f=[0,.055,.16,.31,.53,.81,1][j];de=[.001,.006,.013,.012,.004,-.003,-.007][j]
            for i in range(n):
                t=-cos(pi*i/(n-1));x,l,h,cap=section(t)
                xx=x+s*t*f*.039
                for att,border,dest,shade in [(1,h,up,clu),(-1,l,low,cll)]:
                    zz=lerp(border,cz+.02*t+att*(.292*cap+.041),f)
                    d=lerp(depth(xx,zz),yf(r,xx,zz),f**.76)+.001-de*cap*(.75 if att>0 else .30)
                    if j==0:d=depth(xx,border)-.001
                    dest.append((xx,d,zz))
                    if st=='Rest':shade.append(mix(skin(r,xx,zz),r.orbit,(.23 if att>0 else .062)*cap*(1-f)**1.35))
        for loc,dest in [(0,el),(1,eu)]:
            for i in range(n):
                t=-cos(pi*i/(n-1));x,l,h,cap=section(t);z=h if loc else l
                dest.append((x,depth(x,z)-.004,z))
        ev[st]=eye;lv[st]=low;uv[st]=up
        def outline(pts,is_top):
            return profile_path(pts,lambda t:(.0138 if is_top and r.g else .010 if is_top else .0031)*(.04+sin(pi*t)**.63)*(.8+.55*t),
                                lambda t:(.009 if is_top else .003)*(.1+sin(pi*t)**.6),(0,-1,0),8)[0]
        lb[st]=outline(el,False);ub[st]=outline(eu,True)
        if r.g:
            for j,t in enumerate([.71,.84,.924]):
                x,l,h,cap=section(t);pt=V((x,depth(x,h)-.01,h))
                path=cubic([pt,pt+V((s*.036,-.021,.014)),pt+V((s*.062,-.04,.032)),pt+V((s*(.065+.009*j),-.047,.074-.014*j))],8)
                lashes[j][st]=profile_path(path,lambda t:.011*(1.01-t)**.77,None,(0,-1,0),7)[0]
    def attach(*args,**kw):
        o=pose_part(*args,**kw);r.eye_shapes.append(o);return o
    # Restrained shade under the top lid, independent of iris position.
    shades=[]
    for row in range(vsteps):
        for col in range(n):
            v=row/(vsteps-1);edge=cos(pi*col/(n-1))**4
            k=1.-.285*v**4-.14*edge-.072*(1-v)**4
            shades.append((k,k,k+.023*(1-k),1.))
    attach('Eye • porcelain',ev,grid(n,vsteps,flip=s<0),wm,r.head,colors=shades,subs=1)
    fade=[.0,.025,.045,.18,.61,1.,1.]
    skin_normals(r,attach('Upper lid',uv,grid(n,pad,flip=s<0),r.m,r.head,clu),n,fade)
    skin_normals(r,attach('Lower lid',lv,grid(n,pad,flip=s>0),r.m,r.head,cll),n,fade)
    attach('Lashes',ub,grid(8,n,True),r.lashmat,r.head)
    attach('Waterline',lb,grid(8,n,True),r.crease,r.head)
    if r.g:
        for lash in lashes:attach('Eyelash',lash,grid(7,9,True),r.lashmat,r.head)
    brow={}
    for name,(inner,mid,out,arch) in {'Rest':(0,0,0,0),'Lift':(.116,.11,.049,.012),'Concern':(.128,.019,-.087,-.025),'Knit':(-.119,-.037,.028,-.016),'Ease':(-.031,-.046,-.048,-.013)}.items():
        pts=[]
        for i in range(29):
            t=i/28;x=s*(.159+.433*t);z=cz+(.315 if r.g else .306)-.022*t+(.061 if r.g else .053)*sin(pi*t*.96)
            z+=inner*(1-t)**2+2*mid*(1-t)*t+out*t*t+arch*sin(pi*t);y=yf(r,x,z)-.018
            pts.append((x,y,z))
        brow[name]=profile_path(pts,lambda t:(.029 if r.g else .034)*(.02+min(1,sin(pi*t)**.44*1.54))*(1.09-.61*t),lambda t:.014*(.05+sin(pi*t)**.5),(0,-1,0),10)[0]
    r.brows.append(pose_part('Eyebrow '+str(s),brow,grid(10,29,True),r.browmat,r.head))

def mouth(r):
    # Aperture, lift at the corners, centre line, visibility of the front teeth and tongue.
    shapes={'Rest':(.19,.009,.013,-.545,.0,.0,0),
        'Soft':(.223,.014,.059,-.541,.0,.0,0),
        'Smile':(.251,.018,.077,-.529,.0,.0,.009),
        'Grin':(.277,.134,.091,-.529,.34,.26,.005),
        'Oops':(.117,.149,.004,-.545,.02,.06,0),
        'Hurt':(.168,.015,-.052,-.537,0,0,.008),
        'Tremble':(.157,.047,-.046,-.535,.17,.11,.012),
        'Firm':(.202,.018,-.01,-.537,0,0,-.022),
        'Ah':(.211,.174,.03,-.554,.245,.256,0),
        'Eh':(.233,.101,.045,-.54,.37,.23,0),
        'Ee':(.224,.062,.052,-.537,.59,.10,0),
        'Oh':(.124,.158,.014,-.554,.09,.13,0),
        'Oo':(.088,.079,.005,-.538,.0,.0,0),
        'Mm':(.167,.005,.019,-.554,0.,0.,0),
        'Fv':(.17,.036,.008,-.537,.84,0.,0),
        'Ch':(.16,.077,.015,-.547,.51,.15,0),
        'El':(.199,.13,.029,-.55,.23,.54,0),
        'TenseMm':(.165,.006,-.038,-.54,0,0,.003),
        'TenseFv':(.167,.04,-.033,-.538,.72,0,-.004),
        'TenseAh':(.19,.136,-.031,-.54,.30,.18,-.009),
        'TenseEe':(.179,.067,-.030,-.541,.53,.06,-.012),
        'TenseEl':(.163,.089,-.032,-.541,.21,.39,.004),
        'TenseEh':(.19,.102,-.021,-.543,.37,.105,-.014),
        'TenseCh':(.136,.066,-.029,-.535,.46,.09,-.004),
        'TenseOh':(.117,.127,-.019,-.549,.09,.12,.003)}
    materials=[r.m,mat('Inside • velvet','4a1523',.61,spec=.09),
                mat('Tongue','df645e',.45,sss=.09,spec=.21),
                mat('Teeth • milk','f8e8d9',.41,sss=.06,spec=.19)]
    n=43;v={};colors=[];indices=[]
    for name,(w,h,bend,z0,tooth,tong,skew) in shapes.items():
        if not r.g:
            w*=1.045
            z0+=.016
            if bend<0:bend*=.85
        # In a small aperture the lips cover most of the incisors.
        if name.startswith('Tense'):tooth*=.32
        elif name not in ('Grin','Fv'):tooth*=.62
        ring=[]
        for j in range(22):
            for i in range(n):
                t=-cos(pi*i/(n-1));x=t*w;u=abs(t)
                a=max(.0005,1-t*t);cap=a**(.56 if name in ['Oh','Oo','Oops'] else .77)
                z=z0+bend*t*t+skew*t
                lo=z-h*.63*cap;hi=z+h*.37*cap
                # All boundary vertices follow one continuous surface, including the lip corners.
                if j<6 or j>=16:
                    top=j>=16;p=j-16 if top else 5-j
                    sign=1 if top else -1
                    k=[0,.116,.268,.48,.79,1][p]
                    x+=t*k*.044
                    z=(hi if top else lo)+sign*(.04+.053*cap)*k
                    z+=(.004*(1-exp(-(t/.161)**2))*cap*sin(pi*k) if top else 0)
                    prof=[.010,.017,.017,.011,.0014,-.003][p]
                    if top:prof-=.004*sin(k*pi)
                    if name in ['Oo','Oh','Oops']:prof+=.017*(1-k)**2*cap
                    y=yf(r,x,z)-prof*(.16+.84*cap)-.004*(1-k)
                    if p==5:y=yf(r,x,z)+.0036
                    if name=='Rest':
                        co=skin(r,x,z)
                        col=mix(co,r.lip,([.91,.72,.51,.23,.036,0] if top else [.86,.63,.43,.21,.039,0])[p]*(.35+.65*cap))
                        if not top:col=mix(col,r.lite,.155*cap*exp(-((k-.24)/.105)**2))
                        colors.append(col)
                else:
                    tc=tooth*ease(a,.13,.45);tg=tong*ease(a,.27,.95)
                    f=[0,tg*.56,tg,lerp(tg,1-tc,.08),lerp(tg,1-tc,.41),lerp(tg,1-tc,.72),1-tc,1-tc*.86,1-tc*.35,1][j-6]
                    z=lerp(lo,hi,f)
                    y=yf(r,x,z)-.006-(.017*cap if name in ['Oo','Oh','Oops'] else 0)-.005*cap
                    if j in [6,15]:y=yf(r,x,z)-.010*(.16+.84*cap)-.004-(.017*cap if name in ['Oo','Oh','Oops'] else 0)
                    if name=='Rest':colors.append(lin(r.lip))
                ring.append((x,y,z))
        v[name]=ring
    for j in range(21):
        mi=2 if j in (6,7) else 1 if 8<=j<=11 else 3 if 12<=j<=14 else 0
        indices.extend([mi]*(n-1))
    lips=pose_part('Lips | vowels',v,grid(n,22),materials,r.head,colors,subs=1,indices=indices)
    fade=[.015,.075,.206,.664,1.,1.]
    r.mouth=[skin_normals(r,lips,n,fade[::-1]+[None]*10+fade)]
def value(objects,weights):
    for o in objects:
        if o.data.shape_keys:
            for k in list(o.data.shape_keys.key_blocks)[1:]:
                k.value=weights.get(k.name,0)
def expression(r,eye='Rest',brow='Rest',lip='Soft',gaze=(0,0)):
    value(r.eye_shapes,{eye:1});value(r.brows,{brow:1});value(r.mouth,{lip:1})
    for i,t in zip((-1,1),r.eyes):
        t.location.x=i*(eye_size(r)[0]-.011)+gaze[0];t.location.z=eye_size(r)[1]+gaze[1]
def testcap(r):
    m=mat(r.name+' • cap',r.hair1,.48)
    ball('Head cap',(0,.20,.516),(1.014,1,.781),m,r.head,n=58)
def portrait(g,full=False):
    r=complexion(g)
    collection(r.name+' | acting')
    r.root=group(r.name);r.head=group('Head • tilt',r.root,(0,0,1.90 if g else 1.57),scale=.668 if g else .65)
    headform(r)
    for s in [-1,1]:eyes(r,s)
    mouth(r)
    if full:
        from coiffure import hair
        hair(r)
    else:testcap(r)
    r.root.location=(-.84 if g else .84,.69,0)
    return r
