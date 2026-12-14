import sys,os,pathlib,time,bpy
p=pathlib.Path(__file__).resolve().parents[1]
s=bpy.context.scene;prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='METAL';prefs.refresh_devices()
for d in prefs.devices:d.use=d.type=='METAL'
s.cycles.device='GPU';s.render.use_persistent_data=True
s.render.resolution_percentage=100
s.cycles.denoising_use_gpu=os.getenv('GPU_DENOISE','1')=='1'
s.cycles.use_auto_tile=True;s.cycles.tile_size=int(os.getenv('TILE','2048'))
print('MEMORY',s.cycles.denoising_use_gpu,s.cycles.tile_size,flush=True)
w=int(os.getenv('W','640'));k=int(os.getenv('SAMPLES','4'))
s.render.resolution_x=w;s.render.resolution_y=round(w*9/16)
s.cycles.samples=k;s.cycles.adaptive_min_samples=min(int(os.getenv('MINIMUM','4')),k)
s.cycles.diffuse_bounces=int(os.getenv('DIFFUSE','1'));s.cycles.max_bounces=int(os.getenv('BOUNCES','4'))
s.cycles.glossy_bounces=2;s.cycles.adaptive_threshold=float(os.getenv('ADAPT','.062'))
s.render.use_motion_blur=os.getenv('BLUR','0' if w<960 else '1')=='1';s.render.use_sequencer=False
fold=p/'work'/os.getenv('OUT','rushes');fold.mkdir(parents=True,exist_ok=True)
fr=[]
for a in sys.argv[sys.argv.index('--')+1:]:
 if ':' in a:fr+=list(range(*map(int,a.split(':'))))
 else:fr.append(int(a))
print('RUSHES',len(fr),fold,w,k,flush=True)
for f in fr:
 dest=fold/('%04d.png'%f)
 if dest.exists() and os.getenv('KEEP'):continue
 start=time.monotonic();s.frame_set(f);s.render.filepath=str(dest)
 bpy.ops.render.render(write_still=True)
 print('Frame',f,round(time.monotonic()-start,3),flush=True)
