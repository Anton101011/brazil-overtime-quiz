import sys; sys.stdout.reconfigure(encoding="utf-8")
import json,math,re,io,unicodedata,openpyxl,collections
# ---------- geo ----------
d=json.load(open('geo/br.geojson',encoding='utf-8'))
LAT0=math.cos(math.radians(15))
def pr(lon,lat): return ((lon+74)*LAT0*20, (6-lat)*20)  # ~20px per degree
def dp(pts,eps):
  if len(pts)<3: return pts
  a,b=pts[0],pts[-1];mx,ix=0,0
  for i in range(1,len(pts)-1):
    p=pts[i];dx,dy=b[0]-a[0],b[1]-a[1]
    n=math.hypot(dx,dy) or 1e-9
    dd=abs(dy*p[0]-dx*p[1]+b[0]*a[1]-b[1]*a[0])/n
    if dd>mx: mx,ix=dd,i
  if mx>eps: return dp(pts[:ix+1],eps)[:-1]+dp(pts[ix:],eps)
  return [a,b]
def area(r): return abs(sum(r[i][0]*r[i-1][1]-r[i-1][0]*r[i][1] for i in range(len(r))))/2
geo={};cent={}
for f in d['features']:
  uf=f['properties']['sigla'];g=f['geometry']
  polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
  parts=[];best=None
  rings=[[pr(*c[:2]) for c in poly[0]] for poly in polys]
  big=max(area(r) for r in rings)
  for ring in rings:
    if area(ring)<6 and area(ring)<big: continue
    k=max(range(len(ring)),key=lambda i:(ring[i][0]-ring[0][0])**2+(ring[i][1]-ring[0][1])**2)
    s=dp(ring[:k+1],0.6)[:-1]+dp(ring[k:],0.6)
    if len(s)<4: s=ring[::max(1,len(ring)//6)]
    parts.append('M'+'L'.join('%.0f,%.0f'%p for p in s)+'Z')
    if best is None or area(ring)>area(best): best=ring
  geo[uf]=''.join(parts)
  cx=sum(p[0] for p in best)/len(best);cy=sum(p[1] for p in best)/len(best)
  cent[uf]=[round(cx),round(cy)]
# ---------- rules ----------
wb=openpyxl.load_workbook(r'C:/Users/dongxu.ma/Downloads/REGRAS DE PONTO POR SINDICATO LG(1).xlsx',data_only=True)
def s(v): return '' if v is None else str(v).strip()
def he(v):
  t=s(v)
  try: return {'r':float(t)}
  except: pass
  m=re.search(r'AT[ÉE]\s*2H\s*50%.*AP[ÓO]S\s*100%',t,re.I|re.S)
  if m: return {'r':.5,'daily':2,'r2':1}
  m=re.search(r'50%.*?(\d+)\s*h(oras)?\s*mens',t,re.I) or re.search(r'50%\s*\(at[ée]\s*(\d+)h/m',t,re.I)
  if m:
    r2=1 if '100%' in t else .75 if '75%' in t else None
    return {'r':.5,'monthly':int(m.group(1)),'r2':r2}
  return {'r':.5,'raw':t}
ws=wb['REGRAS UNIFICADAS'];rows=[r for r in ws.iter_rows(values_only=True) if any(c is not None for c in r)]
prof=[]
for r in rows[1:]:
  ben=s(r[16]);ar=None
  m=re.search(r'mais de ([\d:H]+) horas extras.*?R\$\s*([\d.,]+)',ben,re.I|re.S)
  if m and len(re.findall(r'R\$',ben))==1:
    lim=m.group(1).upper().replace('H',':');h,_,mi=lim.partition(':');ar=[int(h)+(int(mi)/60 if mi else 0),float(m.group(2).replace('.','').replace(',','.').rstrip('.'))]
  bh=s(r[11]);
  p={'uf':s(r[0]),'unions':[x.strip() for x in s(r[2]).split('\n') if x.strip()],'reg':s(r[4]),'name':s(r[5]),
     'office':'OFFICE' in s(r[5]).upper(),'punch':4 if s(r[6]).startswith('4') else 2,
     'he':he(r[7]),'heRaw':s(r[7]),'hed':float(s(r[9]) or 1),'not':float(s(r[10]) or .2),
     'bh':'' if bh=='N/A' else bh,'bhLim':'' if s(r[12])=='N/A' else s(r[12]),'freq':'' if s(r[13])=='N/A' else s(r[13]),
     'months':'' if s(r[14])=='N/A' else re.sub(r'\s*/\s*',' / ',s(r[14])),'drv':'' if s(r[15])=='N/A' else s(r[15]),
     'ben':ben,'gas':'' if s(r[17])=='N/A' else s(r[17]),'ass':'' if s(r[18])=='N/A' else s(r[18]),'bhRule':'' if s(r[19])=='N/A' else s(r[19]),
     'split':'50% DAS HORAS' in bh.upper(),'ar':ar}
  prof.append(p)
# city -> worker union
def norm(x): return unicodedata.normalize('NFKD',s(x)).encode('ascii','ignore').decode().upper().strip()
city={}
for r in wb.worksheets[0].iter_rows(min_row=2,values_only=True):
  if r[0] and not s(r[7]): city.setdefault(norm(r[1])+'|'+norm(r[0]),[]).append(s(r[3]))
# ---------- centers ----------
wo=openpyxl.load_workbook(r'C:/Users/dongxu.ma/Desktop/J&T/人资KPI/11月份用工类别不规范 12月刷数需求/2135475480711958530网点信息导出20261222173957.xlsx',data_only=True).worksheets[0]
it=wo.iter_rows(values_only=True);H=list(next(it));ix={h:i for i,h in enumerate(H)}
cen=[]
for r in it:
  if r[ix['网点类型']]=='中心' and r[ix['启用状态']]=='启用' and r[ix['经营模式']]=='自营':
    try: lon,lat=float(r[ix['经度']]),float(r[ix['纬度']])
    except: continue
    uf=s(r[ix['所属省']]);
    if uf not in geo: continue
    x,y=pr(lon,lat);c=s(r[ix['所属市']])
    cen.append({'n':s(r[ix['网点名称']]),'uf':uf,'c':c,'x':round(x),'y':round(y),'u':city.get(uf+'|'+norm(c),[])})
xs=[float(v) for p in geo.values() for v in re.findall(r'(-?\d+),',p)];ys=[float(v) for p in geo.values() for v in re.findall(r',(-?\d+)',p)]
out={'vb':[min(xs)-5,min(ys)-5,max(xs)-min(xs)+10,max(ys)-min(ys)+10],'geo':geo,'cent':cent,'prof':prof,'cen':cen}
js=json.dumps(out,ensure_ascii=False,separators=(',',':'))
io.open('data.json','w',encoding='utf-8').write(js)
print('bytes',len(js.encode()),'geo',sum(len(v) for v in geo.values()),'prof',len(prof),'cen',len(cen),'matched',sum(1 for c in cen if c['u']))
print(collections.Counter(c['uf'] for c in cen))
for p in prof:
  if 'r' in p['he'] and (p['he'].get('daily') or p['he'].get('monthly') or p['he']['r']!=.5 or p['not']!=.2 or p['split'] or p['ar'] or p['he'].get('raw')): print(p['uf'],p['name'],p['he'],p['not'],p['split'],p['ar'],p['bhLim'])
