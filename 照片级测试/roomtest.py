import bpy,sys,math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/Volumes/HX/家装/产品/智能家居演示/照片级测试/home.blend'); S=bpy.context.scene; B=lambda x,y,z:Vector((x,-z,y))
P=bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type='METAL'; P.get_devices(); [setattr(d,'use',True) for d in P.devices]; S.cycles.device='GPU'
V={'kitchen':((-3.9,-3.45),(-2.9,-5.18)),'dining':((-2.5,-.75),(-4.2,-2.6)),'bath':((-.6,-1.7),(-1.8,-2.6)),'bedB':((.1,-.8),(1.6,-3)),'bedA':((2.8,-.8),(4.6,-3)),'bed':((.1,3.9),(2.0,2.4)),'mbath':((4.7,2.35),(5.5,.3)),'mbed':((4.9,3.0),(3.4,5.2)),'balcony':((-4.6,4.75),(-1.5,5.5)),'sofa':((-2.35,1.87),(-5.9,1.87))}
a=sys.argv[sys.argv.index('--')+1:]
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; cam.clip_start=.02; cam.sensor_fit='VERTICAL'; cam.angle_y=math.radians(72)
bpy.data.collections['curtain_closed'].hide_render=True
S.render.resolution_x=960; S.render.resolution_y=640; S.render.resolution_percentage=100; S.cycles.samples=48; S.cycles.use_denoising=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.6; S.render.image_settings.file_format='JPEG'
for k in a or V:
    p,l=V[k]; co.location=B(p[0],1.18 if k=='sofa' else 1.5,p[1]); co.rotation_euler=(B(l[0],.9,l[1])-co.location).to_track_quat('-Z','Y').to_euler(); S.render.filepath=f'/private/tmp/claude-501/s/590476444914/scratchpad/v_{k}.jpg'; bpy.ops.render.render(write_still=True); print('VIEW',k,flush=True)
