import csv,io,json,re,sys
src,dst=sys.argv[1],sys.argv[2]
t=open(src,'rb').read()
try: t=t.decode('utf-8-sig')
except UnicodeDecodeError: t=t.decode('cp949')
rows=list(csv.DictReader(io.StringIO(t)))
SIDO={'서울':'서울','부산':'부산','제주':'제주','강원':'강원','경기':'경기','인천':'인천','대구':'대구','대전':'대전','광주':'광주','경상북':'경북','경북':'경북','경상남':'경남','경남':'경남','전북':'전북','전라북':'전북','전남':'전남','전라남':'전남','충청북':'충북','충북':'충북','충청남':'충남','충남':'충남','울산':'울산','세종':'세종'}
GJ={'동구','서구','남구','북구','광산구'}
def region(addr):
    p=addr.split()
    if not p: return None,addr
    h=p[0]
    if h.startswith('전남광주'):
        r='광주' if len(p)>1 and p[1] in GJ else '전남'
        return r,' '.join(p[1:])
    for k,v in SIDO.items():
        if h.startswith(k): return v,' '.join(p[1:])
    return None,addr
SPM=[('bung',r'붕어|잉어|향어'),('urk',r'우럭|조피볼락'),('gwang',r'광어|넙치'),('gam',r'감성돔'),('cham',r'참돔'),('bol',r'볼락'),('dodari',r'도다리|가자미'),('bing',r'송어|빙어'),('bass',r'배스'),('sso',r'쏘가리'),('jjuk',r'주꾸미|쭈꾸미'),('gap',r'갑오징어'),('godung',r'고등어'),('munuh',r'문어'),('galchi',r'갈치'),('bang',r'방어'),('daegu',r'대구'),('mui',r'무늬오징어'),('jogi',r'조기')]
SEAW=r'우럭|광어|돔|볼락|도다리|농어|해면|해수|점성어|숭어|노래미|쥐노래미|고등어|전어|가자미|갈치|주꾸미|오징어'
out=[];seen=set()
for x in rows:
    n=(x['낚시터명'] or '').strip()
    addr=(x['소재지도로명주소'] or x['소재지지번주소'] or '').strip()
    if not n or not addr: continue
    r,a=region(addr)
    if not r: continue
    key=(n,r)
    if key in seen: continue
    seen.add(key)
    ty=x['낚시터유형'].strip(); sp=x['주요어종'].strip()
    sea= ty=='바다' or (ty=='기타' and re.search(SEAW,sp))
    t='바다' if sea else '강'
    keys=[k for k,rx in SPM if re.search(rx,sp)]
    if not sea: keys=[k for k in keys if k in('bung','bing','bass','sso')] or keys
    a=re.sub(r'\s*\(.*?\)\s*$','',a)[:60]
    tel=(x['낚시터전화번호'] or '').strip()
    if not re.search(r'\d{2,4}-?\d{3,4}-?\d{4}',tel): tel=''
    fee=re.sub(r'\s+',' ',(x['이용요금'] or '').strip())[:60]
    indoor=1 if ('실내' in n or '카페' in n or '실내' in x['수상시설물유형']) else 0
    try: lat=round(float(x['WGS84위도']),5);lon=round(float(x['WGS84경도']),5)
    except: lat=lon=0
    if not(33<lat<39 and 124<lon<132): lat=lon=0
    spr=re.sub(r'\s+',' ',sp)[:40]
    out.append([n[:40],r,t,a,','.join(keys),fee,tel,spr,indoor,lat,lon])
out.sort(key=lambda o:(o[1],o[0]))
json.dump(out,open(dst,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
import collections
print(len(out),collections.Counter(o[1] for o in out).most_common(),collections.Counter(o[2] for o in out),'nokeys',sum(1 for o in out if not o[4]))
