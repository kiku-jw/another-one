"""Table, painting kit, deckled paper and the time-dependent watercolour material."""
from atelier import *
from paths import *
from types import SimpleNamespace
def wood_shader():
    m=mat('Golden ash','c69162',.447,spec=.23,coat=.034)
    a=node(m,'ShaderNodeTexCoord',(-1120,410))
    z=node(m,'ShaderNodeVectorMath',(-890,412));z.operation='MULTIPLY';z.inputs[1].default_value=(.68,13,12)
    link(m,a.outputs['Object'],z.inputs[0])
    n=node(m,'ShaderNodeTexNoise',(-690,410));n.inputs['Scale'].default_value=1.62;n.inputs['Detail'].default_value=4.3;n.inputs['Roughness'].default_value=.60;n.inputs['Distortion'].default_value=.52
    link(m,z.outputs[0],n.inputs[0])
    c=node(m,'ShaderNodeValToRGB',(-410,410));c.color_ramp.interpolation='B_SPLINE'
    c.color_ramp.elements[0].position=.21;c.color_ramp.elements[0].color=lin('945334')
    c.color_ramp.elements[1].position=.77;c.color_ramp.elements[1].color=lin('f1bd83')
    e=c.color_ramp.elements.new(.46);e.color=lin('c08352')
    e=c.color_ramp.elements.new(.505);e.color=lin('dfa16e')
    e=c.color_ramp.elements.new(.561);e.color=lin('cd8d5d')
    link(m,n.outputs[0],c.inputs[0]);link(m,c.outputs[0],bs(m).inputs['Base Color'])
    b=node(m,'ShaderNodeBump',(-210,110));b.inputs['Strength'].default_value=.145;b.inputs['Distance'].default_value=.0036
    link(m,n.outputs[0],b.inputs['Height']);link(m,b.outputs[0],bs(m).inputs['Normal'])
    return m
def watercolor():
    m=mat('Ink • stroke clock','fffaf0',.78,spec=.19,noise=(281,.18,.0023))
    def img(stem,i):
        im=bpy.data.images.load(str(ROOT/'work'/'paper'/(stem+'.png')),check_existing=True)
        n=node(m,'ShaderNodeTexImage',(-1550,1160-i*345));n.image=im;n.label=stem
        if stem=='Cue':im.colorspace_settings.name='Non-Color';n.interpolation='Closest'
        im.pack()
        return n.outputs[0]
    base=img('Ivory',0);cue=img('Cue',4)
    rgb=node(m,'ShaderNodeSeparateColor',(-1190,-214));rgb.mode='RGB';link(m,cue,rgb.inputs[0])
    t=node(m,'ShaderNodeValue',(-1170,-415));t.label='Time in seconds / 60'
    # A linear time signal in the editable material.
    for i in range(0,1057,1):
        t.outputs[0].default_value=(i/24+.006)/60;t.outputs[0].keyframe_insert('default_value',frame=1+i)
    for i,s in enumerate(('Sea','Tail','Ink')):
        ink=img(s,i+1)
        gt=node(m,'ShaderNodeMath',(-921,-7-i*168));gt.operation='GREATER_THAN'
        link(m,t.outputs[0],gt.inputs[0]);link(m,rgb.outputs[i],gt.inputs[1])
        z=node(m,'ShaderNodeMixRGB',(-735+240*i,728-185*i));z.blend_type='MIX';z.label=s
        link(m,gt.outputs[0],z.inputs[0]);link(m,base,z.inputs[1]);link(m,ink,z.inputs[2]);base=z.outputs[0]
    link(m,base,bs(m).inputs['Base Color'])
    return m
def paper():
    p=group('For Grandma',pos=PORIGIN,rot=(0,0,ROT))
    paper=mat('Heavy watercolour stock','fff5dc',.82,noise=(178,.14,.0027))
    box('Folded ivory card',(0,0,-.0115),(W,H,.021),paper,p,r=.009)
    box('Lower leaf',(.002,-.003,-.026),(W+.001,H+.001,.012),paper,p,r=.005)
    card=mesh('Two whales | painted strokes',[(-W*.5,-H*.5,0),(W*.5,-H*.5,0),(W*.5,H*.5,0),(-W*.5,H*.5,0)],[(0,1,2,3)],watercolor(),p)
    uvl=card.data.uv_layers.new(name='Flat watercolour')
    for d,xy in zip(uvl.data,[(0,0),(1,0),(1,1),(0,1)]):d.uv=xy
    return p
def pencil(pos,rot,tone,length=1.03,r=.034,par=None):
    p=group('Coloured pencil',par,pos,rot)
    lead=mat('Core '+tone,tone,.56)
    cedar=mat('Sharpened cedar','ffce8d',.57,noise=(33,.13,.0031))
    finish=mat('Lacquer '+tone,tone,.28,coat=.29)
    n=6
    body=lathe('Barrel',[(0,r*.90),(.006,r),(length-.154,r),(length-.149,r*.987)],finish,p,n=n,subs=0)
    for f in body.data.polygons:f.use_smooth=False
    bevel(body,.0018,2)
    lathe('Wood',[(length-.164,r*.88),(length-.147,r*.989),(length-.039,r*.316)],cedar,p,n=18,subs=0)
    lathe('Coloured point',[(length-.041,r*.32),(length-.015,r*.186),(length,.003)],lead,p,n=16,subs=0)
    torus('Gilt line',(0,0,.059),r*.946,.003,mat('Gilt','f2ca7e',.3,metal=.65),p,n=18)
    return p
def pot(x,y,col,sz=1):
    p=group('Gouache',pos=(x,y,0),scale=sz)
    crock=mat('Glazed earthenware','fff2d9',.265,coat=.33)
    paint=mat('Wet '+col,col,.175,coat=.42)
    lathe('Paint well',[(.003,.127),(.007,.159),(.024,.173),(.166,.179),(.195,.171),(.22,.15),(.241,.149),(.247,.159),(.259,.158),(.264,.152),(.264,.13),(.25,.126),(.19,.129),(.174,.124),(.168,.001)],crock,p,n=48,subs=1)
    lathe('Colour',[(.054,.176),(.065,.178),(.161,.180),(.171,.177)],mat('Band '+col,col,.41),p,n=44,subs=0,cap=False)
    lathe('Pool',[(.201,.132),(.224,.131),(.233,.13),(.236,.125),(.232,.119),(.229,.105),(.229,.001)],paint,p,n=44,subs=1)
    torus('Loaded rim',(0,0,.264),.143,.0071,paint,p,n=62)
    for a,h in [(-.33,.082),(-.96,.032),(2.78,.063)]:
        path=[(sin(a)*q,-cos(a)*q,z) for q,z in [(.135,.265),(.151,.263),(.161,.254),(.158,.238),(.158,.217),(.17,.191),(.18,.178),(.181,.165)] if z>.26-h]
        if len(path)<2:continue
        curve('Drip',cat(path,3),.0105,paint,p,lambda t:1.04-.43*sin(t*pi),res=3)
        ball('Bead',path[-1],(.012,.011,.015),paint,p,n=16)
    return p
def tray():
    g=group('Watercolour tin',pos=(-1.635,-1.184,.011),rot=(0,0,.208))
    blue=mat('Blue enamel','1a475e',.287,coat=.24);white=mat('Enamel','eee6d3',.34,coat=.21)
    box('Tin',(0,0,.039),(1.059,.63,.085),blue,g,r=.037)
    box('Insert',(0,0,.081),(1.027,.604,.038),white,g,r=.018)
    for j,col in enumerate(['db5944','ffb334','ffcf64','87ad41','19b7a4','14639b','43306c','d05187']):
        x=-.379+.253*(j%4);y=-.139+.28*(j//4)
        m=mat('Pigment '+col,col,.39,noise=(22,.105,.0023))
        lathe('Paint cake',[(.094,.103),(.105,.106),(.118,.102),(.121,.092),(.109,.056),(.108,.012)],m,g,(x,y,0),n=36,subs=1)
        torus('Porcelain ring',(x,y,.106),.109,.0118,white,g,n=42)
    return g
def desk():
    collection('Studio | honey ash')
    wood=wood_shader();tbl=box('Worktable',(0,-1.124,-.104),(7.92,3.158,.208),wood,r=.063)
    paper()
    pot(1.162,-.454,'086daa',1.045)
    pot(1.654,-.637,'ebb226',.84)
    pot(1.616,-1.053,'cf4038',.76)
    lid=mat('Cap','fef1cd',.46)
    lathe('Paint lid',[(0,.154),(.005,.166),(.052,.168),(.066,.165),(.069,.154),(.065,.142),(.024,.142),(.021,.001)],lid,pos=(1.157,-1.08,.003),n=36,subs=1)
    torus('Ring of blue',(1.157,-1.08,.034),.134,.007,mat('Blue residue','1482aa',.37))
    tray()
    # Sketchbooks, with ivory pages, a slim elastic and individual sewn bindings.
    papercol=mat('Pages','ffefce',.77)
    for idx,(x,y,ang,c) in enumerate([(-2.257,-.103,-.26,'cb563f'),(-2.20,-.12,-.21,'228589')]):
        g=group('Sketchbook',pos=(x,y,.069+.136*idx),rot=(0,0,ang))
        cover=mat('Book cloth '+c,c,.68,noise=(150,.182,.002))
        box('Pages',(0,0,0),(1.002,.712,.095),papercol,g,r=.016)
        for s in [-1,1]:box('Cover',(0,0,s*.057),(1.07,.759,.023),cover,g,r=.011)
        box('Spine',(-.509,0,0),(.087,.751,.135),cover,g,r=.035)
        box('Elastic',(.312,0,0),(.045,.766,.144),mat('Elastic','ebae61',.68),g,r=.011)
    mug=mat('Cup • lagoon','448b8b',.3,coat=.24,noise=(50,.084,.003))
    cup=group('Crayons',pos=(2.14,-.32,.002))
    lathe('Jug',[(0,.212),(.008,.223),(.04,.246),(.15,.237),(.509,.272),(.546,.283),(.565,.274),(.565,.243),(.546,.241),(.497,.244),(.058,.206),(.041,.001)],mug,cup,n=48,subs=1)
    torus('Ivory rim',(0,0,.553),.267,.014,papercol,cup)
    for k in range(13):
        a=k*tau/13
        ball('Dot',(.254*cos(a),.254*sin(a),.35),.024,papercol,cup,n=12)
    for i,c in enumerate(['ce3533','f2a41c','13668b','a4c038','ea622f','308577','ffe7b7','e99546']):
        a=i*tau/8
        pencil((.085*cos(a),.085*sin(a),.081),(-.274*sin(a),.274*cos(a),0),c,.984+.174*sin(3.1*a+.3),.038,cup)
    for x,y,c,az,h in [(-1.84,-.842,'d65738',.31,.77),(-1.95,-.724,'efbd35',.301,.86),(.65,-1.426,'25839e',.193,.857),(.79,-1.523,'e97832',.236,.792),(-.798,-1.39,'e8b02b',-.157,.85)]:
        pencil((x,y,.039),(0,pi*.5,az),c,h,.038)
    # An uneven piece of torn paper under the tray.
    box('Aquamarine scrap',(-1.588,-1.387,.003),(.835,.84,.005),mat('Aqua paper','72c8c7',.8),r=.003,rot=(0,0,-.17))
    for k in range(7):
        a=k*2.39;sz=.009+.006*(1+cos(k*4.3))
        ball('Old paint fleck',(1.186+.26*cos(a),-.524+.322*sin(a),.002),(sz,sz*.77,.0025),mat('Dried teal','137e99',.564),n=14)
