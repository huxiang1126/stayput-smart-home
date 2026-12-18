import OpenImageIO as o,numpy as np,json,math
R='/Volumes/HX/家装/产品/智能家居演示/photo/'; I=json.load(open(R+'info.json'))
def ld(n): a=np.array(o.ImageBuf(R+n+'.jpg').get_pixels(o.FLOAT))[:,:,:3]; v=np.minimum(a**2.2,.985); return v/(1-v)
def shot(S,w,look,pitch,out,W=1920,H=1200,f=62):
    P=sum(ld(f'{S}_{g}')*I[S][g]['s']*k for g,k in w.items()); m=sum(I[S][g]['m']*k for g,k in w.items()); e=.24*(m/.2)**-.62/.2*.62*max(1,.015/m)**.42
    y,x=np.mgrid[0:H,0:W]; t=math.tan(math.radians(f/2)); X=(x+.5-W/2)/(H/2)*t; Y=-(y+.5-H/2)/(H/2)*t; p=math.radians(pitch); Yc=Y*math.cos(p)+math.sin(p); F=math.cos(p)-Y*math.sin(p); a=math.atan2(look[1],look[0]); dx=F*math.cos(a)-X*math.sin(a); dz=F*math.sin(a)+X*math.cos(a); n=np.sqrt(dx**2+dz**2+Yc**2)
    u=(.5+np.arctan2(-dz,-dx)/(2*np.pi))%1; v=.5-np.arcsin(Yc/n)/np.pi; h,wd,_=P.shape; px=u*wd-.5; py=np.clip(v*h-.5,0,h-1.001); x0=np.floor(px).astype(int); y0=py.astype(int); fx=(px-x0)[...,None]; fy=(py-y0)[...,None]; g=lambda i,j:P[np.minimum(j,h-1),i%wd]
    c=(g(x0,y0)*(1-fx)+g(x0+1,y0)*fx)*(1-fy)+(g(x0,y0+1)*(1-fx)+g(x0+1,y0+1)*fx)*fy; c=c*e*1.5; c=(c*(2.51*c*.6+.03))/(c*(2.43*c*.6+.59)+.14) if False else c/(1+c)*1.18
    c=np.clip(c,0,1)**(1/2.2); c=np.clip(c+(c-.5)*.12,0,1); b=o.ImageBuf(np.ascontiguousarray((c*255).astype('u1'))); b.specmod().attribute('Compression','jpeg:92'); b.write(out); print('HD',out)
D='/Volumes/HX/家装/产品/智能家居演示/预览_'
shot('A0',dict(ceiling=1,strip=1,sky=1,lamp=1),(-4.95,-.45),-6,D+'1_回家.jpg')
shot('B0',dict(ceiling=1,strip=1,sky=1,lamp=1),(2.65,-1.0),-9,D+'2_沙发.jpg')
shot('A0',dict(strip=1,sky=1,lamp=1,ceiling=.0),(-.8,.75),-4,D+'3_夜景.jpg')
