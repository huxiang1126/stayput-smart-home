"""江景.hdr → 网页实时画面用的窗外夜景 photo/city.jpg"""
import OpenImageIO as o,numpy as np
a=np.array(o.ImageBuf('素材/江景.hdr').get_pixels(o.FLOAT))[:,:,:3]; H=a.shape[0]
a=a[int(H*(90-45)/180):int(H*(90+45)/180)]*.5*3.2; a=a/(1+a); a=np.clip(a,0,1)**(1/2.2)*255; b=o.ImageBuf(np.ascontiguousarray(a.astype('u1'))); b=o.ImageBufAlgo.resize(b,roi=o.ROI(0,4096,0,1024,0,1,0,3)); b.specmod().attribute('Compression','jpeg:85'); b.write('../photo/city.jpg'); print('HD ok')
