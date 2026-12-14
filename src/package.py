"""Ship a self-contained Blender scene with a master and four switchable sound layers."""
from pathlib import Path
import bpy,os,sys,math
P=Path(__file__).resolve().parents[1];W=P/'work';S=bpy.context.scene
name='Another-One.blend'
dest=P/'delivery'/name;dest.parent.mkdir(exist_ok=True)
if S.sequence_editor:S.sequence_editor_clear()
ed=S.sequence_editor_create()
for i,(key,label) in enumerate([('Mix-RU','Полный микс'),('Voices','Реплики'),('Score','Музыка'),('Foley','Движения'),('Room','За окном')],1):
 p=P/'audio/master'/(key+'.wav')
 strip=ed.strips.new_sound(label,str(p),channel=i,frame_start=1)
 strip.name=label;strip.mute=i>1;strip.volume=1.
 if hasattr(strip,'show_waveform'):strip.show_waveform=True
 print('Track',strip.name,strip.frame_final_duration,strip.mute)
S.render.use_sequencer=False;S.render.resolution_percentage=100
S.frame_start=1;S.frame_step=1;S.frame_end=1056;S.sync_mode='AUDIO_SYNC'
S.render.ffmpeg.audio_mixrate=48000
S.render.filepath='//frames/'
S.frame_set(105)
S['Sound']='Канал 1 содержит готовый звук. Для сведения заглушите его и включите каналы 2–5.'
S['Title']='Финальная надпись добавляется при монтаже. Файл для сборки — titles/Verse.tsx.'
S['About']='Независимая анимационная короткометражка.'
bpy.ops.file.pack_all()
for im in bpy.data.images:
 if im.source=='FILE' and im.packed_file:im.filepath_raw='//images/'+Path(im.filepath).name
for sound in bpy.data.sounds:
 print('Sound',sound.name,sound.packed_file is not None)
 assert sound.packed_file is not None,sound.name
 sound.filepath='//sounds/'+Path(sound.filepath).name
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active
   v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=9
   v.overlay.show_overlays=False;v.shading.type='MATERIAL';v.shading.use_scene_lights=True
   v.shading.use_scene_world=True
   if hasattr(v.shading,'use_scene_lights_render'):v.shading.use_scene_lights_render=True
  if area.type=='SEQUENCE_EDITOR':
   seq=area.spaces.active
   if hasattr(seq,'view_type'):seq.view_type='SEQUENCER'
  if area.type=='PROPERTIES':
   area.spaces.active.context='OUTPUT'
guide=bpy.data.texts.new('Прочитайте перед монтажом.txt')
guide.write("""Ещё одну?
Авторская анимация, 24 кадра/с, 44 секунды.

Монтаж
Камера открыта на кадре 105. Начало фильма — кадр 1. У всех 17 планов есть метки.
F12 показывает итоговое освещение и материалы. Рабочий вид упрощает их.
Наезд и повороты камеры записаны в коллекции Direction.
Кадр 211 — первая капля. Кадры 347–445 — смена настроения. Кадр 769 — вторая капля.
Выражения лиц записаны в ключах формы глаз, бровей и губ.
Движение каждой кисти хранится на родительском объекте Brush.
Цвет и время мазков задаёт материал Ink • stroke clock.

Звук
В видеоредакторе включена полная финальная фонограмма на канале 1.
Для работы с отдельными дорожками заглушите канал 1 и включите 2–5.
Встроены речь, партитура, шумы жестов и атмосфера комнаты. В полном миксе также есть мастеринг.
Голоса синтезированы локально на основе Xenia и Kseniya из Silero Models v5_6_ru.
Музыка «Два кита» написана для этой сцены. Использованы ноты VSCO 2 CE, CC0.
Источники и условия приведены в CREDITS.md в репозитории kiku-jw/another-one.

Экспорт
Рендер из этой сцены создаёт чистое изображение. Место для вывода — папка frames рядом с проектом.
Финальная надпись со ссылкой на Эфесянам 4:32 и опциональные субтитры добавляются при монтаже.
Исходники и инструкция по сборке доступны в репозитории kiku-jw/another-one.
""")
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='TEXT_EDITOR':area.spaces.active.text=guide
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
print('PACKED',dest.name,dest.stat().st_size)
