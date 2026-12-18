"""全屋照片级：在客厅场景上重做其余房间，存成 home.blend。blender -b --factory-startup -P home.py"""
import sys,os
H=os.path.dirname(os.path.abspath(__file__)); __file__=H+'/living.py'; src=open(__file__).read(); sys.argv=['x','--']; exec(src[:src.index("# 射灯\nTRIM")])
exec(src[src.index("# 射灯\nTRIM"):src.index("cam=bpy.data.cameras.new")])
from mathutils import Matrix
bpy.context.view_layer.update()
for g in('main','other'): VL.lightgroups.add(name=g)
ROOM={'living':[(-6.1,-.48,-.35,4.25),(-.35,-.48,4.35,.76),(-2.16,-1.45,-.35,-.48)],'kitchen':[(-4.33,-6.05,-2,-3.17)],'dining':[(-6.1,-5.63,-4.33,-3.17),(-6.1,-3.17,-2.08,-.48)],'bath':[(-2.08,-3.17,-.35,-1.45)],'bedB':[(-.35,-3.91,2.41,-.48)],'bedA':[(2.41,-3.91,5.46,-.48)],'bed':[(-.35,.76,2.62,4.25)],'mbath':[(4.35,-.48,6.1,2.65)],'mbed':[(2.62,.76,4.35,2.65),(2.62,2.65,6.1,6.05)],'balcony':[(-6.1,4.25,2.62,6.05)]}
def room_of(x,z):
    for k,R_ in ROOM.items():
        for a,b,c,d in R_:
            if a<=x<=c and b<=z<=d: return k
def ctr(o): P_=[o.matrix_world@Vector(c) for c in o.bound_box]; lo=Vector([min(p[i] for p in P_) for i in range(3)]); hi=Vector([max(p[i] for p in P_) for i in range(3)]); return lo,hi,(lo+hi)/2
# ---------- 新材质 ----------
def stone(name,base,vein,r=.22,sc=1.4,amt=.5):
    m,nt,b=nodes(name); L=nt.links; g=N(nt,'NewGeometry'); n1=N(nt,'TexNoise'); n1.inputs['Scale'].default_value=sc; n1.inputs['Detail'].default_value=6; n1.inputs['Distortion'].default_value=1.6; L.new(g.outputs['Position'],n1.inputs['Vector'])
    a=N(nt,'Math',operation='SUBTRACT'); a.inputs[1].default_value=.5; L.new(n1.outputs[0],a.inputs[0]); a2=N(nt,'Math',operation='ABSOLUTE'); L.new(a.outputs[0],a2.inputs[0]); mr=N(nt,'MapRange'); mr.inputs['From Max'].default_value=.035; mr.inputs['To Min'].default_value=amt; mr.inputs['To Max'].default_value=0; L.new(a2.outputs[0],mr.inputs[0])
    n2=N(nt,'TexNoise'); n2.inputs['Scale'].default_value=90; n2.inputs['Detail'].default_value=3; L.new(g.outputs['Position'],n2.inputs['Vector']); m1=N(nt,'Mix',data_type='RGBA'); m1.inputs[6].default_value=(*[v*.93 for v in base],1); m1.inputs[7].default_value=(*base,1); L.new(n2.outputs[0],m1.inputs[0])
    m2=N(nt,'Mix',data_type='RGBA'); L.new(mr.outputs[0],m2.inputs[0]); L.new(m1.outputs[2],m2.inputs[6]); m2.inputs[7].default_value=(*vein,1); L.new(m2.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=r; bv=N(nt,'Bevel',samples=4); bv.inputs[0].default_value=.003; L.new(bv.outputs[0],b.inputs['Normal']); return m
def tile(nt,c1,c2,grout,w,h,off=.5,r=.12,wob=.35,floor=False,gap=.0025):
    """墙地砖节点组：按世界坐标铺，自动区分朝向。返回 BSDF 输出"""
    L=nt.links; g=N(nt,'NewGeometry'); sp=N(nt,'SeparateXYZ'); L.new(g.outputs['Position'],sp.inputs[0]); cb=N(nt,'CombineXYZ')
    if floor: L.new(sp.outputs[0],cb.inputs[0]); L.new(sp.outputs[1],cb.inputs[1])
    else:
        sn=N(nt,'SeparateXYZ'); L.new(g.outputs['True Normal'],sn.inputs[0]); ab=N(nt,'Math',operation='ABSOLUTE'); L.new(sn.outputs[0],ab.inputs[0]); gt=N(nt,'Math',operation='GREATER_THAN'); gt.inputs[1].default_value=.5; L.new(ab.outputs[0],gt.inputs[0]); mx=N(nt,'Mix',data_type='FLOAT'); L.new(gt.outputs[0],mx.inputs[0]); L.new(sp.outputs[0],mx.inputs[2]); L.new(sp.outputs[1],mx.inputs[3]); L.new(mx.outputs[0],cb.inputs[0]); L.new(sp.outputs[2],cb.inputs[1])
    bk=N(nt,'TexBrick',offset=off,offset_frequency=2,squash=1); L.new(cb.outputs[0],bk.inputs['Vector']); bk.inputs['Color1'].default_value=(*c1,1); bk.inputs['Color2'].default_value=(*c2,1); bk.inputs['Mortar'].default_value=(*grout,1); bk.inputs['Scale'].default_value=1; bk.inputs['Mortar Size'].default_value=gap; bk.inputs['Mortar Smooth'].default_value=.3; bk.inputs['Brick Width'].default_value=w; bk.inputs['Row Height'].default_value=h
    b=N(nt,'BsdfPrincipled'); n=N(nt,'TexNoise'); n.inputs['Scale'].default_value=14; n.inputs['Detail'].default_value=3; L.new(g.outputs['Position'],n.inputs['Vector']); hs=N(nt,'HueSaturation'); vr=N(nt,'MapRange'); vr.inputs['To Min'].default_value=.86; vr.inputs['To Max'].default_value=1.12; L.new(n.outputs[0],vr.inputs[0]); L.new(vr.outputs[0],hs.inputs['Value']); L.new(bk.outputs['Color'],hs.inputs['Color']); L.new(hs.outputs[0],b.inputs['Base Color'])
    rr=N(nt,'MapRange'); rr.inputs['To Min'].default_value=r; rr.inputs['To Max'].default_value=.85; L.new(bk.outputs['Fac'],rr.inputs[0]); L.new(rr.outputs[0],b.inputs['Roughness'])
    b1=N(nt,'Bump',invert=True); b1.inputs['Strength'].default_value=.7; b1.inputs['Distance'].default_value=.0015; L.new(bk.outputs['Fac'],b1.inputs['Height']); n3=N(nt,'TexNoise'); n3.inputs['Scale'].default_value=9; L.new(g.outputs['Position'],n3.inputs['Vector']); b2=N(nt,'Bump'); b2.inputs['Strength'].default_value=wob; b2.inputs['Distance'].default_value=.004; L.new(n3.outputs[0],b2.inputs['Height']); L.new(b1.outputs[0],b2.inputs['Normal']); L.new(b2.outputs[0],b.inputs['Normal']); return b.outputs[0]
def tilemat(name,*a,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=N(nt,'OutputMaterial'); nt.links.new(tile(nt,*a,**k),o.inputs[0]); return m
TERR=bpy.data.materials.new('terrazzo'); TERR.use_nodes=True; nt=TERR.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); L=nt.links; g=N(nt,'NewGeometry'); col=None
for sc,th,cr in((42,.30,((.50,.22,.12),(.23,.26,.18),(.30,.29,.27),(.62,.48,.33))),(95,.24,((.36,.33,.30),(.55,.35,.22),(.20,.21,.20),(.66,.60,.52)))):
    v=N(nt,'TexVoronoi'); v.inputs['Scale'].default_value=sc; L.new(g.outputs['Position'],v.inputs['Vector']); lt=N(nt,'Math',operation='LESS_THAN'); lt.inputs[1].default_value=th; L.new(v.outputs['Distance'],lt.inputs[0]); sc_=N(nt,'SeparateColor'); L.new(v.outputs['Color'],sc_.inputs[0]); rp=N(nt,'ValToRGB'); rp.color_ramp.interpolation='CONSTANT'
    while len(rp.color_ramp.elements)<4: rp.color_ramp.elements.new(.5)
    for i,c in enumerate(cr): rp.color_ramp.elements[i].position=i/4; rp.color_ramp.elements[i].color=(*c,1)
    L.new(sc_.outputs[0],rp.inputs[0]); mx=N(nt,'Mix',data_type='RGBA'); L.new(lt.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(.70,.67,.61,1); L.new(rp.outputs[0],mx.inputs[7])
    if col: L.new(col,mx.inputs[6])
    col=mx.outputs[2]
L.new(col,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.22
QUARTZ=stone('quartz',(.78,.755,.71),(.42,.36,.30),sc=1.1,amt=.45); TRAV=stone('trav',(.60,.53,.44),(.42,.34,.26),r=.35,sc=2.2,amt=.5)
KFLOOR=tilemat('kfloor',(.56,.51,.44),(.60,.55,.48),(.36,.33,.29),.6,.6,off=0,r=.28,wob=.08,floor=True); MFLOOR=tilemat('mfloor',(.40,.365,.32),(.44,.40,.35),(.28,.26,.23),1.2,.6,r=.3,wob=.08,floor=True); DECK=tilemat('deck',(.36,.30,.24),(.42,.35,.28),(.12,.11,.10),.9,.14,r=.5,wob=.1,floor=True,gap=.004)
ZELL=tilemat('zellige',(.60,.62,.53),(.70,.70,.61),(.60,.57,.50),.10,.10,off=0,r=.07,wob=.75)
SAGE=paint('sage',(.335,.36,.27)); PUTTY=paint('putty',(.60,.545,.47)); CREAM=paint('creamc',(.74,.70,.63)); NAVY=paint('dusk',(.20,.25,.29))
for m in(SAGE,PUTTY,CREAM,NAVY): next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Roughness'].default_value=.42
CER=plain('ceramic',(.83,.82,.79),.06); LEATHER=plain('tan',(.33,.155,.075),.42); AMBER=plain('amber',(.20,.07,.02),.1); FROST=plain('frost',(.86,.9,.9),.55,0,Transmission_Weight=.92); MIRROR=plain('mirror',(.92,.92,.92),.01,1); GLOSSB=plain('glossblack',(.01,.01,.012),.06); SOIL=plain('soil',(.04,.03,.02),1)
fab=lambda n,c,f='rough_linen',s=.25,d=.0016: boxmat(n,f,s,tint=c,sat=0,val=2.1 if f=='rough_linen' else 1.15,rough=(.88,1),bump=.6,dist=d,coord='obj',sheen=.3)
LIN_W=fab('linw',(.80,.775,.72)); LIN_O=fab('lino',(.62,.55,.45)); LIN_B=fab('linb',(.24,.31,.36)); LIN_G=fab('ling',(.36,.39,.29)); LIN_P=fab('linp',(.60,.36,.26)); LIN_S=fab('lins',(.50,.45,.385)); LIN_K=fab('link',(.16,.155,.15))
# ---------- 清掉旧家具 ----------
KEEP=('D_',)
for o in list(bpy.data.objects):
    if o.type!='MESH' or '#' not in o.name: continue
    n=o.name; lo,hi,c=ctr(o); rm=room_of(c.x,-c.y)
    if n.startswith('F_') and not n.startswith('F_plant'): bpy.data.objects.remove(o); continue
    if rm=='kitchen' and not n.startswith('D_') and not any(t in n for t in('e9e5de','ShapeGeometry','f6f3ee','9fc0d6')): bpy.data.objects.remove(o); continue
    if 'f6f3ee' in n:   # 踢脚线：贴砖的房间不要
        if room_of(c.x+.0,-c.y) in('bath','mbath','kitchen'): bpy.data.objects.remove(o); continue
    if n.startswith('ShapeGeometry') and c.z<1:
        for k,m in(('kitchen',KFLOOR),('bath',TERR),('mbath',MFLOOR),('balcony',DECK)):
            if rm==k and (hi.x-lo.x)<(8.9 if k=='balcony' else 2.6): setm(o,m)
# 卫生间墙面：墙体外推 3 cm 落在哪个房间，就贴哪种砖
nt=WALL.node_tree; L=nt.links; out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); cur=out.inputs[0].links[0].from_socket; g=N(nt,'NewGeometry'); ad=N(nt,'VectorMath',operation='MULTIPLY_ADD'); L.new(g.outputs['True Normal'],ad.inputs[0]); ad.inputs[1].default_value=(.03,)*3; L.new(g.outputs['Position'],ad.inputs[2]); sp=N(nt,'SeparateXYZ'); L.new(ad.outputs[0],sp.inputs[0])
def inrect(a,b,c,d):
    last=None
    for sk,op,v in((0,'GREATER_THAN',a),(0,'LESS_THAN',c),(1,'GREATER_THAN',-d),(1,'LESS_THAN',-b)):
        q=N(nt,'Math',operation=op); L.new(sp.outputs[sk],q.inputs[0]); q.inputs[1].default_value=v
        if last: mu=N(nt,'Math',operation='MULTIPLY'); L.new(last,mu.inputs[0]); L.new(q.outputs[0],mu.inputs[1]); last=mu.outputs[0]
        else: last=q.outputs[0]
    return last
for rc,t in(((-2.17,-3.15,-.38,-1.47),tile(nt,(.66,.62,.55),(.72,.68,.61),(.52,.48,.42),.075,.15,off=0,r=.1,wob=.6)),((4.38,-.45,6.08,2.62),tile(nt,(.57,.52,.45),(.61,.56,.49),(.46,.42,.37),.6,1.2,off=0,r=.25,wob=.1))):
    ms=N(nt,'MixShader'); L.new(inrect(*rc),ms.inputs[0]); L.new(cur,ms.inputs[1]); L.new(t,ms.inputs[2]); cur=ms.outputs[0]
L.new(cur,out.inputs[0])
# ---------- 通用构件 ----------
def bb(x0,y0,z0,x1,y1,z1,mat,r=.003,name='box'): return box(B((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(abs(x1-x0),abs(z1-z0),abs(y1-y0)),mat,r,name)
def emb(x0,y0,z0,x1,y1,z1,s,col=WARM): o=bb(x0,y0,z0,x1,y1,z1,emis('led',col,s,off=(.6,.58,.54)),0,'led'); o.lightgroup='ceiling'; return o
def lathe(c,prof,mat,seg=64):
    bm=bmesh.new(); R=[[bm.verts.new((r*math.cos(2*math.pi*k/seg),r*math.sin(2*math.pi*k/seg),h)) for k in range(seg)] for r,h in prof]
    for a,b_ in zip(R,R[1:]):
        for k in range(seg): q=(k+1)%seg; bm.faces.new((a[k],a[q],b_[q],b_[k]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); o=mesh('lathe',bm,mat); o.location=c; return o
def loft(secs,mat,seg=56,cap=True):
    """secs: (高, 中心x, 中心z, 半长x, 半宽z, 方圆度)"""
    bm=bmesh.new(); R=[]
    for y,cx,cz,a,b_,e in secs:
        r=[]
        for k in range(seg): t=2*math.pi*k/seg; ct,st=math.cos(t),math.sin(t); r.append(bm.verts.new(B(cx+a*math.copysign(abs(ct)**(2/e),ct),y,cz+b_*math.copysign(abs(st)**(2/e),st))))
        R.append(r)
    for p,q_ in zip(R,R[1:]):
        for k in range(seg): j=(k+1)%seg; bm.faces.new((p[k],p[j],q_[j],q_[k]))
    if cap: bm.faces.new(R[0]); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return mesh('loft',bm,mat)
def rrug(x0,z0,x1,z1,mat,r=.08):
    bm=bmesh.new(); pts=[]; cx,cz,a,b_=(x0+x1)/2,(z0+z1)/2,(x1-x0)/2,(z1-z0)/2
    for u,v,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for k in range(9): t=math.radians(a0+k*11.25); pts.append((u*(a-r)+r*math.cos(t),v*(b_-r)+r*math.sin(t)))
    top=[bm.verts.new((x,y,.015)) for x,y in pts]; bot=[bm.verts.new((x*1.002,y*1.002,.0)) for x,y in pts]; bm.faces.new(top)
    for k in range(len(pts)): j=(k+1)%len(pts); bm.faces.new((bot[k],bot[j],top[j],top[k]))
    o=mesh('rug',bm,mat,False); o.location=B(cx,.001,cz); return o
def drape2(c0,c1,tr=.12):
    m=CURTAIN.copy(); mx=next(n for n in m.node_tree.nodes if n.type=='MIX'); mx.inputs[6].default_value=(*c0,1); mx.inputs[7].default_value=(*c1,1); return m
CO,CC=bpy.data.collections.new('curtain_open'),bpy.data.collections.new('curtain_closed'); C.children.link(CO); C.children.link(CC)
def mv(o,col): [c.objects.unlink(o) for c in o.users_collection]; col.objects.link(o)
def curt(xa,xb,z0,amp,seed,mat,folds,cloth,y0=.018,col=None):
    nx,nz=max(160,int(folds*38)),36; bm=bmesh.new(); UV=bm.loops.layers.uv.new('UVMap'); V=[]
    for j in range(nz+1):
        t=j/nz; y=y0+t*(2.60-y0); row=[]
        for i in range(nx+1):
            s=i/nx; p=s*folds*2*math.pi+.5*noise.noise(Vector((s*5,seed,0)))+.55*noise.noise(Vector((s*4+seed,t*1.2,3)))*(1-t); a=amp*(.72+.28*(1-t))*(1+.25*noise.noise(Vector((s*9,t*1.5,seed)))); w=math.sin(p); w=math.copysign(abs(w)**.8,w); row.append(bm.verts.new(B(xa+(xb-xa)*s+.012*noise.noise(Vector((s*8,t*2,seed+4)))*(1-t),y,z0+a*w)))
        V.append(row)
    for j in range(nz):
        for i in range(nx):
            f=bm.faces.new((V[j][i],V[j][i+1],V[j+1][i+1],V[j+1][i]))
            for lp,(a_,b_) in zip(f.loops,((i,j),(i+1,j),(i+1,j+1),(i,j+1))): lp[UV].uv=(a_/nx*cloth,b_/nz*2.6)
    mv(mesh('curtain',bm,mat),col)
def curtains(xc,z,w,seed,mat):
    a,b_=xc-w/2,xc+w/2; curt(a,xc+.01,z,.04,seed,mat,w*2.2,w*1.1,col=CC); curt(xc-.01,b_,z,.04,seed+1,mat,w*2.2,w*1.1,col=CC); k=.13*w+.06; curt(a,a+k,z,.062,seed,mat,w*2.6,w*1.1,col=CO); curt(b_-k,b_,z,.062,seed+1,mat,w*2.6,w*1.1,col=CO)
for o in [o for o in bpy.data.objects if o.name.startswith('curtain')]: mv(o,CO)
xl,xr=-5.739,-.83
curt(xl,-3.27,4.085,.042,1,CURTAIN,11,2.6,col=CC); curt(-3.30,xr,4.085,.042,2,CURTAIN,11,2.6,col=CC)
curtains(1.162,4.085,2.122,11,drape2((.36,.38,.385),(.46,.48,.48))); curtains(1.03,-3.69,2.11,21,drape2((.58,.53,.45),(.70,.65,.57))); curtains(3.938,-3.69,2.554,31,drape2((.36,.375,.29),(.45,.46,.37))); curtains(4.255,5.83,2.406,41,drape2((.50,.40,.32),(.61,.50,.41)))
# 窗框、窗台
for o in [o for o in bpy.data.objects if '9fc0d6' in o.name]:
    lo,hi,c=ctr(o); s=hi-lo
    if s.z<1.2 or s.z>1.6: continue
    ax=0 if s.x>s.y else 1; w=s[ax]; f=.055; d=.07
    def fr(u,v,su,sv,m=BLACK,dd=d,off=0):
        p=c.copy(); p[ax]+=u; p.z+=v; p[1-ax]+=off; sz=[0,0,sv]; sz[ax]=su; sz[1-ax]=dd; box(p,sz,m,.004,'frame')
    for e in(-1,1): fr(e*(w/2-f/2),0,f,s.z); fr(0,e*(s.z/2-f/2),w,f)
    fr(-w*.17,0,.05,s.z-.02); rm=room_of(c.x,-c.y); inn=None
    for e in(-1,1):
        p=c.copy(); p[1-ax]+=e*.3
        if room_of(p.x,-p.y): inn=e; rm=room_of(p.x,-p.y)
    if inn: fr(0,-s.z/2-.012,w+.06,.025,QUARTZ,.20,inn*.09)
    if rm in('bath','mbath'): setm(o,FROST)
# 门套
for x0,z0,x1,z1 in((-1.33,-1.45,-.55,-1.45),):
    pass
DOORS=[('x',2.07-.0,-.48,1.271,2.067),('x',3.85-.0,-.48,2.811,3.596),('z',4.35,0,1.571,2.368),('x',0,.76,3.194,3.979),('x',0,.76,1.598,2.395)]
def casing(ax,k,a,b_):
    for e,u in((-1,a-.03),(1,b_+.03)):
        for sd in(-1,1):
            if ax=='x': bb(u-.03,0,k+sd*.068-.008,u+.03,2.13,k+sd*.068+.008,SKIRT,.002,'casing')
            else: bb(k+sd*.068-.008,0,u-.03,k+sd*.068+.008,2.13,u+.03,SKIRT,.002,'casing')
    for sd in(-1,1):
        if ax=='x': bb(a-.06,2.10,k+sd*.068-.008,b_+.06,2.16,k+sd*.068+.008,SKIRT,.002,'casing')
        else: bb(k+sd*.068-.008,2.10,a-.06,k+sd*.068+.008,2.16,b_+.06,SKIRT,.002,'casing')
# ---------- 床 ----------
def sim(o,cols,frames=80,mass=.3,bend=.5,press=0):
    for q_ in cols: q_.modifiers.new('c','COLLISION'); q_.collision.thickness_outer=.006; q_.collision.cloth_friction=45
    cl=o.modifiers.new('cl','CLOTH'); q=cl.settings; q.quality=8; q.mass=mass; q.tension_stiffness=q.compression_stiffness=12; q.shear_stiffness=6; q.bending_stiffness=bend; q.air_damping=2; cs=cl.collision_settings; cs.use_self_collision=True; cs.self_distance_min=.004; cs.distance_min=.005; cs.collision_quality=3; S.frame_end=frames; cl.point_cache.frame_end=frames
    for f in range(1,frames+1): S.frame_set(f)
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me
    for p in me.polygons: p.use_smooth=True
    for q_ in cols: q_.modifiers.clear()
    S.frame_set(1)
def sheet(c,sx_,sy_,nx,ny,mat,wr=.006,rz=0):
    bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=nx,y_segments=ny,size=.5); bmesh.ops.scale(bm,vec=(sx_,sy_,1),verts=bm.verts); se=random.random()*50
    for v in bm.verts: v.co.z+=wr*noise.noise(v.co*5+Vector((se,0,0)))
    o=mesh('cloth',bm,mat); o.location=c; o.rotation_euler=(0,0,rz); return o
def bed(xh,zc,hd,W,Len,frame,duvet,sheetm,acc,thr,seed,chan=True):
    """xh 床头墙面 x；hd=1 床头朝东墙，-1 朝西墙"""
    U=lambda u,y,v: B(xh-hd*u,y,zc+v)
    n=max(4,round((W+.2)/.22))
    for i in range(n):
        cw_=(W+.2)/n
        if chan: cushion(U(.065,.70,-(W+.2)/2+cw_*(i+.5)),(.11,cw_-.002,.90),frame,.012,.03,pipe=False,n=14,seed=seed+i,wr=.002)
    if not chan:
        bb(min(xh,xh-hd*.05),.2,zc-W/2-.15,max(xh,xh-hd*.05),1.12,zc+W/2+.15,OAK,.006,'headp')
        for e in(-1,1): cushion(U(.11,.80,e*W/4),(.12,W/2-.03,.50),frame,.03,.04,pipe=True,n=18,seed=seed+e)
    ba=cushion(U(.12+Len/2,.21,0),(Len+.04,W+.07,.22),frame,.004,.03,pipe=False,n=16,seed=seed+9,wr=.002)
    for a in(.3,Len-.08):
        for e in(-1,1): cyl(U(.12+a,.05,e*(W/2-.12)),.022,.10,BLACK,.016)
    ma=cushion(U(.12+Len/2,.44,0),(Len,W,.25),sheetm,.015,.06,pipe=False,n=22,seed=seed+10,wr=.004)
    dl_=Len*.74; du=sheet(U(.12+Len-dl_/2+.16,.72,0),dl_+.36,W+.72,84,84,duvet,.02); sim(du,[ba,ma],80,.35,.9)
    so=du.modifiers.new('s','SOLIDIFY'); so.thickness=.032; so.offset=1; tx=bpy.data.textures.new('cl','CLOUDS'); tx.noise_scale=.22; dp=du.modifiers.new('d','DISPLACE'); dp.texture=tx; dp.strength=.028; dp.mid_level=.35; dp.texture_coords='GLOBAL'; sb=du.modifiers.new('b','SUBSURF'); sb.levels=sb.render_levels=1
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(du.evaluated_get(bpy.context.evaluated_depsgraph_get())); du.modifiers.clear(); du.data=me
    for p in me.polygons: p.use_smooth=True
    cushion(U(.12+Len-dl_-.02,.607,0),(.34,W+.05,.07),sheetm,.018,.03,pipe=False,n=24,seed=seed+12,wr=.012)   # 被头翻折
    rz=-90 if hd>0 else 90
    for e in(-1,1):
        for k,(u,y,lean,m) in enumerate(((.25,.80,66,sheetm),(.40,.765,56,acc))):
            if W<1.4 and e==1: continue
            p=pillow(U(u,y,0 if W<1.4 else e*W*.245),.50 if k==0 else .46,.20,m,(math.radians(lean),0,math.radians(rz+(e*4 if k else e*-2))),seed+e+k*3); p.scale=(1.42 if k==0 else 1.2,1,1)
    if thr:
        t=sheet(U(.12+Len-.34,.82,.04),.52,W+.62,26,76,thr,.004,math.radians(3)); sim(t,[du,ba],70,.3,.4); so=t.modifiers.new('s','SOLIDIFY'); so.thickness=.008; sb=t.modifiers.new('b','SUBSURF'); sb.levels=sb.render_levels=1
def wardrobe(x0,z0,x1,z1,face,mat,n,H_=2.12,han=BLACK):
    """face: +1 门朝 +x, -1 门朝 -x"""
    d=.02; xf=x1 if face>0 else x0
    bb(x0,.0,z0,x1-(d if face>0 else 0),H_,z1,mat,.002,'ward') if face>0 else bb(x0+d,0,z0,x1,H_,z1,mat,.002,'ward')
    bb(xf-face*.05,0,z0+.01,xf-face*.015,.07,z1-.01,BLACK,0,'toe'); w=(z1-z0)/n
    for i in range(n):
        a=z0+w*i+.0018; b_=a+w-.0036; bb(min(xf-face*d,xf),.072,a,max(xf-face*d,xf),H_-.004,b_,mat,.0025,'door'); s=b_-.045 if i%2==0 else a+.045; bb(min(xf,xf+face*.022),.85,s-.006,max(xf,xf+face*.022),1.25,s+.006,han,.003,'handle')
def nstand(x0,z0,x1,z1,face,mat,lamp=True,h=.48):
    bb(x0,.12,z0,x1,h,z1,mat,.006,'ns'); xf=x1 if face>0 else x0
    for k in(0,1): y0=.135+k*(h-.15)/2; bb(min(xf,xf+face*.016),y0,z0+.012,max(xf,xf+face*.016),y0+(h-.15)/2-.006,z1-.012,mat,.003,'dr'); cyl(B(xf+face*.026,y0+.08,(z0+z1)/2),.011,.02,BLACK).rotation_euler=(0,math.pi/2,0)
    for a in(x0+.04,x1-.04):
        for b_ in(z0+.04,z1-.04): cyl(B(a,.06,b_),.013,.12,BLACK,.009)
    cx,cz=(x0+x1)/2,(z0+z1)/2
    if lamp:
        ph('ceramic_vase_04',B(cx,h,cz+.04),.5,.62); cyl(B(cx,h+.225,cz+.04),.006,.06,BLACK); cyl(B(cx,.80,cz+.04),.145,.19,SH,.105,72,'shade',False); l=light('POINT',B(cx,.79,cz+.04),7,WARM2,'lamp',.03); book(B(cx+face*.07,h+.012,cz-.13),(.12,.17,.02),(.25,.28,.22),.3)
    else: ph('potted_plant_04',B(cx,h,cz+.07),.4,.75); book(B(cx,h+.013,cz-.10),(.14,.20,.022),(.55,.50,.42),.2)
def art(x,y,z,w,h,face,ax,img_,fm=None):
    fm=fm or OAKH; m,nt,b=nodes('art'); t=N(nt,'TexImage',image=bpy.data.images.load(img_,check_existing=True)); nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.85
    bm=bmesh.new(); uv=bm.loops.layers.uv.new('UVMap')
    if ax=='x': bb(min(x,x+face*.026),y-h/2-.02,z-w/2-.02,max(x,x+face*.026),y+h/2+.02,z+w/2+.02,fm,.003,'frame'); P_=[B(x+face*.0275,y+v*h/2,z-face*u*w/2) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]
    else: bb(x-w/2-.02,y-h/2-.02,min(z,z+face*.026),x+w/2+.02,y+h/2+.02,max(z,z+face*.026),fm,.003,'frame'); P_=[B(x+face*u*w/2,y+v*h/2,z+face*.0275) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]
    f=bm.faces.new([bm.verts.new(p) for p in P_])
    for lp,c in zip(f.loops,((0,0),(1,0),(1,1),(0,1))): lp[uv].uv=c
    mesh('art',bm,m,False)
for o in list(bpy.data.objects):   # 旧挂画在卧室的换掉
    if o.type=='MESH' and ('8a6a48' in o.name or ('PlaneGeometry' in o.name and 'ffffff' in o.name)):
        lo,hi,c=ctr(o); rm=room_of(c.x,-c.y)
        if rm and rm.startswith(('bed','mbed')): bpy.data.objects.remove(o)
AR=H+'/../photo/'
# 卧室 B：北向，陶土色
rrug(.25,-2.75,2.15,-1.0,boxmat('rugB','curly_teddy_natural',.42,tint=(.86,.80,.72),sat=.5,val=1.0,rough=(.95,1),bump=1,dist=.012)); bed(2.35,-2.83,1,1.80,2.02,LIN_P,LIN_W,LIN_W,LIN_O,LIN_P,100); nstand(1.93,-1.74,2.33,-1.32,-1,OAKH,False)
art(2.35,1.62,-2.83,1.0,.70,-1,'x',AR+'art3.jpg')
# 卧室 A：橄榄绿
rrug(3.3,-2.5,5.2,-.95,boxmat('rugA','curly_teddy_natural',.42,tint=(.78,.76,.66),sat=.5,val=.95,rough=(.95,1),bump=1,dist=.012)); bed(5.34,-2.83,1,1.80,2.02,LIN_G,LIN_W,LIN_W,LIN_G,LIN_S,200); nstand(4.92,-1.76,5.33,-1.34,-1,OAKH); _b=set(bpy.data.objects); wardrobe(0,0,.58,1.16,1,PUTTY,3); _M=Matrix.Translation(B(3.72,0,-.50))@Matrix.Rotation(math.pi/2,4,'Z'); [setattr(o,'matrix_world',_M@o.matrix_world) for o in set(bpy.data.objects)-_b]; art(5.34,1.62,-2.83,1.0,.70,-1,'x',AR+'art4.jpg')
# 次卧：1.2 米床，灰蓝
rrug(.55,2.3,2.2,3.9,boxmat('rugC','curly_teddy_natural',.42,tint=(.72,.74,.74),sat=.2,val=.95,rough=(.95,1),bump=1,dist=.012)); bed(2.56,3.02,1,1.20,2.0,LIN_B,LIN_W,LIN_W,LIN_B,LIN_O,300,False); nstand(2.14,1.90,2.55,2.32,-1,OAKH,False); wardrobe(-.28,.86,.34,2.06,1,OAKH,3); art(2.56,1.62,3.02,.8,.56,-1,'x',AR+'art5.jpg')
# 主卧：暖棕，木格栅床头
for i in range(58): z=3.16+i*.048; bb(2.682,.07,z,2.700,2.72,z+.032,OAK,.002,'slat')
bb(2.680,.07,3.14,2.684,2.72,5.95,BLACK,0,'slatb'); rrug(2.9,3.2,5.1,5.2,boxmat('rugM','curly_teddy_natural',.42,tint=(.84,.76,.66),sat=.6,val=.95,rough=(.95,1),bump=1,dist=.014)); bed(2.705,4.92,-1,1.80,2.04,LIN_O,LIN_W,LIN_W,LIN_S,LIN_P,400); nstand(2.71,3.45,3.11,3.89,1,OAKH); wardrobe(2.69,.90,3.17,2.58,1,OAKH,4); nstand(5.52,3.65,5.96,4.95,-1,OAKH,False,h=.78); ph('potted_plant_01',B(5.65,0,2.98),.9,.82); cushion(B(4.95+.0,.23,2.95),(.85,.42,.14),LIN_S,.02,.05,seed=77); bb(4.54,.10,2.76,5.36,.16,3.14,OAKH,.004)
for a in(4.58,5.32):
    for b_ in(2.80,3.10): cyl(B(a,.05,b_),.014,.10,BLACK)
# ---------- 餐厅 ----------
def dchair(x,z,f):
    """f=+1 面朝 +x"""
    P=lambda u,y,v:B(x+f*u,y,z+v)
    for e in(-1,1): tube([P(.19,0,e*.205),P(.175,.43,e*.195)],.0135,OAKH); tube([P(-.235,0,e*.205),P(-.195,.43,e*.195),P(-.225,.79,e*.20)],.0135,OAKH); tube([P(.178,.40,e*.195),P(-.197,.40,e*.195)],.011,OAKH)
    tube([P(.178,.40,-.195),P(.178,.40,.195)],.011,OAKH); tube([P(-.197,.40,-.195),P(-.197,.40,.195)],.011,OAKH); cushion(P(-.005,.45,0),(.43,.45,.055),LEATHER,.010,.022,pipe=False,n=14,seed=int(x*9+z*7),wr=.002)
    bm=bmesh.new(); nn=20; V=[[bm.verts.new(P(-.225-.055*(1-t*t)+dx-.015*(yy-.66),yy,t*.225)) for t in [(-1+2*i/nn) for i in range(nn+1)]] for dx,yy in((.009,.655),(.009,.815),(-.009,.815),(-.009,.655))]
    for a in range(4):
        for i in range(nn): bm.faces.new((V[a][i],V[a][i+1],V[(a+1)%4][i+1],V[(a+1)%4][i]))
    bm.faces.new([V[a][0] for a in range(4)]); bm.faces.new([V[a][nn] for a in range(4)]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=mesh('back',bm,OAKH,False)
tx0,tz0=-4.09,-2.31
box(B(tx0,.735,tz0),(.92,1.84,.032),OAKH,.015,'ttop'); box(B(tx0,.69,tz0),(.70,1.5,.06),OAKH,.004)
for a in(-1,1):
    for b_ in(-1,1): cyl(B(tx0+a*.36,.36,tz0+b_*.78),.020,.72,OAKH,.032)
for z in(-2.88,-2.31,-1.74): dchair(tx0-.62,z,1); dchair(tx0+.62,z,-1)
ph('ceramic_vase_01',B(tx0+.02,.751,tz0-.12),.3,.72); ph('wooden_bowl_01',B(tx0-.04,.751,tz0+.42),.9,.8)
for k in range(7):   # 干枝
    a=k*.9; h=.42+.10*random.random(); r_=.10+.10*random.random(); p0=Vector((tx0+.02,0,tz0-.12)); pts=[B(p0.x+math.cos(a)*r_*t*t,.95+h*t,p0.z+math.sin(a)*r_*t*t+.012*math.sin(t*9+k)) for t in [i/8 for i in range(9)]]; tube(pts,.0016,OAKH)
    for i in range(3,9):
        for s_ in range(3): v=pts[i]+Vector((random.uniform(-.02,.02),random.uniform(-.02,.02),random.uniform(-.015,.015))); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=random.uniform(.005,.009)); q=mesh('bud',bm,LIN_S); q.location=v
SHOE=(-5.97,-4.95,-5.64,-3.55); bb(SHOE[0],.12,SHOE[1],SHOE[2]-.02,.92,SHOE[3],SAGE,.003); bb(SHOE[0],.92,SHOE[1]-.01,SHOE[2]+.01,.945,SHOE[3]+.01,OAKH,.003)
for i in range(4): a=SHOE[1]+i*.35+.002; bb(SHOE[2]-.02,.123,a,SHOE[2],.917,a+.346,SAGE,.0025); cyl(B(SHOE[2]+.012,.56,a+(.31 if i%2==0 else .036)),.011,.024,BLACK).rotation_euler=(0,math.pi/2,0)
bb(SHOE[0]+.02,0,SHOE[1]+.03,SHOE[2]-.06,.12,SHOE[3]-.03,BLACK,0); ph('potted_plant_02',B(-5.80,.945,-3.80),.8,.42); bb(-5.90,.945,-4.75,-5.72,.965,-4.50,LEATHER,.006)
o=cyl(B(-5.972,1.62,-4.40),.38,.016,OAKH,seg=96); o.rotation_euler=(0,math.pi/2,0); o=cyl(B(-5.962,1.62,-4.40),.365,.004,MIRROR,seg=96); o.rotation_euler=(0,math.pi/2,0)
ed=next(o for o in bpy.data.objects if '3a3430' in o.name); lo,hi,c=ctr(ed); setm(ed,OAKH)
for y in(.35,.75,1.15,1.55,1.95): bb(lo.x+.02,y,-lo.y+.0005,hi.x-.02,y+.004,-lo.y+.0015,BLACK,0)
# ---------- 厨房 ----------
F=lambda *a,**k: bb(*a,**k)
XE,ZN,XW,ZS=-2.122,-5.928,-4.272,-3.232; CT=.90
bb(XE-.60,.10,ZN,XE,CT-.04,ZS-.62,SAGE,.002); bb(XW,.10,ZN,XE-.60,CT-.04,ZN+.60,SAGE,.002); bb(XE-.55,0,ZN,XE,.10,ZS-.62,BLACK,0); bb(XW,0,ZN,XE-.55,.10,ZN+.55,BLACK,0)
bb(XE-.635,CT-.04,ZN,XE,CT,ZS-.62,QUARTZ,.003); bb(XW,CT-.04,ZN,XE-.635,CT,ZN+.635,QUARTZ,.003)
zz=[ZN+.645+i*((ZS-.62)-(ZN+.645))/3 for i in range(4)]
for a,b_ in zip(zz,zz[1:]):
    bb(XE-.62,.105,a+.002,XE-.60,CT-.075,b_-.002,SAGE,.0025); bb(XE-.612,CT-.072,a,XE-.60,CT-.042,b_,BLACK,0)
xx=[XW,XW+.465,XW+1.065,XE-.645]
for i,(a,b_) in enumerate(zip(xx,xx[1:])):
    if i==1: bb(a+.002,.17,ZN+.60,b_-.002,.765,ZN+.622,GLOSSB,.003); bb(a+.002,.768,ZN+.60,b_-.002,CT-.045,ZN+.622,STEEL,.002); tube([B(a+.06,.725,ZN+.655),B(b_-.06,.725,ZN+.655)],.008,STEEL); bb(a+.002,.105,ZN+.60,b_-.002,.165,ZN+.62,SAGE,.002)
    else: bb(a+.002,.105,ZN+.60,b_-.002,CT-.075,ZN+.62,SAGE,.0025); bb(a,CT-.072,ZN+.60,b_,CT-.042,ZN+.612,BLACK,0)
hx=(xx[1]+xx[2])/2; bb(hx-.36,CT,ZN+.08,hx+.36,CT+.006,ZN+.54,GLOSSB,.002)
RING=plain('ring',(.10,.10,.11),.3)
for dx,dz,r_ in((-.18,.20,.085),(-.18,.41,.07),(.16,.30,.11)): cyl(B(hx+dx,CT+.0065,ZN+dz),r_,.0012,RING,seg=72); cyl(B(hx+dx,CT+.0068,ZN+dz),r_-.004,.0012,GLOSSB,seg=72)
# 吊柜、油烟机、台下灯
bb(XW,1.50,ZN,XE,2.36,ZN+.33,OAKH,.002); ux=[XW,XW+.465,XW+1.065,XE-.55,XE]
for a,b_ in zip(ux,ux[1:]): bb(a+.0018,1.485,ZN+.33,b_-.0018,2.358,ZN+.35,OAKH,.002)
bb(hx-.30,1.462,ZN+.04,hx+.30,1.499,ZN+.345,STEEL,.003); emb(XW+.03,1.490,ZN+.27,hx-.32,1.498,ZN+.285,14); emb(hx+.32,1.490,ZN+.27,XE-.03,1.498,ZN+.285,14)
bb(XW,CT,ZN,XE,1.50,ZN+.009,ZELL,0); bb(XE-.009,CT,ZN,XE,1.02,ZS-.62,ZELL,0)
# 水槽和龙头
sz=-4.88; SINK=plain('sink',(.33,.33,.33),.32,1); bb(XE-.50,CT-.001,sz-.33,XE-.12,CT+.002,sz+.33,SINK,.001); bb(XE-.485,CT+.0005,sz-.315,XE-.135,CT+.003,sz+.315,plain('sinkin',(.045,.045,.048),.35,.6),.001)
tube([B(XE-.075,CT,sz),B(XE-.075,CT+.30,sz)]+[B(XE-.075-.09*(1-math.cos(t)),CT+.30+.09*math.sin(t),sz) for t in [i*math.pi/10 for i in range(1,11)]]+[B(XE-.255,CT+.22,sz)],.0115,BLACK); cyl(B(XE-.075,CT+.02,sz),.021,.04,BLACK); tube([B(XE-.075,CT+.07,sz),B(XE-.075,CT+.09,sz+.07)],.006,BLACK)
# 冰箱高柜
bb(XE-.62,.0,ZS-.60,XE,2.12,ZS,CREAM,.002); bb(XE-.645,.08,ZS-.598,XE-.62,.80,ZS-.002,CREAM,.003); bb(XE-.645,.805,ZS-.598,XE-.62,2.115,ZS-.002,CREAM,.003); tube([B(XE-.67,.86,ZS-.55),B(XE-.67,1.35,ZS-.55)],.008,BLACK); tube([B(XE-.67,.45,ZS-.55),B(XE-.67,.75,ZS-.55)],.008,BLACK)
# 台面摆件
for i,(w,h,dz) in enumerate(((.28,.40,0),(.22,.30,.03))): o=box(B(XW+.20+i*.07,CT+h/2,ZN+.06+dz),(w,.018,h),OAKH if i else OAK,.008); o.rotation_euler=(math.radians(-9),0,0)
ph('ceramic_vase_04',B(XE-.20,CT,ZN+.26),0,.75); ph('wooden_bowl_01',B(XE-.34,CT,-4.22),.3,.85); ph('potted_plant_04',B(XE-.06-.09,CT,-5.45),.3,.95)
for i,r_ in enumerate((.045,.04)): cyl(B(XW+.10,CT+.07-i*.01,ZN+.28+i*.11),r_,.14-i*.02,CER); cyl(B(XW+.10,CT+.148-i*.02,ZN+.28+i*.11),r_+.002,.016,OAKH)
for k in range(4): bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=20,radius=.037); o=mesh('lemon',bm,plain('lemon',(.78,.50,.05),.4)); o.location=B(XE-.34+.04*math.cos(k*1.6),CT+.062+.02*(k==3),-4.22+.045*math.sin(k*1.6)); o.scale=(1.2,1,1)
# ---------- 卫浴 ----------
def toilet(xw,z,f):
    """挂墙马桶；xw 假墙面，f=-1 朝 -x"""
    X=lambda u: xw+f*u
    loft([(.10,X(.17),z,.15,.10,2.4),(.16,X(.22),z,.21,.135,2.3),(.26,X(.265),z,.258,.170,2.3),(.36,X(.272),z,.268,.182,2.4),(.395,X(.272),z,.270,.184,2.5)],CER); loft([(.397,X(.277),z,.270,.184,2.5),(.402,X(.277),z,.274,.187,2.5),(.414,X(.277),z,.274,.187,2.5),(.420,X(.277),z,.268,.181,2.5)],CER); loft([(.422,X(.277),z,.270,.184,2.5),(.426,X(.277),z,.274,.187,2.5),(.440,X(.277),z,.270,.184,2.5),(.446,X(.277),z,.250,.165,2.5)],CER)
    bb(min(X(0),X(.012)),.95,z-.12,max(X(0),X(.012)),1.10,z+.12,BLACK,.004); 
    for e in(-1,1): bb(min(X(.012),X(.016)),.965,z+e*.055-.048,max(X(.012),X(.016)),1.085,z+e*.055+.048,BLACK,.003)
def basin(c,a=.23,b_=.17):
    prof=[(.0,.012),(.55,.014),(.82,.05),(.96,.115),(1.0,.12),(1.02,.118),(1.0,.10),(.90,.04),(.70,.0),(0,.0)]; o=lathe(c,[(max(r,.001),h) for r,h in prof],CER); o.scale=(a,b_,1); return o
def towel(x,y,z,w,h,ax,mat):
    bm=bmesh.new(); n_=40; m_=40; V=[]
    for j in range(m_+1):
        t=j/m_; row=[]
        for i in range(n_+1):
            s=i/n_-.5; side=1 if t<.5 else -1; d=abs(t-.5)*2; yy=y-d*h*(1 if side>0 else .82); off=side*(.012+.004*math.sin(s*16)*d); p=(x+s*w,yy,z+off) if ax=='x' else (x+off,yy,z+s*w); row.append(bm.verts.new(B(*p)))
        V.append(row)
    for j in range(m_):
        for i in range(n_): bm.faces.new((V[j][i],V[j][i+1],V[j+1][i+1],V[j+1][i]))
    o=mesh('towel',bm,mat); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.007; so.offset=0
TOW=fab('towel',(1.0,.95,.86),'curly_teddy_natural',.16,.003); TOWR=fab('towelr',(.62,.33,.20),'curly_teddy_natural',.16,.003)
def vanity(ax,a0,a1,w0,dep,f,ny=1):
    """ax='z'：柜子沿 z 展开贴 x=w0 墙；ax='x'：沿 x 展开贴 z=w0 墙。f 朝向"""
    P=lambda a,d,y:(w0+f*d,y,a) if ax=='z' else (a,y,w0+f*d)
    def bx(a,b_,d0,d1,y0,y1,m,r=.003): p,q=P(a,d0,y0),P(b_,d1,y1); return bb(min(p[0],q[0]),y0,min(p[2],q[2]),max(p[0],q[0]),y1,max(p[2],q[2]),m,r)
    bx(a0,a1,0,dep-.02,.40,.80,OAKH); k=int((a1-a0)/.026)
    for i in range(k): u=a0+(i+.5)*(a1-a0)/k; bx(u-.0105,u+.0105,dep-.02,dep-.004,.40,.80,OAKH,.004)
    bx(a0-.005,a1+.005,0,dep+.005,.80,.83,TRAV); cs=[(a0+a1)/2] if ny==1 else [a0+(a1-a0)*.27,a0+(a1-a0)*.73]
    for u in cs:
        p=P(u,dep*.52,.83); o=basin(B(*p),.17 if ax=='z' else .23,.23 if ax=='z' else .17)
        p0,p1,p2=P(u,.0,1.06),P(u,.16,1.06),P(u,.175,1.035); tube([B(*p0),B(*p1),B(*p2)],.010,BLACK); q=P(u+.11,.02,1.06); cy=cyl(B(*q),.020,.04,BLACK); cy.rotation_euler=(0,math.pi/2,0) if ax=='z' else (math.pi/2,0,0)
    # 镜子 + 背光
    bx(a0+.06,a1-.06,.025,.035,1.22,2.04,MIRROR,.004); bx(a0+.05,a1-.05,.012,.024,1.21,2.05,BLACK,.003)
    for (u0,u1,y0,y1) in((a0+.08,a1-.08,1.195,1.207),(a0+.08,a1-.08,2.053,2.065),(a0+.033,a0+.045,1.25,2.01),(a1-.045,a1-.033,1.25,2.01)): p,q=P(u0,.006,y0),P(u1,.016,y1); emb(min(p[0],q[0]),y0,min(p[2],q[2]),max(p[0],q[0]),y1,max(p[2],q[2]),9)
    for i,(h,r_) in enumerate(((.15,.027),(.12,.024))): p=P(a1-.07-i*.07,dep*.25,.83+h/2); cyl(B(*p),r_,h,AMBER); p=P(a1-.07-i*.07,dep*.25,.83+h+.018); cyl(B(*p),.009,.036,BLACK)
    bx(a0+.08,a0+.34,.10,dep-.12,.44,.40,OAKH) if 0 else None
# 客卫
vanity('z',-2.62,-1.68,-2.07,.46,1); bb(-.56,0,-3.10,-.412,1.16,-2.42,TRAV,.003); toilet(-.56,-2.78,-1); ph('ceramic_vase_01',B(-.485,1.16,-2.58),0,.42); ph('potted_plant_04',B(-.49,1.16,-2.96),0,.75)
tube([B(-.43,1.25,-2.30),B(-.43,1.25,-1.72)],.008,BLACK); towel(-.43,1.262,-2.0,.40,.50,'z',TOWR); rrug(-1.50,-2.5,-.98,-1.75,TOW,.03)
# 主卫
vanity('x',4.46,5.94,-.415,.50,1,2); bb(5.80,0,.62,5.978,1.10,1.52,TRAV,.003) ; toilet(5.80,1.07,-1); ph('potted_plant_04',B(5.89,1.10,.78),0,.85)
SG=glass('shower',(.95,.98,.97)); bb(5.12,.0,1.706,5.978,2.10,1.714,SG,0); bb(5.12,2.10,1.700,5.978,2.12,1.720,BLACK,.002); bb(5.112,0,1.700,5.124,2.12,1.720,BLACK,.002)
tube([B(5.975,2.12,2.15),B(5.62,2.12,2.15)],.010,BLACK); cyl(B(5.60,2.105,2.15),.125,.012,BLACK,seg=72); tube([B(5.95,1.05,2.15),B(5.95,2.12,2.15)],.009,BLACK); bb(5.925,1.02,2.00,5.978,1.07,2.30,BLACK,.006); tube([B(5.93,1.55,2.33),B(5.88,1.62,2.33)],.012,BLACK); bb(5.30,.0005,2.555,5.90,.003,2.585,BLACK,0)
tube([B(4.42,1.25,.35),B(4.42,1.25,1.10)],.008,BLACK); towel(4.42,1.262,.72,.50,.62,'z',TOW); rrug(4.75,.15,5.60,.65,TOW,.04); ph('potted_plant_02',B(4.62,0,-.02+.35),.3,.5) if 0 else None
# ---------- 阳台 ----------
for o in [o for o in bpy.data.objects if o.name.startswith('F_plant')]: bpy.data.objects.remove(o)
ph('potted_plant_01',B(-5.62,0,4.75),2.0,1.0); ph('potted_plant_02',B(1.9,0,5.45),.5,1.2); ph('potted_plant_01',B(1.2,0,5.62),1.1,.78); ph('potted_plant_02',B(.72,0,5.70),2.2,.7)
bb(-2.9,.14,5.25,-1.5,.20,5.85,OAKH,.004); 
for a in(-2.84,-1.56):
    for b_ in(5.31,5.79): cyl(B(a,.07,b_),.016,.14,BLACK)
cushion(B(-2.2,.28,5.55),(1.38,.58,.15),LIN_S,.018,.05,seed=501); pillow(B(-2.70,.50,5.62),.44,.16,LIN_P,(math.radians(72),0,math.radians(62)),502); pillow(B(-1.75,.50,5.64),.44,.16,LIN_G,(math.radians(72),0,math.radians(-62)),503)
cyl(B(-1.15,.42,5.5),.20,.022,OAKH); cyl(B(-1.15,.21,5.5),.012,.41,BLACK); cyl(B(-1.15,.008,5.5),.13,.016,BLACK); ph('ceramic_vase_04',B(-1.19,.431,5.46),.2,.5); book(B(-1.10,.444,5.58),(.12,.17,.02),(.50,.17,.09),.5)
for d in DOORS: casing(*[d[0],d[1] if d[0]=='z' else d[2],d[3],d[4]])
# ---------- 灯：每间主灯补光 ----------
for k,x,z,e in(('kitchen',-3.16,-4.4,20),('bath',-1.22,-2.31,9),('bedB',1.03,-2.31,20),('bedA',3.94,-2.19,20),('mbath',5.22,1.7,13),('mbed',4.36,3.45,22),('balcony',-1.74,4.86,10)): light('AREA',B(x,2.695,z),e,WARM,'ceiling',.42)
# 记录每盏灯属于哪个房间，渲染时再分组
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.lightgroup in('ceiling','strip','lamp','tv'):
        c=ctr(o)[2] if o.type=='MESH' else o.matrix_world.translation; o['rm']=room_of(c.x,-c.y) or '-'; o['kd']=('under' if o['rm']=='kitchen' else 'mirror') if o.name.startswith('led') else o.lightgroup
    elif o.type=='MESH' and any(m and m.name.startswith('lamp_disc') for m in o.data.materials): c=ctr(o)[2]; o['rm']=room_of(c.x,-c.y) or '-'; o['kd']='ceiling'; o.lightgroup='ceiling'
print('LIGHTS',sorted({(o['rm'],o['kd']) for o in bpy.data.objects if 'rm' in o}))
bpy.ops.wm.save_as_mainfile(filepath=H+'/home.blend',compress=False); print('SAVED')
