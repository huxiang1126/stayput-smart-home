cd "$(dirname "$0")"
while pgrep -f "sh all2.sh" >/dev/null; do sleep 20; done
rm -f sets_C0.json; sh all2.sh C0 >> all2.log 2>&1
python3 - <<'P'
import json,glob,os
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
P='../photo/'; j=json.load(open(P+'info.json')); keep={f'{s}_{g}.jpg' for s,L in j['sets'].items() for g in L}
for d,q in ((P,86),(P+'m/',84)):
    for f in sorted(glob.glob(d+'??_*.jpg')):
        n=os.path.basename(f)
        if n not in keep: os.remove(f); continue
        if n[:2] in('C1','A0'): im=Image.open(f); im.load(); im.save(f,quality=q,subsampling=2)
print('KEPT',len(keep),'files', sum(os.path.getsize(f) for f in glob.glob(P+'??_*.jpg'))//2**20,'MB', sum(os.path.getsize(f) for f in glob.glob(P+'m/??_*.jpg'))//2**20,'MB')
P
python3 finish2.py; echo AFTER_DONE
