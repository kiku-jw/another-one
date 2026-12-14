"""Small modelling toolkit for the animated short. Blender units = 20 cm."""
from __future__ import annotations
import bpy, math, mathutils as mu, os, sys, numpy as np, random, functools
from math import pi, tau, sqrt, sin, cos, exp, atan2, acos, radians
from mathutils import Vector as V, Matrix as M, Quaternion as Q, Euler as E
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
S = bpy.context.scene
COLL = None
def collection(name):
    global COLL
    COLL = bpy.data.collections.get(name)
    if not COLL:
        COLL=bpy.data.collections.new(name)
        S.collection.children.link(COLL)
    return COLL

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global S
    S=bpy.context.scene
    S.render.fps=24;S.frame_start=1;S.frame_end=1056
    S.unit_settings.system='METRIC';S.unit_settings.scale_length=.2
    S.render.engine='CYCLES'
    S.render.resolution_x=1920; S.render.resolution_y=1080;S.render.resolution_percentage=100
    S.render.image_settings.file_format='PNG'
    S.render.image_settings.color_mode='RGB'; S.render.image_settings.compression=20
    S.render.use_persistent_data=True; S.render.film_transparent=False
    S.render.fps_base=1.
    S.view_settings.view_transform='AgX'
    S.view_settings.look='AgX - Medium High Contrast'
    S.view_settings.exposure=.22
    S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.055
    S.cycles.samples=24;S.cycles.adaptive_min_samples=5
    S.cycles.max_bounces=5;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2
    S.cycles.transparent_max_bounces=5;S.cycles.transmission_bounces=3;S.cycles.volume_bounces=0
    S.cycles.sample_clamp_indirect=3;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE'
    S.cycles.denoising_use_gpu=True;S.cycles.seed=82;S.cycles.use_animated_seed=False;S.cycles.blur_glossy=1.2
    S.cycles.caustics_reflective=False;S.cycles.caustics_refractive=False
    try:
        p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.refresh_devices()
        for d in p.devices: d.use=d.type=='METAL'
        if any(d.use for d in p.devices): S.cycles.device='GPU'
    except: pass
    collection('Studio')
    world=bpy.data.worlds.new('Sky bounce')
    world.use_nodes=True;w=world.node_tree.nodes.get('Background')
    w.inputs[0].default_value=lin('d7e8ff');w.inputs[1].default_value=.273;S.world=world
    return S

@functools.cache
def lin(h):
    if type(h) is not str:
        return tuple(h[:3])+(1.,)
    h=h.lstrip('#')
    sr=[int(h[i:i+2],16)/255 for i in range(0,6,2)]
    return tuple([x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in sr]+[1.])
def mix(a,b,t):
    if type(a) is str:a=lin(a)
    if type(b) is str:b=lin(b)
    return tuple(x+(y-x)*t for x,y in zip(a,b))
def clamp(t,a=0.,b=1.):return max(a,min(b,t))
def smooth(t):
    t=clamp(t);return t*t*(3-2*t)
def ease(x,a,b):return smooth((x-a)/(b-a))
def sqr(x):return x*x
def ga(x,z,sx,sz):return exp(-sqr(x/sx)-sqr(z/sz))
def lerp(a,b,t):return a+(b-a)*t
def hermite(keys,t):
    if t<=keys[0][0]:return keys[0][1]
    if t>=keys[-1][0]:return keys[-1][1]
    for i in range(len(keys)-1):
        a,b=keys[i],keys[i+1]
        if a[0]<=t<=b[0]:
            x=(t-a[0])/(b[0]-a[0])
            return lerp(a[1],b[1],smooth(x))
def tween(keys,t):
    if t<=keys[0][0]:return keys[0][1:]
    if t>=keys[-1][0]:return keys[-1][1:]
    for a,b in zip(keys,keys[1:]):
        if a[0]<=t<=b[0]:
            x=smooth((t-a[0])/(b[0]-a[0]))
            return tuple(lerp(k,l,x) for k,l in zip(a[1:],b[1:]))
def cubic(path,n=16):
    a,b,c,d=[V(x) for x in path]
    return [a*(1-f)**3+3*b*f*(1-f)**2+3*c*f*f*(1-f)+d*f**3 for f in (i/n for i in range(n+1))]
def cat(path,samples=6):
    p=[V(q) for q in path]; a=[p[0]]+p+[p[-1]];out=[]
    for i in range(1,len(a)-2):
        p0,p1,p2,p3=a[i-1:i+3]
        for j in range(samples):
            u=j/samples
            out.append(.5*(2*p1+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u**2+(-p0+3*p1-3*p2+p3)*u**3))
    return out+[p[-1]]
def node(m,t,xy=(0,0)):
    n=m.node_tree.nodes.new(t);n.location=xy;return n
def link(m,a,b):m.node_tree.links.new(a,b)
def bs(m):return m.node_tree.nodes['Principled BSDF']
def mat(name,c,rough=.5,metal=0,sss=0,spec=.32,coat=0,sheen=0,emit=0,vc=False,noise=None):
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;col=lin(c)
    m.diffuse_color=col;n=bs(m);n.location=(180,200);m.node_tree.nodes['Material Output'].location=(500,200)
    for k,v in {'Base Color':col,'Roughness':rough,'Metallic':metal,'IOR':1.45,'Specular IOR Level':spec,'Subsurface Weight':sss,'Subsurface Scale':.058,'Subsurface Radius':(1.,.46,.26),'Coat Weight':coat,'Coat Roughness':.18,'Sheen Weight':sheen,'Emission Color':col,'Emission Strength':emit}.items():
        n.inputs[k].default_value=v
    if vc:
        a=node(m,'ShaderNodeVertexColor',(-700,360));a.layer_name='Pigment'
        link(m,a.outputs[0],n.inputs['Base Color'])
    if noise:
        fr,intensity,dist=noise
        tex=node(m,'ShaderNodeTexNoise',(-650,-50));tex.inputs['Scale'].default_value=fr;tex.inputs['Detail'].default_value=2.5;tex.inputs['Roughness'].default_value=.66
        b=node(m,'ShaderNodeBump',(-170,-60))
        b.inputs['Strength'].default_value=intensity;b.inputs['Distance'].default_value=dist
        link(m,tex.outputs[0],b.inputs['Height']);link(m,b.outputs[0],n.inputs['Normal'])
    return m
def obj(name,data=None,p=None,pos=(0,0,0),rot=None):
    o=bpy.data.objects.new(name,data)
    (COLL if COLL else bpy.context.scene.collection).objects.link(o)
    if p is not None:o.parent=p
    o.location=pos
    if rot is not None:o.rotation_euler=rot
    if data is None:o.empty_display_type='PLAIN_AXES';o.empty_display_size=.12
    return o
def group(name,p=None,pos=(0,0,0),rot=None,scale=1):
    o=obj(name,None,p,pos,rot); o.scale=(scale,)*3 if type(scale) in [int,float] else scale
    return o
def pigment(o,colors):
    a=o.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
    arr=np.asarray([lin(c) if isinstance(c,str) else c for c in colors],dtype=np.float32).ravel()
    a.data.foreach_set('color',arr)
def mesh(name,verts,faces,m=None,p=None,colors=None,subs=0,smooth=True):
    d=bpy.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update()
    if m:
        for a in (m if type(m) in (tuple,list) else [m]):d.materials.append(a)
    o=obj(name,d,p)
    if smooth:d.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
    if colors is not None:pigment(o,colors)
    if subs:subd(o,subs)
    return o
def subd(o,k=1):
    u=o.modifiers.new('Silhouette','SUBSURF');u.levels=min(k,1);u.render_levels=k;u.use_limit_surface=False;return o
def bevel(o,r,s=3):
    if r>0:
        b=o.modifiers.new('Eased edges','BEVEL');b.width=r;b.segments=s;b.harden_normals=True
        try:o.modifiers.new('Normals','WEIGHTED_NORMAL')
        except:pass
    return o
def grid(nx,ny,wrap=False,flip=False):
    ff=[]
    for j in range(ny-1):
        for i in range(nx if wrap else nx-1):
            a=j*nx+i;b=j*nx+(i+1)%nx
            f=(a,b,b+nx,a+nx);ff.append(f[::-1] if flip else f)
    return ff
def box(name,pos,size,m,p=None,r=.02,rot=(0,0,0)):
    a,b,c=[q*.5 for q in size]
    vs=[(i*a,j*b,k*c) for k in [-1,1] for j in [-1,1] for i in [-1,1]]
    f=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]
    o=mesh(name,vs,f,m,p,smooth=False);o.location=pos;o.rotation_euler=rot
    return bevel(o,r,4)
def lathe(name,profile,m,p=None,pos=(0,0,0),n=48,subs=1,fac=None,cap=True):
    v=[];c=[];h=len(profile)
    for j,row in enumerate(profile):
        z,rx=row[:2];ry=row[2] if len(row)>2 else rx;dy=row[3] if len(row)>3 else 0
        for i in range(n):
            a=tau*i/n;k=(rx*sin(a),-ry*cos(a)+dy,z)
            if fac:
                k,cl=fac(k,a,j);c.append(cl)
            v.append(k)
    f=grid(n,h,True)
    if cap:f.extend([tuple(reversed(range(n))),tuple(range(n*(h-1),n*h))])
    o=mesh(name,v,f,m,p,c if c else None,subs);o.location=pos;return o
def ball(name,pos,rad,m,p=None,rot=None,n=32,h=None,subs=0):
    if isinstance(rad,(int,float)):rad=(rad,)*3
    h=h or max(n//2,8)
    nm=f'ellipsoid {n}x{h} {m.name}'
    d=bpy.data.meshes.get(nm)
    if d:o=obj(name,d,p,pos)
    else:
        pro=[(sin(t),cos(t)) for t in np.linspace(-pi/2+.002,pi/2-.002,h+1)]
        o=lathe(name,pro,m,p,pos,n,0);o.data.name=nm
    o.scale=rad
    if rot is not None:o.rotation_euler=rot
    if subs:subd(o,subs)
    return o
def rod(name,a,b,ra,rb,m,p=None,n=32,bev=.0):
    v=V(b)-V(a);l=v.length
    o=lathe(name,[(0,ra),(l,rb)],m,p,a,n,0)
    o.rotation_mode='QUATERNION';o.rotation_quaternion=v.to_track_quat('Z','Y')
    return bevel(o,bev,3)
def curve(name,pts,r,m,p=None,radii=None,cyclic=False,res=3,kind='POLY'):
    d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.resolution_u=6;d.bevel_depth=r;d.bevel_resolution=res;d.use_fill_caps=True
    sp=d.splines.new(kind);sp.points.add(len(pts)-1);sp.use_cyclic_u=cyclic
    for i,(a,k) in enumerate(zip(sp.points,pts)):
        a.co=(*k,1)
        if radii is not None:a.radius=float(radii(i/(len(pts)-1))) if callable(radii) else float(radii[i])
    if kind=='NURBS':sp.order_u=min(4,len(pts));sp.use_endpoint_u=True
    d.materials.append(m)
    return obj(name,d,p)
def torus(name,pos,R,r,m,p=None,rot=None,n=48,sy=1.):
    o=curve(name,[(R*cos(tau*i/n),R*sy*sin(tau*i/n),0) for i in range(n)],r,m,p,cyclic=True)
    o.location=pos
    if rot is not None:o.rotation_euler=rot
    return o
def profile_path(points,rx,ry=None,hint=(0,-1,0),n=12,twist=0,detail=None):
    pts=list(map(V,points));v=[]; old=None;frames=[]
    for i,pt in enumerate(pts):
        t=i/(len(pts)-1);u=(pts[min(len(pts)-1,i+1)]-pts[max(i-1,0)]).normalized()
        h=V(hint(pt,t) if callable(hint) else hint)
        if old is not None and not callable(hint):h=old
        x=h.cross(u).normalized()
        if x.length<.1:x=(V((0,0,1)) if abs(u.z)<.9 else V((0,1,0))).cross(u).normalized()
        y=u.cross(x).normalized()
        if old is not None and old.dot(y)<0:y.negate();x.negate()
        old=y.copy()
        if twist:
            ang=twist(t) if callable(twist) else t*twist
            x,y=x*cos(ang)+y*sin(ang),y*cos(ang)-x*sin(ang)
        a=rx(t) if callable(rx) else rx
        b=ry(t) if callable(ry) else ry if ry!=None else a
        frames.append((pt,x*a,y*b))
        for j in range(n):
            theta=tau*j/n
            k=detail(theta,t) if detail else 1.
            v.append(tuple(pt+(x*a*cos(theta)+y*b*sin(theta))*k))
    return v,frames
def sweep(name,pts,rx,ry,m,p=None,hint=(0,-1,0),n=12,subs=1,twist=0,detail=None,cap=True):
    v,fr=profile_path(pts,rx,ry,hint,n,twist,detail)
    f=grid(n,len(pts),True)
    if cap:f.extend([tuple(reversed(range(n))),tuple(range(n*(len(pts)-1),n*len(pts)))])
    o=mesh(name,v,f,m,p,subs=subs)
    return o,fr
def aim(o,t):o.rotation_euler=(V(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,target,watts,col,size,typ='AREA'):
    d=bpy.data.lights.new(name,typ);d.color=lin(col)[:3];d.energy=watts
    if typ=='AREA':d.shape='DISK';d.size=size
    if typ=='SUN':d.angle=size
    o=obj(name,d,pos=loc);aim(o,target);return o
def lights():
    collection('Light | Open window')
    area('Main • bounce',(-3.6,-3.8,5.4),(0,.6,1.1),365,'ffe2c5',3.5)
    area('Porcelain • fill',(4.3,-1.6,3.8),(0,.6,1.3),145,'d6e8ff',5.)
    area('Window • edge',(-3.4,4.4,3.9),(0,.5,1.5),1050,'ffdcad',3.)
    area('Honey • sun',(-3.7,5.6,3.9),(0,.7,1.0),2.15,'ffdda5',.14,'SUN')
def camera(name,loc,target,lens=50,focus=None,fstop=3.8):
    d=bpy.data.cameras.new(name);d.clip_start=.015;d.clip_end=200;d.sensor_width=36.;d.lens=lens
    o=obj(name,d,pos=loc);aim(o,target)
    d.dof.use_dof=bool(fstop);d.dof.aperture_fstop=fstop or 4;d.dof.aperture_blades=9
    d.dof.focus_distance=(V(focus if focus else target)-V(loc)).length
    bpy.context.scene.camera=o;return o
def render(path,w=768,s=10,f=1):
    sc=bpy.context.scene;sc.frame_set(f);sc.render.resolution_percentage=100
    sc.render.resolution_x=w;sc.render.resolution_y=int(w*9/16)
    sc.cycles.samples=s;sc.cycles.adaptive_min_samples=min(4,s)
    sc.render.filepath=str(path);bpy.ops.render.render(write_still=True)
def keys(o,name,v):
    if not o.data.shape_keys:o.shape_key_add(name='Basis')
    k=o.shape_key_add(name=name,from_mix=False)
    k.data.foreach_set('co',np.asarray(v,dtype=np.float32).ravel());return k
def key(o,k,x,t):
    setattr(o,k,x);o.keyframe_insert(data_path=k,frame=1+t*24)
