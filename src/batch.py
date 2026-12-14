import os,sys,bpy,pathlib,time
p=pathlib.Path(__file__).resolve().parents[1]
s=bpy.context.scene;pr=bpy.context.preferences.addons['cycles'].preferences
pr.compute_device_type='METAL';pr.refresh_devices()
for d in pr.devices:d.use=d.type=='METAL'
s.cycles.device='GPU';s.render.use_persistent_data=True
s.render.resolution_percentage=100
s.cycles.denoising_use_gpu=os.getenv('GPU_DENOISE','1')=='1'
s.cycles.use_auto_tile=True;s.cycles.tile_size=int(os.getenv('TILE','2048'))
print('MEMORY',s.cycles.denoising_use_gpu,s.cycles.tile_size,flush=True)
w=int(os.getenv('W','416'));k=int(os.getenv('SAMPLES','2'));s.render.resolution_x=w;s.render.resolution_y=round(w*9/16)
s.cycles.samples=k;s.cycles.adaptive_min_samples=min(k,int(os.getenv('MINIMUM','4')))
s.cycles.diffuse_bounces=int(os.getenv('DIFFUSE','1'));s.cycles.max_bounces=int(os.getenv('BOUNCES','4'))
s.cycles.glossy_bounces=2;s.cycles.adaptive_threshold=float(os.getenv('ADAPT','.059'))
s.render.use_motion_blur=os.getenv('BLUR','0' if w<960 else '1')=='1';s.render.use_sequencer=False
s.render.use_overwrite=not bool(os.getenv('KEEP'))
out=p/'work'/os.getenv('OUT','previs');out.mkdir(exist_ok=True,parents=True)
s.render.filepath=str(out)+'/';s.render.image_settings.file_format='PNG'
s.frame_start=int(os.getenv('A','1'));s.frame_end=int(os.getenv('B','1056'));s.frame_step=int(os.getenv('STEP','2'))
print('RENDER',s.frame_start,s.frame_end,s.frame_step,s.render.filepath,w,k,flush=True)
def stat(scene):
 print('SAVED',scene.frame_current,time.time(),flush=True)
bpy.app.handlers.render_write.append(stat)
bpy.ops.render.render(animation=True)
