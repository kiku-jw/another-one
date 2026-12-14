"""Build the native, relocatable production scene and optional test frames."""
import os,sys,pathlib,time
D=pathlib.Path(__file__).resolve().parent
sys.path[:0]=[str(D),str(D.parent/'room')]
import atelier as A
S=A.reset()
from atelier import *
from children import portrait
from tailor import outfit
from hands import arms,drops
from table import desk
from acting import performance
from cues import bake,put
from lens import stage,shutter
from set import build_room
print('Creating summer room',flush=True)
build_room();desk();lights()
actors=[]
for g in [True,False]:
    r=portrait(g,True);outfit(r);arms(r)
    print('Staging',r.name,flush=True);performance(r);actors.append(r)
drops();cam=stage();S=bpy.context.scene;S.camera=cam
# The insert camera is between the children. Keep the top and back of their
# heads out of the lens, while retaining their real shadows and reflections.
for r in actors:
    for o in r.head.children_recursive:
        if o.type not in {'MESH','CURVE'}:continue
        for frame,show in [(1,0),(34,0),(35,1),(445,1),(446,0),(555,0),(556,1),(756,1),(757,0),(860,0),(861,1),(926,1),(927,0),(1056,0)]:
            put(o,'visible_camera',frame,show)
print('Baking animation',flush=True)
bake()
S.name='Ещё одну? | Camera master'
S.cycles.samples=24;S.cycles.adaptive_min_samples=6;S.cycles.adaptive_threshold=.055
S.cycles.max_bounces=5;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2
shutter(S)
S.render.filepath='//frames/film_'
S.render.resolution_x=1920;S.render.resolution_y=1080
S.frame_set(98)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active;v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=13
            v.overlay.show_overlays=False;v.clip_end=280;v.clip_start=.01
            v.shading.type='SOLID';v.shading.color_type='MATERIAL';v.shading.light='STUDIO';v.shading.show_cavity=True
S['Description']='Лина, Тим и открытка для бабушки. 44 секунды, 24 кадра/с.'
S['Edit']='17 планов. На шкале времени есть метки. Движения сохранены в виде редактируемых кривых.'
S['Sound']='See the sound strips and the companion MP4 for the final mix.'
bpy.context.preferences.filepaths.save_version=0
print('Saving',len(bpy.data.objects),'objects',len(bpy.data.actions),'actions',flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'work'/'scene.blend'),compress=True)
print('Staging complete',flush=True)
