"""把一张分组 EXR 逐组降噪，存成网页用的 JPG 图层。blender -b --factory-startup -P groups.py -- in.exr 前缀 宽"""
import bpy,sys,os,numpy as np,OpenImageIO as o,time
src,pre,W=sys.argv[sys.argv.index('--')+1:][:3]; W=int(W); src=os.path.abspath(src); t0=time.time()
i=o.ImageInput.open(src); L={}; k=0
while i.seek_subimage(k,0): L[i.spec().channelnames[0].rsplit('.',1)[0].split('.',1)[1]]=k; k+=1
def rd(n): i.seek_subimage(L[n],0); return np.ascontiguousarray(np.array(i.read_image(L[n],0,0,3,'float'))[:,:,:3],dtype='f4')
print('LAYERS',list(L)); S=bpy.context.scene; tmp=os.path.abspath('tmp_'+os.path.basename(pre)); os.makedirs(tmp,exist_ok=True)
def wr(a,p): b=o.ImageBuf(a.copy()); b.write(p)
alb,nor=rd('Denoising Albedo'),rd('Denoising Normal'); wr(alb,tmp+'/alb.exr'); wr(nor,tmp+'/nor.exr'); h,w,_=alb.shape
S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=w,h,100; S.view_settings.view_transform='Raw'
tr=bpy.data.node_groups.new('c','CompositorNodeTree'); S.compositing_node_group=tr; S.render.use_compositing=True
I=lambda p:(lambda n:(setattr(n,'image',bpy.data.images.load(p)),n)[1])(tr.nodes.new('CompositorNodeImage'))
a,n=I(tmp+'/alb.exr'),I(tmp+'/nor.exr'); dn=tr.nodes.new('CompositorNodeDenoise'); tr.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); out=tr.nodes.new('NodeGroupOutput'); tr.links.new(dn.outputs[0],out.inputs[0]); tr.links.new(a.outputs[0],dn.inputs['Albedo']); tr.links.new(n.outputs[0],dn.inputs['Normal'])
if not S.camera: c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera=c
S.render.engine='BLENDER_WORKBENCH'; S.render.image_settings.file_format='OPEN_EXR'; S.render.image_settings.color_depth='32'
SC={}
for g in('ceiling','strip','tv','sky','lamp'):
    wr(rd('Combined_'+g),f'{tmp}/{g}.exr'); im=I(f'{tmp}/{g}.exr'); tr.links.new(im.outputs[0],dn.inputs['Image']); S.render.filepath=f'{tmp}/{g}_dn.exr'; bpy.ops.render.render(write_still=True)
    b=o.ImageBuf(f'{tmp}/{g}_dn.exr'); x=np.maximum(np.array(b.get_pixels(o.FLOAT))[:,:,:3],0)
    if W!=w: x=np.array(o.ImageBufAlgo.resize(o.ImageBuf(x.astype('f4').copy()),roi=o.ROI(0,W,0,W*h//w,0,1,0,3)).get_pixels(o.FLOAT))
    s=max(float(x.mean())*4,1e-4); SC[g]=round(s,6); x=x*np.minimum(1,20*s/np.maximum(x.max(2,keepdims=True),1e-9)); v=np.minimum(x/(x+s),.985)**(1/2.2)*255; e=np.clip(v+np.random.default_rng(1).random(v.shape[:2])[...,None],0,255).astype('u1'); q=o.ImageBuf(np.ascontiguousarray(e).copy()); q.specmod().attribute('Compression','jpeg:90'); q.specmod().attribute('jpeg:subsampling','4:4:4'); q.write(f'{pre}_{g}.jpg'); print('GROUP',g,SC[g],os.path.getsize(f'{pre}_{g}.jpg')//1024,'KB',float(x.mean()))
print('SCALES',pre,SC,round(time.time()-t0,1),'s')
