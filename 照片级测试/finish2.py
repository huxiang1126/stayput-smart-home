"""把各站位的图层信息合成 photo/info.json。python3 finish2.py"""
import json,os,glob
h=os.path.dirname(os.path.abspath(__file__)); sp=json.load(open(h+'/spots.json')); sets={os.path.basename(f)[5:-5]:json.load(open(f)) for f in sorted(glob.glob(h+'/sets_*.json'))}
spots={k:v for k,v in sp.items() if k+'0' in sets and (not v['cur'] or k+'1' in sets)}
json.dump({'spots':spots,'sets':sets},open(h+'/../photo/info.json','w'),ensure_ascii=False); P=h+'/../photo'
print(list(spots),{k:len(v) for k,v in sets.items()},sum(os.path.getsize(f) for f in glob.glob(P+'/??_*_*.jpg')+glob.glob(P+'/??_sky.jpg'))//2**20,'MB',sum(os.path.getsize(f) for f in glob.glob(P+'/m/??_*_*.jpg')+glob.glob(P+'/m/??_sky.jpg'))//2**20,'MB')
