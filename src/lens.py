"""One edit decision list. Track curves give positions, targets, lens and aperture."""
from atelier import *
from cues import *
from paths import *
# start frame, slate, camera, target, lens, aperture, depth adjustment, end camera, end target, end lens
TAKES=[
 (1,'Waves',(.185,.663,3.122),(.118,-.41,.049),58,2.3,0.,(.18,.715,3.33),(-.007,-.409,.04),57),
 (35,'An idea',(-.44,-6.71,2.83),(-.026,.482,1.517),38.40,1.45,-.33,(-.036,-6.474,2.451),(.014,.491,1.638),37.04),
 (130,'Careful',(.925,-3.865,2.001),(-.708,.56,1.871),67,1.00,-.528,(1.011,-3.771,1.936),(-.684,.532,1.849),68),
 (155,'The full brush',(1.762,-2.359,1.251),(1.143,-.44,.316),56,3.,0.,(.655,-2.376,1.029),(-.071,-.432,.345),58),
 (200,'A drop',(1.127,-2.007,.934),(-.11,-.434,.209),65,3.25,-.02,(.959,-2.092,.851),(-.151,-.441,.128),63),
 (218,'I said',(.165,-5.398,1.797),(.015,.46,1.723),55,1.03,-.37,(.237,-5.309,1.746),(.017,.46,1.703),55),
 (262,'Sorry',(-1.476,-3.386,1.874),(.705,.502,1.337),62.5,.92,-.519,(-1.413,-3.149,1.82),(.685,.496,1.254),64.5),
 (347,'She catches herself',(1.417,-3.832,1.731),(-.713,.52,1.794),63.5,.99,-.5,(1.188,-3.246,1.835),(-.72,.516,1.799),66.5),
 (446,'A tail',(-.46,.518,2.892),(-.268,-.457,.055),54,2.2,-.015,(-.371,.561,2.796),(-.242,-.467,.048),56),
 (497,'A smile',(-.035,.452,2.195),(-.179,-.435,.047),59,2.1,.0,(-.042,.62,2.516),(-.151,-.436,.043),57),
 (556,'A whale!',(-.882,-3.467,1.567),(.709,.473,1.498),62,.91,-.526,(-.914,-3.374,1.692),(.694,.488,1.574),62),
 (596,'One little favour',(1.216,-3.738,1.627),(-.678,.495,1.832),66,1.17,-.507,(1.441,-3.513,1.638),(-.606,.50,1.811),68),
 (686,'Another one?',(-.47,-5.448,1.857),(.06,.48,1.676),51,1.08,-.383,(-.226,-5.282,1.902),(.047,.425,1.669),51.5),
 (757,'This time on purpose',(-.303,.972,2.062),(.207,-.427,.138),58,2.3,-.026,(-.191,.913,2.287),(.18,-.436,.071),58),
 (782,'Little whale',(-.124,.478,2.796),(.102,-.45,.052),54,2.28,-.012,(.061,.644,3.285),(.016,-.45,.045),54),
 (861,'You and me',(.218,-5.422,2.005),(.009,.426,1.639),51.5,1.21,-.362,(.006,-5.024,1.919),(.004,.4,1.688),52.5),
 (927,'Kindness',(.022,.445,3.636),(.03,-.445,.060),53.2,2.5,-.018,(.821,.514,4.86),(.751,-.411,.056),48.5)]
def makeshot(frame):
    return max(i for i,s in enumerate(TAKES) if frame>=s[0])
def track(f):
    j=makeshot(f);q=TAKES[j];a,title,L,T,lens,apt,adj,L1,T1,lens1=q
    end=TAKES[j+1][0] if j<len(TAKES)-1 else 1057
    u=clamp((f-a)/(end-a-1));t=(f-1)/24
    z=.55*u+.45*smooth(u)
    if j==16:z=ease(f,934,974)*.965+.035*u
    if j==3:z=ease(t,7.11,8.251)
    if j==4:z=ease(t,8.311,8.82)
    loc=V(L).lerp(V(L1),z);tar=V(T).lerp(V(T1),z);fl=lerp(lens,lens1,z)
    if j==3:
        tar.z+=.127*sin(z*pi)+.065*ease(t,6.5,7.1)*(1-z)
        tar.x+=.069*sin(pi*z)
    if j==4:tar.z+=.07*(1-z)-.026*z
    if j==7:tar.z+=-.07*ease(t,14.98,15.62)*(1-ease(t,16.56,17.335))
    if j==6:tar.z+=-.029*ease(t,11.984,12.552)
    if j==10:tar.z+=.054*sin(pi*z)
    return j,loc,tar,fl,apt,(tar-loc).length+adj
def stage():
    collection('Direction')
    c=camera('Camera • 17 takes',(0,-6,2),(0,.6,1.5),50)
    c.data.lens_unit='MILLIMETERS';c.data.display_size=.25;c.data.show_passepartout=True;c.data.passepartout_alpha=1.
    for frame,title,*_ in TAKES:bpy.context.scene.timeline_markers.new(title,frame=frame)
    for f in range(1,1057):
        j,pos,tgt,lens,apt,focus=track(f)
        put(c,'location',f,pos);qput(c,f,(tgt-pos).to_track_quat('-Z','Y'))
        put(c.data,'lens',f,lens);put(c.data,'dof.aperture_fstop',f,apt);put(c.data,'dof.focus_distance',f,focus)
        if j in (0,8,9,13,14,16):near=max(.034,focus-1.572)
        else:near=.052
        put(c.data,'clip_start',f,near)
    return c

def shutter(s):
    # A short exposure on motion. At a hard cut a sample from the other side
    # would send the camera spinning, so the two adjoining frames stay sharp.
    s.render.use_motion_blur=True
    s.render.motion_blur_position='CENTER'
    cuts=[a[0] for a in TAKES[1:]]
    keys={1:0.,2:.34,1055:.34,1056:0.}
    for at in cuts:
        keys.update({at-2:.34,at-1:0.,at:0.,at+1:.34})
    for f,v in sorted(keys.items()):
        s.render.motion_blur_shutter=v
        s.render.keyframe_insert(data_path='motion_blur_shutter',frame=f)
