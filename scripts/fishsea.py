import csv,io,json,re,sys,collections
from pyproj import Transformer
TR=Transformer.from_crs(5179,4326,always_xy=True)
def rd(p):
    b=open(p,'rb').read()
    try: t=b.decode('utf-8-sig')
    except UnicodeDecodeError: t=b.decode('cp949')
    return list(csv.DictReader(io.StringIO(t)))
SIDO={'서울':'서울','부산':'부산','제주':'제주','강원':'강원','경기':'경기','인천':'인천','대구':'대구','대전':'대전','광주':'광주','경상북':'경북','경북':'경북','경상남':'경남','경남':'경남','전북':'전북','전라북':'전북','전남':'전남','전라남':'전남','충청북':'충북','충북':'충북','충청남':'충남','충남':'충남','울산':'울산','세종':'세종'}
def region(addr):
    p=addr.split()
    if not p: return None,''
    for k,v in SIDO.items():
        if p[0].startswith(k): return v,' '.join(p[1:])
    return None,addr
SPM=[('urk',r'우럭|조피볼락'),('gwang',r'광어|넙치'),('gam',r'감성돔'),('cham',r'참돔'),('bol',r'볼락'),('dodari',r'도다리|가자미'),('jjuk',r'주꾸미|쭈꾸미'),('gap',r'갑오징어'),('godung',r'고등어'),('munuh',r'문어'),('galchi',r'갈치'),('bang',r'방어'),('daegu',r'대구'),('mui',r'무늬오징어'),('jogi',r'백조기|보구치')]
def pt(s):
    m=re.search(r'POINT\s*\(([\d.]+)\s+([\d.]+)\)',s or '')
    if not m: return 0,0
    lon,lat=TR.transform(float(m.group(1)),float(m.group(2)))
    if not(33<lat<39 and 124<lon<132): return 0,0
    return round(lat,5),round(lon,5)
def species(txt):
    names=[re.sub(r'\s+','',n) for n in re.findall(r'▶\s*([^-▶]+?)\s*-',txt or '')]
    names=[n.split('/')[0] for n in names if n]
    seen=[];[seen.append(n) for n in names if n not in seen]
    return seen
BIG=('진도','거제','남해','강화','안면','완도','돌산','영흥','대부','신지','고금','압해','지도','임자','증도','자은','암태','팔금','안좌','하의','신의')
def island(area):
    a=area.replace(' 부근','').strip()
    if a.startswith(BIG) and not re.match(r'^(진도|거제도|남해도)\s*$','x'): 
        if not re.search(r'·',a): return False
    return bool(re.search(r'(도|군도|열도|섬)(·|$)',a))
out=[];names=collections.Counter()
def uniq(n):
    names[n]+=1
    return n if names[n]==1 else f'{n} {names[n]}'
def info(depth,bottom,tide):
    parts=[]
    if depth: parts.append(f'수심 {depth}m')
    if tide: parts.append(f'물때 {tide}')
    if bottom: parts.append(f'바닥 {bottom}')
    return ' · '.join(parts)[:70]
rock,boat,fac=sys.argv[1:4]
for x in rd(rock):
    r,a=region(x['행정구역명']);lat,lon=pt(x['공간정보'])
    if not r or not lat: continue
    area=x['포인트지역명'].strip();pn=x['포인트명'].strip()
    sp=species(x['낚시방법대상내용']);spr='·'.join(sp[:6])
    keys=[k for k,rx in SPM if re.search(rx,' '.join(sp))]
    n=uniq(f'{pn} ({area})'[:40])
    out.append([n,r,'섬' if island(area) else '바다',(a+' · '+area)[:50],','.join(keys),info(x['수심범위내용'],x['주원료내용'],x['조수물때내용']),'',spr,0,lat,lon,'갯바위'])
for x in rd(boat):
    r,a=region(x['행정구역명']);lat,lon=pt(x['공간정보'])
    if not r or not lat: continue
    area=x['포인트명1'].strip();pn=x['포인트명2'].strip()
    sp=species(x['낚시방법대상내용']);spr='·'.join(sp[:6])
    keys=[k for k,rx in SPM if re.search(rx,' '.join(sp))]
    n=uniq(pn[:40])
    out.append([n,r,'바다',(a+' 앞바다 · '+area)[:50],','.join(keys),info(x['수심범위내용'],x['주원료내용'],x['조수물때내용']),'',spr,0,lat,lon,'선상'])
for x in rd(fac):
    r,a=region(x['시설지번주소'] or '');lat,lon=pt(x['공간정보'])
    n=(x['바다낚시터명'] or '').strip()
    if not r or not n: continue
    spt=x['주요어종목록'] or ''
    sp=[s for s in re.split(r'[,·/\s]+',spt) if s]
    keys=[k for k,rx in SPM if re.search(rx,spt)]
    out.append([uniq(n[:40]),r,'바다',a[:50],','.join(keys),'','', '·'.join(sp[:6]),0,lat,lon,'바다낚시터'])
json.dump(out,open(sys.argv[4],'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
C=collections.Counter
print(len(out),C(o[11] for o in out),C(o[2] for o in out),C(o[1] for o in out).most_common())
