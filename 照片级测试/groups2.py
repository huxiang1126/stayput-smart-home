"""把一张分组 EXR 逐组降噪，存成网页用的 JPG 图层；能量太小的组丢掉。
blender -b --factory-startup -P groups2.py -- pano_C0.exr C0 6144"""
import bpy,sys,os,json,shutil,numpy as np,OpenImageIO as o,time
src,SET,W=sys.argv[sys.argv.index('--')+1:][:3]; W=int(W); H=os.path.dirname(os.path.abspath(__file__)); src=os.path.join(H,src); P=H+'/../photo'; t0=time.time()
i=o.ImageInput.open(src); L={}; k=0
while i.seek_subimage(k,0): L[i.spec().channelnames[0].rsplit('.',1)[0].split('.',1)[1]]=k; k+=1
def rd(n): i.seek_subimage(L[n],0); return np.ascontiguousarray(np.array(i.read_image(L[n],0,0,3,'float'))[:,:,:3],dtype='f4')
S=bpy.context.scene; tmp=H+'/tmp_'+SET; os.makedirs(tmp,exist_ok=True); os.makedirs(P+'/m',exist_ok=True)
def wr(a,p): b=o.ImageBuf(a.copy()); b.write(p)
G=[n[9:] for n in L if n.startswith('Combined_')]; E={}
for g in G: E[g]=float(np.maximum(rd('Combined_'+g),0).mean())
tot=sum(E.values()); keep=sorted([g for g in G if g=='sky' or E[g]>=.004*tot],key=lambda g:-E[g])[:8]; print('ENERGY',{g:round(E[g]/tot,4) for g in sorted(E,key=lambda g:-E[g])},'KEEP',keep)
alb,nor=rd('Denoising Albedo'),rd('Denoising Normal'); wr(alb,tmp+'/alb.exr'); wr(nor,tmp+'/nor.exr'); h,w,_=alb.shape
S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=w,h,100; S.view_settings.view_transform='Raw'
tr=bpy.data.node_groups.new('c','CompositorNodeTree'); S.compositing_node_group=tr; S.render.use_compositing=True
I=lambda p:(lambda n:(setattr(n,'image',bpy.data.images.load(p)),n)[1])(tr.nodes.new('CompositorNodeImage'))
a,n=I(tmp+'/alb.exr'),I(tmp+'/nor.exr'); dn=tr.nodes.new('CompositorNodeDenoise'); tr.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); out=tr.nodes.new('NodeGroupOutput'); tr.links.new(dn.outputs[0],out.inputs[0]); tr.links.new(a.outputs[0],dn.inputs['Albedo']); tr.links.new(n.outputs[0],dn.inputs['Normal'])
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera=c
S.render.engine='BLENDER_WORKBENCH'; S.render.image_settings.file_format='OPEN_EXR'; S.render.image_settings.color_depth='32'
INFO={}
def enc(x,s,path,q):
    x=x*np.minimum(1,20*s/np.maximum(x.max(2,keepdims=True),1e-9)); v=np.minimum(x/(x+s),.985)**(1/2.2)*255; e=np.clip(v+np.random.default_rng(1).random(v.shape[:2])[...,None],0,255).astype('u1'); b=o.ImageBuf(np.ascontiguousarray(e).copy()); b.specmod().attribute('Compression',f'jpeg:{q}'); b.specmod().attribute('jpeg:subsampling','4:2:0'); b.write(path)
for g in keep:
    wr(rd('Combined_'+g),f'{tmp}/{g}.exr'); im=I(f'{tmp}/{g}.exr'); tr.links.new(im.outputs[0],dn.inputs['Image']); S.render.filepath=f'{tmp}/{g}_dn.exr'; bpy.ops.render.render(write_still=True)
    x=np.maximum(np.array(o.ImageBuf(f'{tmp}/{g}_dn.exr').get_pixels(o.FLOAT))[:,:,:3],0)
    if W!=w: x=np.array(o.ImageBufAlgo.resize(o.ImageBuf(x.astype('f4').copy()),roi=o.ROI(0,W,0,W*h//w,0,1,0,3)).get_pixels(o.FLOAT))
    s=max(float(x.mean())*4,1e-4); INFO[g]={'s':round(s,6),'m':round(float(x.mean()),6)}; enc(x,s,f'{P}/{SET}_{g}.jpg',86)
    xs=np.array(o.ImageBufAlgo.resize(o.ImageBuf(x.astype('f4').copy()),roi=o.ROI(0,3072,0,1536,0,1,0,3)).get_pixels(o.FLOAT)); enc(np.maximum(xs,0),s,f'{P}/m/{SET}_{g}.jpg',84); print('GROUP',SET,g,INFO[g],os.path.getsize(f'{P}/{SET}_{g}.jpg')//1024,'KB',flush=True)
json.dump(INFO,open(f'{H}/sets_{SET}.json','w')); shutil.rmtree(tmp); print('SETDONE',SET,len(keep),round(time.time()-t0,1),'s')
