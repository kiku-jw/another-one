"""Bake sculpted performance to normal, editable action channels. No drivers on load."""
from atelier import *
from bpy_extras.anim_utils import action_ensure_channelbag_for_slot
from collections import defaultdict
data=defaultdict(lambda:defaultdict(list))
def put(o,prop,frame,v):
    if isinstance(v,(int,float,np.floating,bool)):v=(v,)
    data[o][prop].append((frame,)+tuple(v))
def qput(o,frame,q):
    if o.rotation_mode!='QUATERNION':o.rotation_mode='QUATERNION'
    k=data[o]['rotation_quaternion']
    if k and sum(a*b for a,b in zip(k[-1][1:],q))<0:q=-q
    put(o,'rotation_quaternion',frame,q)
def bake():
    for ob,tracks in data.items():
        ad=ob.animation_data_create();act=bpy.data.actions.new('Take | '+ob.name)
        slot=act.slots.new(ob.id_type,ob.name);ad.action=act;ad.action_slot=slot
        bag=action_ensure_channelbag_for_slot(act,slot)
        for prop,track in tracks.items():
            ar=np.array(track,dtype=np.float32)
            for i in range(1,ar.shape[1]):
                x,y=ar[:,0],ar[:,i]
                keep=np.ones(len(x),bool)
                if len(x)>2:
                    keep[1:-1]=(np.abs(np.diff(y,2))>1e-7)|(np.abs(np.diff(x,2))>1e-5)
                    keep[1:-1]|=(y[1:-1]!=y[2:]) & (y[1:-1]!=y[:-2])
                if len(x)>1 and np.max(y)-np.min(y)<1e-8:keep[1:]=False
                co=np.column_stack([x[keep],y[keep]]).ravel()
                k=bag.fcurves.new(prop,index=i-1,group_name='Action').keyframe_points
                k.add(len(co)//2);k.foreach_set('co',co)
                k.foreach_set('interpolation',np.ones(len(co)//2,dtype=np.int32))
    data.clear()
def where(path,t):
    """Position spline with no stop on a passing key. Units are seconds."""
    if t<=path[0][0]:return tuple(path[0][1:])
    if t>=path[-1][0]:return tuple(path[-1][1:])
    for i in range(len(path)-1):
        a=path[i];b=path[i+1]
        if a[0]<=t<=b[0]:
            p=path[max(0,i-1)];q=path[min(len(path)-1,i+2)];d=b[0]-a[0];s=(t-a[0])/d
            def slope(u,v,w):
                if v[0]==u[0] or w[0]==v[0]:return 0
                m0=(v[j]-u[j])/(v[0]-u[0]);m1=(w[j]-v[j])/(w[0]-v[0])
                if m0*m1<=0:return 0
                return (2*m0*m1)/(m0+m1)
            out=[]
            for j in range(1,len(a)):
                out.append(a[j]+(b[j]-a[j])*smooth(s)+s*(1-s)*d*((1-s)*slope(p,a,b)-s*slope(a,b,q)))
            return tuple(out)
def blendshape(seq,t):
    if t<=seq[0][0]:return {seq[0][1]:seq[0][2] if len(seq[0])>2 else 1.}
    if t>=seq[-1][0]:return {seq[-1][1]:seq[-1][2] if len(seq[-1])>2 else 1.}
    for a,b in zip(seq,seq[1:]):
        if a[0]<=t<=b[0]:
            f=ease(t,a[0],b[0]);out={}
            for k,w in [(a,1-f),(b,f)]:out[k[1]]=out.get(k[1],0)+(k[2] if len(k)>2 else 1)*w
            return out
def weights(obs,f,blend):
    for o in obs:
        keys=o.data.shape_keys
        for k in list(keys.key_blocks)[1:]:
            put(keys,'key_blocks["'+k.name+'"].value',f,float(blend.get(k.name,0)))
