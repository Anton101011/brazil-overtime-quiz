import sys; sys.stdout.reconfigure(encoding="utf-8")
import json,math,re,io,unicodedata,openpyxl,collections
DL='C:/Users/dongxu.ma/Downloads/'
OUT=DL+'2137910611232387073网点信息导出20261229105614.xlsx'
HE=DL+'Horas extras regionais_novembro v2.xlsx'
LG=DL+'REGRAS DE PONTO POR SINDICATO LG(1).xlsx'
def s(v): return '' if v is None else str(v).strip()
def norm(x): return unicodedata.normalize('NFKD',s(x)).encode('ascii','ignore').decode().upper().strip()

# ---------- state outlines (lon/lat, simplified) ----------
def dp(pts,eps):
  if len(pts)<3: return pts
  a,b=pts[0],pts[-1];mx,ix=0,0
  for i in range(1,len(pts)-1):
    p=pts[i];dx,dy=b[0]-a[0],b[1]-a[1];n=math.hypot(dx,dy) or 1e-9
    dd=abs(dy*p[0]-dx*p[1]+b[0]*a[1]-b[1]*a[0])/n
    if dd>mx: mx,ix=dd,i
  if mx>eps: return dp(pts[:ix+1],eps)[:-1]+dp(pts[ix:],eps)
  return [a,b]
def area(r): return abs(sum(r[i][0]*r[i-1][1]-r[i-1][0]*r[i][1] for i in range(len(r))))/2
geo={}
for f in json.load(open('geo/br.geojson',encoding='utf-8'))['features']:
  uf=f['properties']['sigla'];g=f['geometry']
  polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
  rings=[[c[:2] for c in p[0]] for p in polys];big=max(area(r) for r in rings);out=[]
  for r in rings:
    if area(r)<.02 and area(r)<big: continue
    k=max(range(len(r)),key=lambda i:(r[i][0]-r[0][0])**2+(r[i][1]-r[0][1])**2)
    q=dp(r[:k+1],.03)[:-1]+dp(r[k:],.03)
    out.append([[round(y,2),round(x,2)] for x,y in q])
  geo[uf]=out

# ---------- union rules (same parsing as v2) ----------
wb=openpyxl.load_workbook(LG,data_only=True)
def he(v):
  t=s(v)
  try: return {'r':float(t)}
  except: pass
  if re.search(r'AT[ÉE]\s*2H\s*50%.*AP[ÓO]S\s*100%',t,re.I|re.S): return {'r':.5,'daily':2,'r2':1}
  m=re.search(r'50%.*?(\d+)\s*h(oras)?\s*mens',t,re.I) or re.search(r'50%\s*\(at[ée]\s*(\d+)h/m',t,re.I)
  if m: return {'r':.5,'monthly':int(m.group(1)),'r2':1 if '100%' in t else .75}
  return {'r':.5}
na=lambda v:'' if s(v)=='N/A' else s(v)
prof=[]
for r in [r for r in wb['REGRAS UNIFICADAS'].iter_rows(values_only=True) if any(c is not None for c in r)][1:]:
  ben=s(r[16]);ar=None
  m=re.search(r'mais de ([\d:H]+) horas extras.*?R\$\s*([\d.,]+)',ben,re.I|re.S)
  if m and len(re.findall(r'R\$',ben))==1:
    h,_,mi=m.group(1).upper().replace('H',':').partition(':');ar=[int(h)+(int(mi)/60 if mi else 0),float(m.group(2).replace('.','').replace(',','.').rstrip('.'))]
  bh=na(r[11])
  prof.append({'uf':s(r[0]),'unions':[x.strip() for x in s(r[2]).split('\n') if x.strip()],'name':s(r[5]),'office':'OFFICE' in s(r[5]).upper(),
    'punch':4 if s(r[6]).startswith('4') else 2,'he':he(r[7]),'hed':float(s(r[9]) or 1),'not':float(s(r[10]) or .2),'bh':bh,'bhLim':na(r[12]),
    'months':re.sub(r'\s*/\s*',' / ',na(r[14])),'drv':na(r[15]),'orig':'\n\n'.join(x for x in [ben,na(r[15]),na(r[17]),na(r[18]),na(r[19]),'' if re.fullmatch(r'[\d.]+',s(r[7])) else s(r[7])] if x),
    'split':'50% DAS HORAS' in bh.upper(),'ar':ar})
city=collections.defaultdict(set)
for r in wb.worksheets[0].iter_rows(min_row=2,values_only=True):
  if r[0] and not s(r[7]): city[norm(r[1])+'|'+norm(r[0])].add(s(r[3]))

# ---------- outlets ----------
REG=['SPS','SPE','MN','SR','RJ','GP','PR','CE','BA']
ws=openpyxl.load_workbook(OUT,data_only=True).worksheets[0]
it=ws.iter_rows(values_only=True);H=list(next(it));ix={h:i for i,h in enumerate(H)}
rows=list(it);g=lambda r,k:s(r[ix[k]])
def region(r):
  p=re.split(r'[- ]',g(r,'所属网点名称'))[0].upper()
  p={'MG':'MN','SPN':'MN'}.get(p,p)
  if p in REG: return p
  f={'MG':'MN','SPN':'MN'}.get(g(r,'所属财务中心'),g(r,'所属财务中心'))
  if f in REG: return f
  p=re.split(r'[- ]',g(r,'网点名称'))[0].upper();p={'MG':'MN','SPN':'MN'}.get(p,p)
  return p if p in REG else ''
TYPES=['网点','中心','代理区','总部'];unions=[];ui={};outs=[];skip=collections.Counter()
for r in rows:
  name=g(r,'网点名称')
  if 'TEST' in name.upper() or '测试' in name or 'TEST' in g(r,'所属财务中心').upper(): skip['test']+=1;continue
  try: lat,lon=float(g(r,'纬度')),float(g(r,'经度'))
  except: skip['nocoord']+=1;continue
  if not(-34<lat<6 and -75<lon<-28): skip['outside']+=1;continue
  uf=g(r,'所属省');u=' / '.join(sorted(city.get(uf+'|'+norm(g(r,'所属市')),[])))
  if u not in ui: ui[u]=len(unions);unions.append(u)
  outs.append([g(r,'网点编号'),name,g(r,'网点简称'),g(r,'所属网点名称'),TYPES.index(g(r,'网点类型')),1 if g(r,'经营模式')=='自营' else 0,
    1 if g(r,'集散状态')=='是' else 0,1 if g(r,'转运中心')=='是' else 0,uf,g(r,'所属市'),region(r),round(lat,5),round(lon,5),
    g(r,'网点地址'),g(r,'营业时间').replace(':00--','–').replace(':00','') if g(r,'营业时间')!='--' else '',g(r,'功能类型'),
    g(r,'可交货转运'),g(r,'可交货集散点'),g(r,'开网时间')[:10],ui[u],g(r,'RM(片区)'),g(r,'所属财务中心')])
names={o[1] for o in outs}
miss=collections.Counter(x for o in outs for x in (o[16]+','+o[17]).split(',') if x and x not in names)

# ---------- overtime cube from Base ----------
he_wb=openpyxl.load_workbook(HE,data_only=True)
G=['DSR','Hora extra','Interjornada','Banco de horas','Sobreaviso']
cube={r:[[0]*5 for _ in range(11)] for r in REG};verba=collections.defaultdict(lambda:{k:[0]*11 for k in REG});vdesc={}
for r in list(he_wb['Base'].iter_rows(values_only=True))[1:]:
  if r[3]=='Matriz' or r[0] is None: continue
  m=int(r[0])-1;cube[r[3]][m][G.index(r[10])]+=r[8];verba[r[4]][r[3]][m]+=r[8];vdesc[r[4]]=[r[5],G.index(r[10])]
cube={k:[[round(x,2) for x in m] for m in v] for k,v in cube.items()}
nov=sum(sum(cube[k][10]) for k in REG);sps=sum(cube['SPS'][10])
ZH={}
for r in he_wb['Nov 2026 por Regional'].iter_rows(values_only=True):
  if r[0] in REG: ZH[r[0]]=r[1]
ver=[[k]+vdesc[k]+[{q:[round(x,2) for x in v] for q,v in verba[k].items()}] for k in sorted(verba)]

out={'reg':REG,'regZh':ZH,'cube':cube,'ver':ver,'o':outs,'un':unions,'prof':prof,'geo':geo}
js=json.dumps(out,ensure_ascii=False,separators=(',',':'))
io.open('data2.json','w',encoding='utf-8').write(js)
print('bytes',len(js.encode()),'geo',len(json.dumps(geo)),'outlets',len(outs),'skip',dict(skip))
print('nov total',round(nov,2),'SPS nov',round(sps,2),'jan-nov',round(sum(sum(sum(m) for m in v) for v in cube.values()),2))
print('region',collections.Counter(o[10] for o in outs))
print('no region',[(o[1],o[3]) for o in outs if not o[10]][:20])
print('types',collections.Counter((o[4],o[5],o[6],o[7]) for o in outs))
print('missing link targets',miss.most_common(15))
print('union matched',sum(1 for o in outs if unions[o[19]]),'of',len(outs))
