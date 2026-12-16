"""all.log → photo/info.json；另存手机用的半尺寸图层。python3 finish.py"""
import re,json,os,glob
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
h=os.path.dirname(os.path.abspath(__file__)); P=h+'/../photo'; os.makedirs(P+'/m',exist_ok=True); info={}; cur={}
for l in open(h+'/all.log').readlines():
    m=re.match(r'GROUP (\w+) ([\d.e-]+) \d+ KB ([\d.e-]+)',l)
    if m: cur[m[1]]={'s':float(m[2]),'m':round(float(m[3]),5)}
    m=re.match(r'SCALES \S*/(\w\d) ',l)
    if m: info[m[1]]=cur; cur={}
json.dump(info,open(P+'/info.json','w'))
for f in glob.glob(P+'/[AB][01]_*.jpg'):
    Image.open(f).resize((3072,1536),Image.LANCZOS).save(P+'/m/'+os.path.basename(f),quality=86)
print({k:list(v) for k,v in info.items()}, sum(os.path.getsize(f) for f in glob.glob(P+'/*.jpg'))//2**20,'MB', sum(os.path.getsize(f) for f in glob.glob(P+'/m/*.jpg'))//2**20,'MB')
