"""Project each forthcoming watercolour mark with the real, animated Blender camera."""
import sys, pathlib, json
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
D=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from paths import GESTURES,at,world
s=bpy.context.scene
out={}
for f in range(446,556):
 s.frame_set(f)
 t=(f-1)/24
 active=[]
 for i in ([2,3] if f<497 else [4,5]):
  a,b,_,label,_=GESTURES[i]
  if t>=b:continue
  pixels=[]
  for q in range(41):
   x,y,p=at(i,a+(b-a)*q/40)
   pos=world_to_camera_view(s,s.camera,Vector(world(x,y,.002)))
   x,y=pos.x*1920,(1.-pos.y)*1080
   assert 0<x<1920 and 0<y<1080,(f,i,x,y)
   pixels.append([round(x,1),round(y,1)])
  active.append(dict(mark=label,coords=pixels,progress=round(max(0.,(t-a)/(b-a)),4)))
 out[f]=active
file=D.parent/'titles'/'strokes.json'
file.write_text(json.dumps(out,separators=(',',':')))
print('PROJECTED',len(out),'frames',file.name,file.stat().st_size)
