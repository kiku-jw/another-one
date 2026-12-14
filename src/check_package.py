"""Check packed media and the saved animation after reopening with factory preferences."""
import bpy,os,pathlib,sys
p=pathlib.Path(__file__).resolve().parents[1];s=bpy.context.scene
assert s.frame_start==1 and s.frame_end==1056 and s.render.fps==24 and s.render.resolution_x==1920
assert len(s.timeline_markers)==17 and s.camera is not None
im=[a for a in bpy.data.images if a.packed_file]
print('Still images',[(a.name,a.size[0],a.packed_file.size) for a in im])
expected={'Chestnut','Sea glass','Sun specks | Lina','Cue.png','Ink.png','Ivory.png','Sea.png','Tail.png'}
assert expected.issubset({a.name for a in im}) and all(a.size[0]>0 for a in im)
snds=list(bpy.data.sounds);assert len(snds)==5 and all(a.packed_file is not None for a in snds)
strips=list(s.sequence_editor.strips)
assert all(a.frame_start==1 and a.frame_final_duration>=1056 and a.mute==(a.channel!=1) for a in strips)
import hashlib
for track in snds:
 real=(p/'audio'/'master'/track.name).read_bytes()
 assert hashlib.sha256(real).digest()==hashlib.sha256(track.packed_file.data).digest()
 assert track.filepath.startswith('//')
assert all(i.filepath.startswith('//') for i in im)
print('Packed audio matches 5 sources')
print('Sound assets',[(s.name,s.packed_file.size,s.filepath) for s in snds])
print('Native timeline',len(bpy.data.objects),len(bpy.data.actions),len(s.timeline_markers),len(s.sequence_editor.strips))
for f in [1,34,35,36,96,129,130,218,219,260,445,446,927,983,1056]:
 s.frame_set(f)
 print(f,round(s.camera.data.lens,3),round(s.render.motion_blur_shutter,3))
 assert abs(s.camera.data.lens)>20
 if f in [1,34,35,129,130,218,445,446,927,1056]:assert s.render.motion_blur_shutter<.001
if os.getenv('AUDIO_CHECK','1')=='1':
 # Only the sequence strips emit sound. Exclude geometry in this throwaway session
 # so that the sound bake does not have to tessellate the cast 1,056 times.
 assert not any(o.type=='SPEAKER' for o in s.objects)
 for child in bpy.context.view_layer.layer_collection.children:child.exclude=True
 bpy.context.view_layer.update()
 print('AUDIO',bpy.ops.sound.mixdown(filepath=str(p/'work/packed-playback.wav'),container='WAV',codec='PCM',format='S24',channels='STEREO'))
print('PASS package')
