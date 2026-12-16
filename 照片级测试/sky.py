"""把外滩夜景改成高层江景：地平线以上用原片，以下做江面倒影。blender -b --factory-startup -P sky.py"""
import OpenImageIO as o,numpy as np
i=o.ImageBuf('素材/shanghai_bund/shanghai_bund_4k.hdr'); a=np.array(i.get_pixels(o.FLOAT))[:,:,:3]; H,W,_=a.shape
el=90-(np.arange(H)+.5)/H*180; out=np.zeros_like(a); cut=-2.6; sh=4.2   # 整体下移，人群和地面切掉
row=lambda e:np.clip((90-e)/180*H-.5,0,H-1).astype(int)
up=el>=cut; out[up]=a[row(el[up]+sh)]
rng=np.random.default_rng(3); dn=np.where(~up)[0]
for r in dn:
    d=cut-el[r]; e=cut+d*.55+sh; src=a[row(np.array([min(e,60)]))[0]]; k=3+int(d*2.5); ker=np.ones(k)/k
    s=np.stack([np.convolve(np.r_[src[-k:,c],src[:,c],src[:k,c]],ker,'same')[k:-k] for c in range(3)],1); s=np.roll(s,int(rng.normal(0,1.5+d*.25)),0); f=.42*np.exp(-d/16)*(1+.35*rng.normal()); out[r]=np.minimum(s,30)*max(f,.02)+np.array([.004,.006,.012])
out=np.minimum(out,60)
# 背江一侧是打黄光的老楼，压暗并去掉大部分饱和度，别染黄北向房间
x=(np.arange(W)+.5)/W; w=np.clip((np.minimum((x-.80)%1,(.34-x)%1))/.04,0,1)*(((x>.80)|(x<.34)))
g=out.mean(2,keepdims=True); yl=np.clip((np.minimum(out[:,:,0],out[:,:,1])-out[:,:,2])/(out.max(2)+1e-4)*2.2,0,1)[...,None]
tint=g*np.array([1.12,1.0,.80]); w=w[None,:,None]; out=out*(1-w)+w*(out*(1-yl)+yl*(tint*.8+out*.2)*.28); out=np.roll(out,int((.84-.62)*W),1);
# 楼上的招牌字抹掉
k=61; ker=np.ones(k)/k
for a0,a1,e0,e1 in((.322,.378,12.4,15.2),(.258,.286,31.6,35.4)):
    u0,u1=int(a0*W),int(a1*W); r0,r1=int((90-e1)/180*H),int((90-e0)/180*H); pt=np.minimum(out[r0:r1,u0:u1],np.median(out[r0:r1,u0:u1],axis=(0,1))*1.6)
    bl=np.stack([np.stack([np.convolve(np.pad(l,k//2,'edge'),ker,'valid') for l in pt[:,:,c]]) for c in range(3)],2); m=np.clip(np.minimum(np.arange(r1-r0),np.arange(r1-r0)[::-1])/5,0,1)[:,None,None]*np.clip(np.minimum(np.arange(u1-u0),np.arange(u1-u0)[::-1])/14,0,1)[None,:,None]; out[r0:r1,u0:u1]=out[r0:r1,u0:u1]*(1-m)+bl*m
b=o.ImageBuf(out.astype('float32').copy()); b.write('素材/江景.hdr')
p=np.clip((out*1.2)**(1/2.2),0,1)[700:1500:2,::2]; o.ImageBuf((p*255).astype('uint8').copy()).write('/private/tmp/claude-501/s/590476444914/scratchpad/h.jpg'); print('HD ok')
