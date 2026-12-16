"""客厅照片级：墙、门、窗、设备位置取自演示导出的 scene2.glb，家具换高精度模型，灯光分组输出。
blender -b --factory-startup -P living.py -- --view tv|sofa|window|pano --curtain 0|1 --spp 96 --w 1200 --out 名字"""
import bpy, bmesh, math, time, random, sys, os
from mathutils import Vector, Matrix, noise
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
arg=lambda k,d:(type(d)(A[A.index('--'+k)+1]) if '--'+k in A else d)
VIEW,CURT,SPP,WID,OUT=arg('view','tv'),arg('curtain',0),arg('spp',96),arg('w',1200),arg('out','t')
H0=os.path.dirname(os.path.abspath(__file__)); AS=H0+'/素材/'
random.seed(4); bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=S.collection
B=lambda x,y,z:Vector((x,-z,y))
SPOT=arg('spot','A'); EYE={'A':(-.95,1.45,2.2),'B':(-4.85,1.45,2.75)}[SPOT]
# ---------- 材质 ----------
def nodes(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; return m,nt,next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
def N(nt,t,**k):
    n=nt.nodes.new('ShaderNode'+t)
    for a,v in k.items(): setattr(n,a,v)
    return n
def img(p,data=False):
    i=bpy.data.images.load(AS+p,check_existing=True)
    if data: i.colorspace_settings.name='Non-Color'
    return i
def plain(name,c,r=.5,metal=0,**k):
    m,nt,b=nodes(name); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    bv=N(nt,'Bevel',samples=4); bv.inputs[0].default_value=.003; nt.links.new(bv.outputs[0],b.inputs['Normal']); return m
def boxmat(name,folder,size,tint=None,sat=1,val=1,rough=(.5,1),bump=.3,dist=.002,coord='pos',rot=(0,0,0),sheen=0,rnd=False,trans=0,ext='jpg'):
    """世界坐标盒式投影，size = 贴图对应的真实边长（米）"""
    m,nt,b=nodes(name); L=nt.links
    if coord=='pos': src=N(nt,'NewGeometry').outputs['Position']
    else: src=N(nt,'TexCoord').outputs['Object']
    mp=N(nt,'Mapping'); mp.inputs['Scale'].default_value=(1/size,)*3; mp.inputs['Rotation'].default_value=rot; L.new(src,mp.inputs[0])
    if rnd:
        oi=N(nt,'ObjectInfo'); mu=N(nt,'VectorMath',operation='SCALE'); cb=N(nt,'CombineXYZ'); L.new(oi.outputs['Random'],cb.inputs[0]); L.new(oi.outputs['Random'],cb.inputs[1]); L.new(oi.outputs['Random'],cb.inputs[2]); L.new(cb.outputs[0],mu.inputs[0]); mu.inputs['Scale'].default_value=7.3; L.new(mu.outputs[0],mp.inputs['Location'])
    def T(f,data):
        t=N(nt,'TexImage',image=img(f'{folder}/{f}.{ext}',data),projection='BOX'); t.projection_blend=.25; L.new(mp.outputs[0],t.inputs[0]); return t
    d=T('Diffuse',False); hs=N(nt,'HueSaturation'); hs.inputs['Saturation'].default_value=sat; hs.inputs['Value'].default_value=val; L.new(d.outputs[0],hs.inputs['Color']); col=hs.outputs[0]
    if tint:
        mx=N(nt,'Mix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=1; L.new(col,mx.inputs[6]); mx.inputs[7].default_value=(*tint,1); col=mx.outputs[2]
    L.new(col,b.inputs['Base Color'])
    r=T('Rough',True); mr=N(nt,'MapRange'); mr.inputs['To Min'].default_value,mr.inputs['To Max'].default_value=rough; L.new(r.outputs[0],mr.inputs[0]); L.new(mr.outputs[0],b.inputs['Roughness'])
    bv=N(nt,'Bevel',samples=4); bv.inputs[0].default_value=.003; bw=N(nt,'RGBToBW'); L.new(d.outputs[0],bw.inputs[0]); bp=N(nt,'Bump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=dist; L.new(bw.outputs[0],bp.inputs['Height']); L.new(bv.outputs[0],bp.inputs['Normal']); L.new(bp.outputs[0],b.inputs['Normal'])
    if sheen: b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Sheen Roughness'].default_value=.4
    if trans:
        tr=N(nt,'BsdfTranslucent'); L.new(col,tr.inputs[0]); ms=N(nt,'MixShader'); ms.inputs[0].default_value=trans; o=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); L.new(b.outputs[0],ms.inputs[1]); L.new(tr.outputs[0],ms.inputs[2]); L.new(ms.outputs[0],o.inputs[0])
    return m
def floormat():
    m,nt,b=nodes('floor'); L=nt.links; g=N(nt,'NewGeometry'); mp=N(nt,'Mapping'); mp.inputs['Scale'].default_value=(1/1.9,)*3; mp.inputs['Rotation'].default_value=(0,0,0); L.new(g.outputs['Position'],mp.inputs[0])
    T=lambda f,d:(lambda t:(L.new(mp.outputs[0],t.inputs[0]),t)[1])(N(nt,'TexImage',image=img('laminate_floor_02/'+f+'.jpg',d)))
    d=T('Diffuse',0); hs=N(nt,'HueSaturation'); hs.inputs['Saturation'].default_value=.95; hs.inputs['Value'].default_value=.92; L.new(d.outputs[0],hs.inputs['Color']); L.new(hs.outputs[0],b.inputs['Base Color'])
    r=T('Rough',1); mr=N(nt,'MapRange'); mr.inputs['To Min'].default_value=.16; mr.inputs['To Max'].default_value=.62; L.new(r.outputs[0],mr.inputs[0]); L.new(mr.outputs[0],b.inputs['Roughness'])
    nm=N(nt,'NormalMap',space='WORLD'); nm.inputs[0].default_value=.8; L.new(T('nor_gl',1).outputs[0],nm.inputs['Color']); L.new(nm.outputs[0],b.inputs['Normal']); return m
def glass(name='glass',tint=(.93,.97,.96)):
    m,nt,b=nodes(name); L=nt.links; o=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); t=N(nt,'BsdfTransparent'); t.inputs[0].default_value=(*tint,1); g=N(nt,'BsdfGlossy'); g.inputs['Roughness'].default_value=0; lw=N(nt,'LayerWeight'); pw=N(nt,'Math',operation='POWER'); pw.inputs[1].default_value=5; L.new(lw.outputs['Facing'],pw.inputs[0]); f=N(nt,'MapRange'); f.inputs['To Min'].default_value=.045; L.new(pw.outputs[0],f.inputs[0]); x=N(nt,'MixShader'); L.new(f.outputs[0],x.inputs[0]); L.new(t.outputs[0],x.inputs[1]); L.new(g.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0]); return m
def emis(name,c,s,image=None,off=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); e=N(nt,'Emission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=s; o=N(nt,'OutputMaterial'); nt.links.new(e.outputs[0],o.inputs[0])
    if off: d=N(nt,'BsdfDiffuse'); d.inputs[0].default_value=(*off,1); a=N(nt,'AddShader'); nt.links.new(e.outputs[0],a.inputs[0]); nt.links.new(d.outputs[0],a.inputs[1]); nt.links.new(a.outputs[0],o.inputs[0])   # 关灯时是白色灯罩，不是黑洞
    if image: t=N(nt,'TexImage',image=image); nt.links.new(t.outputs[0],e.inputs[0])
    return m
WARM=(1,.87,.73); WARM2=(1,.74,.50)
FLOOR=floormat(); WALL=None
def paint(name,c):
    m,nt,b=nodes(name); L=nt.links; g=N(nt,'NewGeometry'); n1=N(nt,'TexNoise'); n1.inputs['Scale'].default_value=260; n1.inputs['Detail'].default_value=4; n2=N(nt,'TexNoise'); n2.inputs['Scale'].default_value=1.3; n2.inputs['Detail'].default_value=3
    for n in(n1,n2): L.new(g.outputs['Position'],n.inputs['Vector'])
    bv=N(nt,'Bevel',samples=4); bv.inputs[0].default_value=.004; bp=N(nt,'Bump'); bp.inputs['Strength'].default_value=.18; bp.inputs['Distance'].default_value=.0006; L.new(n1.outputs[0],bp.inputs['Height']); L.new(bv.outputs[0],bp.inputs['Normal']); L.new(bp.outputs[0],b.inputs['Normal'])
    mx=N(nt,'Mix',data_type='RGBA'); mx.inputs[6].default_value=(*[v*.965 for v in c],1); mx.inputs[7].default_value=(*c,1); L.new(n2.outputs[0],mx.inputs[0]); L.new(mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.82; return m
WALL=paint('wall',(.78,.745,.69))
CEIL=plain('ceil',(.84,.82,.79),.95); SKIRT=plain('skirt',(.80,.78,.74),.4); OAK=boxmat('oak','oak_veneer_01',1.6,sat=.9,val=.95,rough=(.35,.7),bump=.15,rnd=True,rot=(0,math.pi/2,0))
OAKH=boxmat('oakh','oak_veneer_01',1.6,sat=.9,val=.85,rough=(.3,.6),bump=.15); BLACK=plain('black',(.018,.018,.02),.42,.6); STEEL=plain('steel',(.6,.6,.6),.25,1)
LINEN=boxmat('linen','curly_teddy_natural',.42,tint=(1,.96,.90),sat=.25,val=1.25,rough=(.9,1),bump=.9,dist=.004,coord='obj',sheen=.3)
CURTAIN=None
def drape():
    m,nt,b=nodes('drape'); L=nt.links; uv=N(nt,'UVMap'); hs=[]
    for k,(sx,sy) in enumerate(((1,.02),(.02,1))):      # 经纬纱：两个方向各一层细噪声，不用会拉花的贴图
        mp=N(nt,'Mapping'); mp.inputs['Scale'].default_value=(sx,sy,1); L.new(uv.outputs[0],mp.inputs[0]); n=N(nt,'TexNoise'); n.inputs['Scale'].default_value=420; n.inputs['Detail'].default_value=2; L.new(mp.outputs[0],n.inputs['Vector']); hs.append(n.outputs[0])
    a=N(nt,'Math',operation='ADD'); L.new(hs[0],a.inputs[0]); L.new(hs[1],a.inputs[1]); r=N(nt,'MapRange'); r.inputs['From Min'].default_value=.6; r.inputs['From Max'].default_value=1.4; L.new(a.outputs[0],r.inputs[0])
    mx=N(nt,'Mix',data_type='RGBA'); mx.inputs[6].default_value=(.60,.555,.485,1); mx.inputs[7].default_value=(.74,.70,.63,1); L.new(r.outputs[0],mx.inputs[0]); L.new(mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.95; b.inputs['Sheen Weight'].default_value=.2
    bp=N(nt,'Bump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.0006; L.new(r.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    t=N(nt,'BsdfTranslucent'); L.new(mx.outputs[2],t.inputs[0]); ms=N(nt,'MixShader'); ms.inputs[0].default_value=.12; o=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); L.new(b.outputs[0],ms.inputs[1]); L.new(t.outputs[0],ms.inputs[2]); L.new(ms.outputs[0],o.inputs[0]); return m
CURTAIN=drape()
TEDDY=boxmat('teddy','curly_teddy_natural',.34,sat=.6,val=1.05,rough=(.95,1),bump=1,dist=.012,sheen=.5,coord='obj')
RUG=boxmat('rug','curly_teddy_natural',.42,tint=(.92,.86,.78),sat=.7,val=.95,rough=(.95,1),bump=1,dist=.015,sheen=.4)
RUST=boxmat('rust','rough_linen',.25,tint=(.62,.20,.09),sat=0,val=2.1,rough=(.85,1),bump=.7,dist=.0015,coord='obj',sheen=.4)
OLIVE=boxmat('olive','rough_linen',.25,tint=(.30,.32,.19),sat=0,val=2.1,rough=(.85,1),bump=.7,dist=.0015,coord='obj',sheen=.4)
THROW=boxmat('throw','curly_teddy_natural',.3,tint=(.80,.62,.46),sat=.5,val=.95,rough=(.95,1),bump=.8,dist=.003,sheen=.5,coord='obj')
GLASS=glass()
# ---------- 户型骨架 ----------
bpy.ops.import_scene.gltf(filepath=H0+'/scene2.glb')
VL=S.view_layers[0]
for g in('ceiling','strip','tv','sky','lamp'): VL.lightgroups.add(name=g)
def setm(o,m): o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(m)
for o in list(bpy.data.objects):
    if o.type!='MESH': continue
    n=o.name; mn=(o.data.materials[0].name if o.data.materials and o.data.materials[0] else '')
    if n.startswith(('F_tvstand~客厅','F_sofa~客厅','F_coffee~客厅','F_plant~')): bpy.data.objects.remove(o); continue
    if n.startswith('ShapeGeometry'):
        setm(o,CEIL if 'f1eee8' in n else FLOOR)
        if 'f1eee8' not in n and o.matrix_world.translation.z>1: setm(o,CEIL)
        mt=bpy.data.materials.get(mn); continue
    if 'BoxGeometry' in n and n.split('#')[0].endswith('e9e5de'):
        setm(o,WALL); WI=globals().get('WI',0)+1; k=1-.0012*(WI%11); o.scale=(o.scale.x*k if o.dimensions.x<.3 else o.scale.x*(1-.0003*(WI%11)),o.scale.y*k if o.dimensions.y<.3 else o.scale.y*(1-.0003*(WI%11)),o.scale.z); continue   # 墙角重叠面错开零点几毫米，避免自遮挡黑边
    if 'BoxGeometry' in n and 'f6f3ee' in n: setm(o,SKIRT); continue
    if n.startswith('SLAT'): setm(o,OAK); continue
    if '9fc0d6' in n: setm(o,GLASS); continue
    if 'ffe6c8' in n: setm(o,emis('strip',WARM2,30,off=(.7,.68,.62))); o.lightgroup='strip'; continue
    if 'Light diffuser' in n or 'Light diffuser' in mn: setm(o,emis('lamp_disc',WARM,5,off=(.8,.79,.76))); o.lightgroup='ceiling'; continue
    if 'TV screen' in mn or 'TV screen' in n: setm(o,plain('scr',(.004,.004,.005),.08)); TVO=o; continue
    if n.startswith('F_dtable') or n.startswith('F_chair'):
        if 'abric' in mn: setm(o,RUST)
        elif 'ak' in mn or 'alnut' in mn: setm(o,OAKH)
    if n.startswith('F_bed') and ('inen' in mn or 'abric' in mn): setm(o,LINEN if 'inen' in mn else RUST)
    for m in o.data.materials:
        b=m and m.node_tree and next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
        if b: b.inputs['Emission Strength'].default_value=0
def mesh(name,bm,mat,smooth=True):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); C.objects.link(o); me.materials.append(mat)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    return o
def box(c,s,mat,r=.004,name='box',rotz=0):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=s,verts=bm.verts)
    if r: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(r,min(s)*.45),segments=3,affect='EDGES',profile=.5)
    o=mesh(name,bm,mat,bool(r)); o.location=c; o.rotation_euler=(0,0,rotz); return o
def cyl(c,r,h,mat,r2=None,seg=64,name='cyl',cap=True):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=cap,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h); o=mesh(name,bm,mat); o.location=c; return o
def tube(pts,r,mat,cyclic=False):
    cu=bpy.data.curves.new('tube','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u=cyclic
    for p,q in zip(sp.points,pts): p.co=(*q,1)
    o=bpy.data.objects.new('tube',cu); C.objects.link(o); cu.materials.append(mat); return o
# 软包：圆角方盒 + 鼓起 + 自然褶 + 包边
def cushion(c,s,mat,puff=.03,r=.06,rot=(0,0,0),pipe=True,wr=.006,n=28,seed=0):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=n,use_grid_fill=True); h=Vector(s)/2; off=Vector((seed*3.1,seed*1.7,0))
    for v in bm.verts:
        u=v.co.copy(); p=Vector((u.x*h.x,u.y*h.y,u.z*h.z)); core=Vector([max(-h[i]+r,min(h[i]-r,p[i])) for i in range(3)]); d=p-core
        if d.length>1e-6: p=core+d.normalized()*r
        fx,fy,fz=1-u.x**2,1-u.y**2,1-u.z**2; th=min(range(3),key=lambda i:s[i]); bul=[fy*fz,fx*fz,fx*fy]
        for i in range(3):
            if abs(u[i])>.5: p[i]+=math.copysign(1,u[i])*puff*(bul[i]**.6 if bul[i]>0 else 0)*(1 if i==th else .35)
        q=p*4+off; p+=Vector((noise.noise(q),noise.noise(q+Vector((9,0,0))),noise.noise(q+Vector((0,9,0)))))*wr*1.6+Vector((0,0,noise.noise(p*13+off)))*wr*.5; v.co=p
    o=mesh('cushion',bm,mat); o.location=c; o.rotation_euler=rot
    if pipe:
        th=min(range(3),key=lambda i:s[i]); ax=[i for i in range(3) if i!=th]; pts=[]
        for k in range(120):
            a=k/120*2*math.pi; e=.22; x,y=math.cos(a),math.sin(a); p=[0,0,0]; p[ax[0]]=math.copysign(abs(x)**e,x)*(h[ax[0]]+puff*.12); p[ax[1]]=math.copysign(abs(y)**e,y)*(h[ax[1]]+puff*.12); pts.append(p)
        t=tube(pts,.0035,mat,True); t.parent=o
    return o
def pillow(c,w,t,mat,rot,seed):
    bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=36,y_segments=36,size=1); top=bm.verts[:]; 
    for sgn in(1,-1):
        if sgn==-1: d=bmesh.ops.duplicate(bm,geom=bm.faces[:]+bm.edges[:]+bm.verts[:]); vs=[g for g in d['geom'] if isinstance(g,bmesh.types.BMVert)]; bmesh.ops.reverse_faces(bm,faces=[g for g in d['geom'] if isinstance(g,bmesh.types.BMFace)])
        else: vs=top
        for v in vs:
            x,y=v.co.x,v.co.y; k=max(0,(1-x*x))*max(0,(1-y*y)); z=t/2*k**.42; pin=1-.10*(1-abs(x)*abs(y)) if abs(x)+abs(y)<1.75 else 1-.10*(1-abs(x)*abs(y))-.22*(abs(x)+abs(y)-1.75); q=Vector((x*2+seed,y*2,sgn)); cr=.012*noise.noise(q*1.6)*k+.006*noise.noise(q*4)*k
            v.co=Vector((x*w/2*pin,y*w/2*pin,sgn*(z+cr*(1 if k>0 else 0))))
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0015); o=mesh('pillow',bm,mat); o.location=c; o.rotation_euler=rot; return o
def ph(name,loc,rotz=0,scale=1,fit=None):
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{AS}{name}/{name}.gltf'); new=[o for o in bpy.data.objects if o not in before]; bpy.context.view_layer.update()
    for o in new: o.animation_data_clear()
    ms=[o for o in new if o.type=='MESH']; P=[o.matrix_world@Vector(c) for o in ms for c in o.bound_box]; lo=Vector([min(p[i] for p in P) for i in range(3)]); hi=Vector([max(p[i] for p in P) for i in range(3)])
    sc=Vector([fit[i]/(hi-lo)[i] for i in range(3)]) if fit else Vector((scale,)*3); e=bpy.data.objects.new(name,None); C.objects.link(e); piv=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
    M=Matrix.Translation(loc)@Matrix.Rotation(rotz,4,'Z')@Matrix.Diagonal((*sc,1))@Matrix.Translation(-piv)
    for o in new:
        if o.parent is None: o.matrix_world=M@o.matrix_world
    print('PH',name,[round(v,2) for v in (hi-lo)]); return e
# ---------- 家具 ----------
ph('modern_wooden_cabinet',B(-5.745,0,1.8725),math.pi/2,fit=(2.05,.43,.50))
ph('modern_coffee_table_01',B(-3.751,.016,1.8725),0)
ph('mid_century_lounge_chair',B(-3.95,.0,.18),math.radians(-28),.84)
ph('potted_plant_01',B(-5.62,0,3.42),.6,1.12); ph('potted_plant_02',B(-5.2,0,4.85),1.2,1.15)
ph('ceramic_vase_01',B(-5.74,.50,1.02),0,.85); ph('ceramic_vase_04',B(-5.70,.50,1.22),.8,.62); ph('potted_plant_04',B(-3.90,.405,1.40),0,.62); ph('wooden_bowl_01',B(-3.76,.405,2.26),.4,.85)
# 地毯
bm=bmesh.new(); pts=[]
for cx_,cy_,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
    for k in range(9): a=math.radians(a0+k*11.25); pts.append((cx_*(1.05-.06)+.06*math.cos(a),cy_*(1.45-.06)+.06*math.sin(a)))
top=[bm.verts.new((x,y,.008)) for x,y in pts]; bot=[bm.verts.new((x*1.002,y*1.002,-.008)) for x,y in pts]; bm.faces.new(top)
for k in range(len(pts)): q=(k+1)%len(pts); bm.faces.new((bot[k],bot[q],top[q],top[k]))
o=mesh('rug',bm,RUG,False); o.location=B(-3.65,.008,1.8725)
# 沙发：2.2 × 0.92 m，面向 -x（电视）
sx,sz=-2.46,1.8725; W=2.2
def SB(dx,y,dz): return B(sx+dx,y,sz+dz)
box(SB(.0,.21,0),(.86,W-.08,.16),LINEN,.03,'base')
for dz in(-1,1):
    for dx in(-.33,.33): cyl(SB(dx,.065,dz*(W/2-.16)),.019,.13,BLACK,.012)
for dz in(-1,1): cushion(SB(.0,.37,dz*(W/2-.09)),(.90,.19,.46),LINEN,.014,.05,seed=dz+3)
cushion(SB(.375,.50,0),(.17,W-.36,.62),LINEN,.012,.05,seed=7)
cw=(W-.38)/2
for i,dz in enumerate((-cw/2,cw/2)):
    cushion(SB(-.07,.375,dz),(.74,cw-.008,.17),LINEN,.026,.05,seed=i+11); cushion(SB(.205,.64,dz),(.20,cw-.02,.44),LINEN,.045,.07,rot=(0,math.radians(9),0),seed=i+20,wr=.009)
pillow(SB(.02,.625,-.70),.48,.21,RUST,(math.radians(90),math.radians(6),math.radians(-80)),1); pillow(SB(-.09,.63,-.44),.42,.19,TEDDY,(math.radians(82),math.radians(-9),math.radians(-80)),2); pillow(SB(.0,.625,.72),.48,.21,OLIVE,(math.radians(88),math.radians(-5),math.radians(-99)),3)
# 盖毯：布料模拟搭在沙发靠背和扶手上
def throw():
    cols=[o for o in bpy.data.objects if o.name.startswith(('cushion','base'))]
    for o in cols: o.modifiers.new('c','COLLISION'); o.collision.thickness_outer=.006; o.collision.cloth_friction=40
    bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=90,y_segments=44,size=.5); bmesh.ops.scale(bm,vec=(1.55,.62,1),verts=bm.verts); o=mesh('throw',bm,THROW); o.location=SB(.30,.98,.42); o.rotation_euler=(0,0,math.radians(8))
    for v in o.data.vertices: v.co.z+=.004*noise.noise(v.co*7)
    cl=o.modifiers.new('cl','CLOTH'); q=cl.settings; q.quality=10; q.mass=.35; q.tension_stiffness=12; q.compression_stiffness=12; q.shear_stiffness=6; q.bending_stiffness=.6; q.air_damping=2; cl.collision_settings.use_self_collision=True; cl.collision_settings.self_distance_min=.004; cl.collision_settings.distance_min=.004; cl.collision_settings.collision_quality=4
    S.frame_end=110; cl.point_cache.frame_end=110
    for f in range(1,111): S.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.009; sb=o.modifiers.new('sb','SUBSURF'); sb.levels=sb.render_levels=1
    for p in me.polygons: p.use_smooth=True
    for c in cols: c.modifiers.clear()
throw()
# 书
def book(c,s,col,rz):
    box(c,(s[0]-.006,s[1]-.006,s[2]-.006),plain('page',(.80,.76,.67),.9),.001,rotz=rz)
    m=plain('cover',col,.55); 
    for sg in(-1,1): box(c+Vector((0,0,sg*(s[2]/2-.0015))),(s[0],s[1],.003),m,.001,rotz=rz)
    box(c+Matrix.Rotation(rz,3,'Z')@Vector((-s[0]/2+.0015,0,0)),(.003,s[1],s[2]),m,.001,rotz=rz)
book(B(-3.62,.420,1.50),(.19,.26,.028),(.62,.60,.55),.1); book(B(-3.61,.446,1.50),(.17,.24,.022),(.50,.17,.09),-.12)
# 落地灯
lx,lz=-4.95,-.12; cyl(B(lx,.012,lz),.14,.024,BLACK); cyl(B(lx,.74,lz),.009,1.46,BLACK)
SH,nt,b=nodes('shade'); tr=N(nt,'BsdfTranslucent'); tr.inputs[0].default_value=(.9,.82,.70,1); b.inputs['Base Color'].default_value=(.82,.76,.66,1); b.inputs['Roughness'].default_value=1; ms=N(nt,'MixShader'); ms.inputs[0].default_value=.6; nt.links.new(b.outputs[0],ms.inputs[1]); nt.links.new(tr.outputs[0],ms.inputs[2]); nt.links.new(ms.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
cyl(B(lx,1.50,lz),.20,.27,SH,.165,96,'shade',False)
def light(kind,loc,e,col,group,size=.05,**k):
    l=bpy.data.lights.new(group,kind); l.energy=e; l.color=col; o=bpy.data.objects.new(group,l); o.location=loc; C.objects.link(o); o.lightgroup=group
    if kind=='AREA': l.shape='DISK'; l.size=size
    else: l.shadow_soft_size=size
    for a,v in k.items(): setattr(l,a,v)
    return o
light('POINT',B(lx,1.49,lz),30,WARM2,'lamp',.035)
# 推拉门：细黑框 + 玻璃，按识别出来的 4.61 m 门洞
x0,x1,zt=-5.59,-.98,4.2515; n=4; pw=(x1-x0)/n
for i in range(n):
    xc=x0+pw*(i+.5); zz=zt+(.03 if i%2 else -.03)
    for e in(-1,1): box(B(xc+e*(pw/2-.018),1.15,zz),(.036,.04,2.28),BLACK,.003)
    for y in(.03,2.27): box(B(xc,y,zz),(pw,.04,.05),BLACK,.003)
    box(B(xc,1.15,zz),(pw-.07,.006,2.2),GLASS,0)
# 窗帘
def curtain(xa,xb,amp,seed):
    nx,nz=420,40; bm=bmesh.new(); UV=bm.loops.layers.uv.new('UVMap'); cloth=2.6; V=[]; np_=11
    for j in range(nz+1):
        t=j/nz; y=.018+t*2.60; row=[]
        for i in range(nx+1):
            s=i/nx; ph_=s*np_*2*math.pi+.5*noise.noise(Vector((s*5,seed,0)))+ .55*noise.noise(Vector((s*4+seed,t*1.2,3)))*(1-t); a=amp*(.72+.28*(1-t))*(1+.25*noise.noise(Vector((s*9,t*1.5,seed)))); w=math.sin(ph_); w=math.copysign(abs(w)**.8,w)
            row.append(bm.verts.new(B(xa+(xb-xa)*s+.012*noise.noise(Vector((s*8,t*2,seed+4)))*(1-t),y,4.085+a*w)))
        V.append(row)
    for j in range(nz):
        for i in range(nx):
            f=bm.faces.new((V[j][i],V[j][i+1],V[j+1][i+1],V[j+1][i]))
            for lp,(a_,b_) in zip(f.loops,((i,j),(i+1,j),(i+1,j+1),(i,j+1))): lp[UV].uv=(a_/nx*cloth,b_/nz*2.6)
    mesh('curtain',bm,CURTAIN)
xl,xr=-3.2845-2.4545,-3.2845+2.4545
if CURT: curtain(xl,-3.27,.042,1); curtain(-3.30,xr,.042,2)
else: curtain(xl,xl+.46,.075,1); curtain(xr-.46,xr,.075,2)
# 沙发背后两幅画
for k,zz in enumerate((1.46,2.28)):
    box(B(-.428,1.50,zz),(.026,.62,.82),OAKH,.003); m,nt,b=nodes('art'); t=N(nt,'TexImage',image=bpy.data.images.load(f'{H0}/../photo/art{k+1}.jpg')); nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.85
    bm=bmesh.new(); uv=bm.loops.layers.uv.new('UVMap'); f=bm.faces.new([bm.verts.new(B(-.4425,1.5+v*.39,zz+u*.29)) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))])
    for lp,c in zip(f.loops,((1,0),(0,0),(0,1),(1,1))): lp[uv].uv=c
    mesh('art',bm,m,False)
# 入户门外侧封住，门缝不漏外面的光
ed=next(o for o in bpy.data.objects if '3a3430' in o.name); bpy.context.view_layer.update(); P_=[ed.matrix_world@Vector(c) for c in ed.bound_box]; lo=Vector([min(p[i] for p in P_) for i in range(3)]); hi=Vector([max(p[i] for p in P_) for i in range(3)]); c_=(lo+hi)/2; sz=hi-lo; th=0 if sz.x<sz.y else 1
off=Vector((0,0,0)); off[th]=math.copysign(.13,c_[th]); dim=[sz[0]+.5,sz[1]+.5,sz[2]+.3]; dim[th]=.04; box(c_+off,dim,plain('seal',(.05,.05,.05),.9),0,'seal'); print('DOOR',c_,sz,off)
# 卫生间门：关上
dm=paint('door',(.74,.71,.66)); box(B(-.95,1.045,-1.4505),(.775,.042,2.08),dm,.004); box(B(-.95,1.6,-1.425),(.56,.006,.80),dm,.003); box(B(-.95,.58,-1.425),(.56,.006,.80),dm,.003); cyl(B(-.65,1.0,-1.40),.011,.05,STEEL).rotation_euler=(math.pi/2,0,0); box(B(-.70,1.0,-1.372),(.12,.014,.014),STEEL,.005)
# 射灯
TRIM=plain('trim',(.85,.84,.82),.4); dl=emis('dl',WARM,60,off=(.6,.59,.57))
for x,zs,e in((-5.45,(.62,1.8725,3.12),48),(-2.55,(.9,2.85),30),(-.75,(.2,2.4),16)):
    for z in zs:
        cyl(B(x,2.794,z),.046,.012,TRIM); d=cyl(B(x,2.7865,z),.030,.003,dl); d.lightgroup='ceiling'
        o=light('SPOT',B(x,2.775,z),e,WARM,'ceiling',.018,spot_size=math.radians(74),spot_blend=.75)
light('AREA',B(-3.535,2.70,2.006),20,WARM,'ceiling',.42); light('AREA',B(.617,2.70,.183),24,WARM,'ceiling',.42); light('AREA',B(-4.092,1.6,-2.31),20,WARM,'ceiling',.3); light('AREA',B(1.13,2.70,2.5),18,WARM,'ceiling',.42)
# 电视发光：画面留给网页实时画，这里只出它照到房间里的光
box(B(-5.9155,1.15,1.8725),(.001,1.41,.80),emis('tvglow',(.42,.62,1),2.4),0,'tvglow').lightgroup='tv'
# 窗外
Wd=bpy.data.worlds.new('w'); S.world=Wd; Wd.use_nodes=True; nt=Wd.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); tc=N(nt,'TexCoord'); mp=N(nt,'Mapping'); mp.inputs['Rotation'].default_value=(0,0,math.radians(arg('sky',0.))); et=N(nt,'TexEnvironment',image=bpy.data.images.load(AS+'江景.hdr')); nt.links.new(tc.outputs['Generated'],mp.inputs[0]); nt.links.new(mp.outputs[0],et.inputs[0]); nt.links.new(et.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=arg('skyk',.5); Wd.lightgroup='sky'
# ---------- 渲染 ----------
S.render.engine='CYCLES'; P=bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type='METAL'; P.get_devices()
for d in P.devices: d.use=d.type=='METAL'
q=S.cycles; q.device='GPU'; q.samples=SPP; q.use_adaptive_sampling=True; q.adaptive_threshold=.02; q.use_denoising=True; q.denoiser='OPENIMAGEDENOISE'; q.max_bounces=10; q.diffuse_bounces=5; q.glossy_bounces=4; q.transparent_max_bounces=24; q.sample_clamp_indirect=4; q.caustics_reflective=q.caustics_refractive=False; q.blur_glossy=.5
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); C.objects.link(co); S.camera=co; co.location=B(*EYE); cam.clip_start=.02
S.render.resolution_x=WID
if VIEW=='pano':
    S.render.resolution_y=WID//2; cam.type='PANO'; cam.panorama_type='EQUIRECTANGULAR'; co.rotation_euler=(math.pi/2,0,math.pi/2)  # 画面中心朝 -x（电视墙）
else:
    S.render.resolution_y=int(WID*.625); d={'tv':(-1,-.10,-.06),'sofa':(-.35,-.22,-1),'window':(-.8,-.08,.62),'back':(1,-.05,-.25),'front':(1,-.16,-.42)}[VIEW]; co.rotation_euler=B(*d).to_track_quat('-Z','Y').to_euler(); cam.sensor_fit='VERTICAL'; cam.angle_y=math.radians(58)
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=arg('ev',.3)
for p in('use_pass_normal',): setattr(VL,p,True)
VL.cycles.denoising_store_passes=True
t=time.time()
if VIEW=='pano' or arg('exr',0):
    im=S.render.image_settings; im.media_type='MULTI_LAYER_IMAGE'; im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; S.render.filepath=f'{H0}/{OUT}.exr'
else: S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=92; S.render.filepath=f'{H0}/{OUT}.jpg'
bpy.ops.render.render(write_still=True); print('RENDER_SECONDS',round(time.time()-t,1))
