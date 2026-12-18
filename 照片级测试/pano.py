"""全屋全景：打开 home.blend，按房间分灯光组，渲一张 360° 分层 EXR。
blender -b --factory-startup -P pano.py -- --spot C --curtain 0 --w 6144 --spp 72 [--view 1 看一张普通测试图]"""
import bpy,sys,os,math,time,json
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__)); A=sys.argv[sys.argv.index('--')+1:]
arg=lambda k,d: type(d)(A[A.index('--'+k)+1]) if '--'+k in A else d
SPOTS=json.load(open(H+'/spots.json')); K=arg('spot','C'); sp=SPOTS[K]; CUR=arg('curtain',0); W=arg('w',6144)
bpy.ops.wm.open_mainfile(filepath=H+'/home.blend'); S=bpy.context.scene; VL=bpy.context.view_layer; B=lambda x,y,z:Vector((x,-z,y))
names=set()
for o in bpy.data.objects:
    if 'rm' in o: g=f"{o['kd']}_{o['rm']}"; names.add(g); o['g']=g
have={g.name for g in VL.lightgroups}
for g in sorted(names|{'sky'}):
    if g not in have: VL.lightgroups.add(name=g)
for o in bpy.data.objects:
    if 'g' in o: o.lightgroup=o['g']
S.world.lightgroup='sky'
bpy.data.collections['curtain_closed'].hide_render=not CUR; bpy.data.collections['curtain_open'].hide_render=bool(CUR)
S.render.engine='CYCLES'; P=bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type='METAL'; P.get_devices()
for d in P.devices: d.use=d.type=='METAL'
q=S.cycles; q.device='GPU'; q.samples=arg('spp',72); q.use_adaptive_sampling=True; q.adaptive_threshold=.02; q.use_denoising=True; q.denoiser='OPENIMAGEDENOISE'; q.max_bounces=10; q.diffuse_bounces=5; q.glossy_bounces=4; q.transparent_max_bounces=24; q.sample_clamp_indirect=4; q.caustics_reflective=q.caustics_refractive=False; q.blur_glossy=.5
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; co.location=B(sp['c'][0],sp['eye'],sp['c'][1]); cam.clip_start=.02
S.render.resolution_percentage=100; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.5; t=time.time()
if arg('view',0):
    S.render.resolution_x=960; S.render.resolution_y=640; q.samples=48; cam.sensor_fit='VERTICAL'; cam.angle_y=math.radians(72); co.rotation_euler=(B(sp['to'][0],.95,sp['to'][1])-co.location).to_track_quat('-Z','Y').to_euler(); S.render.image_settings.file_format='JPEG'; S.render.filepath=arg('out',f'/tmp/v_{K}.jpg')
else:
    S.render.resolution_x=W; S.render.resolution_y=W//2; cam.type='PANO'; cam.panorama_type='EQUIRECTANGULAR'; co.rotation_euler=(math.pi/2,0,math.pi/2); VL.cycles.denoising_store_passes=True
    im=S.render.image_settings; im.media_type='MULTI_LAYER_IMAGE'; im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; S.render.filepath=f'{H}/pano_{K}{CUR}.exr'
bpy.ops.render.render(write_still=True); print('RENDER_SECONDS',K,CUR,round(time.time()-t,1),sorted(names))
