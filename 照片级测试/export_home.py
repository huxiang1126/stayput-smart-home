"""把 home.py 里新做的全屋家具减面、换成简单材质，导出给网页实时画面用（home.glb + home.json）。
blender -b --factory-startup -P export_home.py"""
import sys,os,json,re
H=os.path.dirname(os.path.abspath(__file__)); hs=open(H+'/home.py').read()
a=hs.index("bpy.context.view_layer.update()\nfor g in('main'"); b=hs.index("bpy.ops.wm.save_as_mainfile")
TAGS=[]
def _tag(label):
    def deco(fn):
        def w(*A,**K):
            before=set(bpy.data.objects); r=fn(*A,**K); TAGS.append((label,[o for o in bpy.data.objects if o not in before])); return r
        return w
    return deco
body=hs[a:b]
for fn,lab in(('bed','F_bed'),('wardrobe','F_wardrobe'),('nstand','F_ns'),('dchair','F_chair'),('toilet','F_toilet'),('vanity','F_vanity')): body=body.replace(f'\ndef {fn}(',f"\n@_tag('{lab}')\ndef {fn}(")
exec(hs[:a]); BASE={o.name for o in bpy.data.objects}; exec(body)
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
skip=set(bpy.data.collections['curtain_open'].all_objects)|set(bpy.data.collections['curtain_closed'].all_objects)
new=[o for o in bpy.data.objects if o.name not in BASE and o.type in('MESH','CURVE') and o not in skip and not o.name.startswith('led') and not o.hide_render]
print('NEW',len(new))
done={}
def avg(node,depth=0):
    cs=[]
    if node.type=='VALTORGB': cs+=[tuple(e.color[:3]) for e in node.color_ramp.elements]
    for s in node.inputs:
        if s.type!='RGBA': continue
        if s.links and depth<5:
            for l in s.links: cs+=avg(l.from_node,depth+1)
        elif not s.links and s.name not in('Emission Color','Specular Tint','Sheen Tint','Coat Tint','Subsurface Color'): cs.append(tuple(s.default_value[:3]))
    return cs
def conv(m):
    if m.name in done: return done[m.name]
    n=bpy.data.materials.new('H_'+m.name.split('.')[0]); n.use_nodes=True; pb=next(x for x in n.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    src=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None) if m.use_nodes else None; col=(.6,.58,.55); rough=.7; metal=0; im=None
    if src:
        s=src.inputs['Base Color']
        if s.links:
            q=[s]; seen=0
            while q and not im and seen<60:
                t=q.pop(); seen+=1
                for l in t.links:
                    if l.from_node.type=='TEX_IMAGE' and l.from_node.image: im=l.from_node.image
                    else: q+=list(l.from_node.inputs)
            if not im:
                cs=avg(s.links[0].from_node); cs=[c for c in cs if sum(c)>.02] or [(.6,.58,.55)]; col=tuple(sum(c[i] for c in cs)/len(cs) for i in range(3))
        else: col=tuple(s.default_value[:3])
        r=src.inputs['Roughness']; rough=r.default_value if not r.links else .55; metal=src.inputs['Metallic'].default_value
        tr=src.inputs['Transmission Weight'].default_value if 'Transmission Weight' in src.inputs else 0
        if tr>.5: n.blend_method='BLEND'; pb.inputs['Alpha'].default_value=.22; col=(.75,.85,.88); rough=.08
    else:
        e=next((x for x in m.node_tree.nodes if x.type=='EMISSION'),None) if m.use_nodes else None
        if e: col=tuple(e.inputs['Color'].default_value[:3]) if not e.inputs['Color'].links else (.9,.85,.75)
    if im:
        if im.size[0]>512: im.scale(512,max(1,im.size[1]*512//im.size[0]))
        t=n.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; n.node_tree.links.new(t.outputs[0],pb.inputs['Base Color'])
    else: pb.inputs['Base Color'].default_value=(*col,1)
    pb.inputs['Roughness'].default_value=max(.12,min(1,rough)); pb.inputs['Metallic'].default_value=metal; done[m.name]=n; return n
tagged={}
for lab,L in TAGS:
    L=[o for o in L if o in new]
    if L: tagged[id(L[0])]=(lab,L)
intag={o for _,L in tagged.values() for o in L}
groups=[]   # (name, objs, budget)
BUD={'F_bed':11000,'F_wardrobe':1500,'F_ns':5000,'F_chair':1800,'F_toilet':2500,'F_vanity':5000}; cnt={}
for lab,L in tagged.values():
    c=ctr(L[0])[2]; rm=room_of(c.x,-c.y) or 'x'; k=f'{lab}_{rm}'; cnt[k]=cnt.get(k,0)+1; groups.append((f'{k}_{cnt[k]}',L,BUD[lab]))
rest={}
for o in new:
    if o in intag: continue
    lo,hi,c=ctr(o); rm=room_of(c.x,-c.y) or 'x'; rest.setdefault(rm,[]).append(o)
for rm,L in rest.items(): groups.append((f'H_{rm}',L,{'kitchen':26000,'dining':16000,'bath':14000,'mbath':16000,'balcony':22000}.get(rm,9000)))
# 障碍：落地、够高的东西的占地矩形
obst=[]
for o in new:
    lo,hi,c=ctr(o)
    if lo.z<.45 and hi.z>.25 and (hi.x-lo.x)*(hi.y-lo.y)>.02 and (hi.x-lo.x)<4 and (hi.y-lo.y)<4 and not o.name.startswith(('casing','frame','sill','trim')): obst.append([round(lo.x,2),round(-hi.y,2),round(hi.x,2),round(-lo.y,2)])
lamps=[{'rm':o['rm'] if 'rm' in o else room_of(o.matrix_world.translation.x,-o.matrix_world.translation.y),'p':[round(o.matrix_world.translation.x,3),round(-o.matrix_world.translation.y,3)],'h':round(o.matrix_world.translation.z,3)} for o in bpy.data.objects if o.type=='LIGHT' and o.name not in BASE and o.lightgroup=='lamp']
leds=[]
for o in bpy.data.objects:
    if o.name not in BASE and o.name.startswith('led'): lo,hi,c=ctr(o); leds.append({'rm':room_of(c.x,-c.y),'lo':[round(lo.x,3),round(lo.z,3),round(-hi.y,3)],'hi':[round(hi.x,3),round(hi.z,3),round(-lo.y,3)]})
outs=[]; C_=bpy.context.scene.collection
for name,L,bud in groups:
    tmp=[]
    for o in L:
        try: me=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        except Exception as e: print('SKIP',o.name,e); continue
        if not me.polygons: continue
        me.transform(o.matrix_world); ms=[conv(m) if m else None for m in me.materials]; me.materials.clear(); [me.materials.append(m or conv(bpy.data.materials[0])) for m in ms]
        q=bpy.data.objects.new('t',me); C_.objects.link(q); tmp.append(q)
    if not tmp: continue
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in tmp]; bpy.context.view_layer.objects.active=tmp[0]
    if len(tmp)>1: bpy.ops.object.join()
    j=bpy.context.view_layer.objects.active; j.name=name; t=sum(len(p.vertices)-2 for p in j.data.polygons)
    if t>bud: d=j.modifiers.new('d','DECIMATE'); d.ratio=bud/t
    outs.append(j); print('GRP',name,len(L),t,'->',min(t,bud),[round(v,2) for v in j.dimensions])
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in outs]
bpy.ops.export_scene.gltf(filepath=H+'/../home.glb',export_format='GLB',use_selection=True,export_apply=True,export_image_format='JPEG',export_jpeg_quality=78,export_yup=True,export_animations=False)
json.dump({'obst':obst,'lamps':lamps,'leds':leds},open(H+'/../home.json','w')); print('SIZE',os.path.getsize(H+'/../home.glb')//1024,'KB',len(obst),'obst',lamps,len(leds),'leds',sorted(done))
