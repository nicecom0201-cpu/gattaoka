# 사진이 없는 낚시 장소에 '주변 관광지 사진'(한국관광공사)을 연결해요
import json,math,re,sys
REG=["서울","부산","제주","강원","경기","인천","대구","대전","광주","경북","경남","전북","전남","충북","충남","울산","세종"]
TIMG="https://tong.visitkorea.or.kr/cms/resource/"
base=sys.argv[1]
T={r:[t for t in json.load(open(f'{base}/data/t{i}.json')) if t[6] and t[5] and t[1] in (0,1)] for i,r in enumerate(REG)}
def hv(a1,o1,a2,o2):
    R=6371;r=math.radians;d=math.sin(r(a2-a1)/2)**2+math.cos(r(a1))*math.cos(r(a2))*math.sin(r(o2-o1)/2)**2;return 2*R*math.asin(math.sqrt(d))
def url(t): return t[6] if t[6].startswith('https://') else TIMG+t[6]
stat={'name':0,'near':0,'none':0}
for fn in sys.argv[2:]:
    a=json.load(open(fn))
    for s in a:
        s[:]=s[:12]+[None]*(12-len(s[:12]))
        lat,lon,r=s[9],s[10],s[1];pick=None
        cand=T.get(r,[])
        m=re.search(r'\((.+?)\)',s[0]);area=m.group(1) if m else (s[3].split('·')[-1].strip() if '·' in s[3] else '')
        toks=[x.replace(' 부근','').strip() for x in re.split(r'[·,]',area) if x.strip()]
        toks=[x for x in toks if re.search(r'도$|섬$',x) and len(x)>=2]
        if toks:
            best=None
            for t in cand:
                if any(k in t[0] for k in toks):
                    d=hv(lat,lon,t[5],t[4]) if lat else 0
                    if d<=15 and (best is None or d<best[0]): best=(d,t)
            if best: pick=best[1];stat['name']+=1
        if not pick and lat:
            c=[(hv(lat,lon,t[5],t[4]),t) for t in cand]
            c=[x for x in c if x[0]<=3]
            if c: pick=min(c,key=lambda x:x[0])[1];stat['near']+=1
        if not pick: stat['none']+=1
        s.extend([url(pick),pick[0][:30]] if pick else ['',''])
    json.dump(a,open(fn,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print(stat)
