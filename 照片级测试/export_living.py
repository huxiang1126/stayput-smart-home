"""把照片级客厅的家具减面、缩贴图，导出给网页实时画面用（living.glb），走动时和照片对得上。"""
import sys,os
H=os.path.dirname(os.path.abspath(__file__)); __file__=H+'/living.py'; src=open(__file__).read(); src=src[:src.index("# 射灯\nTRIM")]; sys.argv=['x','--']; exec(src)
bpy.context.view_layer.update()
def flat(n,c,r=.9,img_=None,al=False):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
    if img_: t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=img_; m.node_tree.links.new(t.outputs[0],b.inputs['Base Color'])
    return m
FM={'linen':((.78,.74,.67),.95),'rust':((.52,.15,.06),.95),'olive':((.27,.29,.15),.95),'teddy':((.60,.55,.48),1),'throw':((.52,.35,.22),1),'rug':((.56,.49,.41),1),'black':((.02,.02,.022),.4),'page':((.8,.76,.67),.9)}; done={}
def conv(m):
    if m.name in done: return done[m.name]
    k=m.name.split('.')[0]
    if k in FM: r=flat('L_'+k,*FM[k])
    elif k=='cover': r=flat('L_cover',m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3] if 'Principled BSDF' in m.node_tree.nodes else (.5,.2,.1),.6)
    else:
        b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); im=None; q=[b.inputs['Base Color']]
        while q and not im:
            s=q.pop()
            for l in s.links:
                if l.from_node.type=='TEX_IMAGE': im=l.from_node.image
                else: q+=list(l.from_node.inputs)
        if im and im.size[0]>512: im.scale(512,512)
        r=flat('L_'+m.name,(.5,.5,.5),.35 if 'chair' in m.name else .6,im)
    done[m.name]=r; return r
G={'L_sofa':[],'L_coffee':[],'L_tvstand':[],'L_lounge':[],'L_plantA':[],'L_props':[],'L_rug':[]}
for o in list(bpy.data.objects):
    if o.type not in('MESH','CURVE'): continue
    n=o.name; w=o.matrix_world.translation; g=None
    if n.startswith(('cushion','base','pillow','throw')) or (n.startswith('cyl') and -2.9<w.x<-2 and -3.1<w.y<-.7 and w.z<.2): g='L_sofa'
    elif n.startswith('modern_wooden'): g='L_tvstand'
    elif n.startswith('modern_coffee'): g='L_coffee'
    elif n.startswith('mid_century'): g='L_lounge'
    elif n.startswith(('potted_plant_01','potted_plant_02')): g='L_plantA'
    elif n.startswith(('ceramic','potted_plant_04','wooden_bowl')) or (n.startswith('box') and .40<w.z<.47 and -3.8<w.x<-3.4): g='L_props'
    elif n=='rug': g='L_rug'
    if g and not n.startswith('tube'): G[g].append(o)
BUD={'L_sofa':16000,'L_coffee':1500,'L_tvstand':4000,'L_lounge':9000,'L_plantA':20000,'L_props':9000,'L_rug':400}; dg=bpy.context.evaluated_depsgraph_get(); outs=[]
for g,L in G.items():
    tmp=[]
    for o in L:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); ms=[conv(m) for m in me.materials if m]; me.materials.clear(); [me.materials.append(m) for m in ms]; q=bpy.data.objects.new('t',me); C.objects.link(q); tmp.append(q)
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in tmp]; bpy.context.view_layer.objects.active=tmp[0]; bpy.ops.object.join(); j=bpy.context.object; j.name=g; t=sum(len(p.vertices)-2 for p in j.data.polygons)
    if t>BUD[g]: d=j.modifiers.new('d','DECIMATE'); d.ratio=BUD[g]/t
    outs.append(j); print('GRP',g,len(L),t,[round(v,2) for v in j.dimensions])
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in outs]
bpy.ops.export_scene.gltf(filepath=H+'/../living.glb',export_format='GLB',use_selection=True,export_apply=True,export_image_format='JPEG',export_jpeg_quality=80,export_yup=True,export_animations=False); print('SIZE',os.path.getsize(H+'/../living.glb')//1024)
