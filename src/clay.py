"""Clean model study. The camera, keyframes, deformations, depth of field and lights are
retained. Materials are replaced on the in-memory copy; the source blend is never saved."""
from pathlib import Path
import os, sys, bpy, runpy
scene=bpy.context.scene
def tint(color):
 return (color*.906,color*.96,color,1.)
# Slightly cool, matte study. Preserve the iris projection so the gaze reads clearly.
for m in bpy.data.materials:
 if not m.node_tree:continue
 tree=m.node_tree;name=m.name.lower()
 if '• iris' in name:
  img=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
  sh=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
  mono=tree.nodes.new('ShaderNodeRGBToBW')
  tree.links.new(img.outputs[0],mono.inputs[0])
  for socket in ['Base Color','Emission Color']:tree.links.new(mono.outputs[0],sh.inputs[socket])
  continue
 for n in tree.nodes:
  if n.type=='EMISSION':
   old=n.inputs[0].default_value
   k=.2126*old[0]+.7152*old[1]+.0722*old[2]
   for link in list(n.inputs[0].links):tree.links.remove(link)
   n.inputs[0].default_value=tint(k)
   continue
  if n.type!='BSDF_PRINCIPLED':continue
  k=.438
  if any(i in name for i in ('eyebrow','• velvet','nares')):k=.068
  elif 'inside •' in name:k=.017
  elif 'tongue' in name:k=.123
  elif 'teeth' in name:k=.716
  elif any(i in name for i in ('• wisp','• strands','• roots','• cap')):k=.263
  elif any(i in name for i in ('• hand','• apricot','• ears','• shade')):k=.553
  elif 'ink •' in name:k=.73
  for socket in ['Base Color','Normal','Emission Color','Roughness','Subsurface Weight','Coat Weight','Sheen Weight','Metallic','Transmission Weight']:
   for link in list(n.inputs[socket].links):tree.links.remove(link)
  n.inputs['Base Color'].default_value=tint(k)
  n.inputs['Emission Color'].default_value=tint(k)
  n.inputs['Roughness'].default_value=.68
  for k2 in ['Sheen Weight','Coat Weight','Metallic','Transmission Weight','Subsurface Weight']:n.inputs[k2].default_value=0.
for light in bpy.data.lights:
 light.color=(.97,.99,1.)
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.84,.89,.95,1)
scene.view_settings.exposure=-.19
os.environ.setdefault('OUT','clay')
os.environ.setdefault('W','832')
os.environ.setdefault('SAMPLES','2')
os.environ.setdefault('MINIMUM','2')
os.environ.setdefault('BLUR','0')
os.environ.setdefault('DIFFUSE','1')
runpy.run_path(str(Path(__file__).with_name('rushes.py')),run_name='__main__')
