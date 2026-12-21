import pandas as pd,numpy as np,json,glob,re
import python_calamine as c
O='data/'; import os; os.makedirs(O,exist_ok=True)
d=pd.read_pickle('build/homes.pkl')
d=d[d['Primary ID (Dual registration locations)']!='N'].copy()
R=c.CalamineWorkbook.from_path(glob.glob('build/raw/cqc/*ratings*')[0]).get_sheet_by_name('Locations').to_python()
r=pd.DataFrame(R[1:],columns=R[0]); r=r[r['Care Home?']=='Y']
print(r['Service / Population Group'].value_counts().head(8)); print(r['Domain'].value_counts())
r['ov']=(r['Service / Population Group']!='Overall').astype(int)
r=r.sort_values(['ov','Publication Date'],ascending=[True,False])
p=r.drop_duplicates(['Location ID','Domain']).pivot(index='Location ID',columns='Domain',values='Latest Rating')
dates=r[r.Domain=='Overall'].drop_duplicates('Location ID').set_index('Location ID')['Publication Date']
m={'Outstanding':'O','Good':'G','Requires improvement':'R','Inadequate':'I'}
for k in ['Overall','Safe','Effective','Caring','Responsive','Well-led']:
    d['r_'+k]=d['Location ID'].map(p[k]).map(m).fillna('')
base=d['Location Latest Overall Rating'].map(m).fillna('')
print('mismatch',((base!='')&(d.r_Overall!='')&(base!=d.r_Overall)).sum(),'filled from ratings',((base=='')&(d.r_Overall!='')).sum(),'missing in ratings',((base!='')&(d.r_Overall=='')).sum())
d['ov']=base.where(base!='',d.r_Overall)
d['dt']=d['Location ID'].map(dates).fillna(d['Publication Date']).astype(str).str[:10].where(d.ov!='','')
d['beds']=pd.to_numeric(d['Care homes beds']).fillna(0).astype(int)
d['old']=d['Service user band - Older People']=='Y'
lat=np.radians(pd.to_numeric(d['Location Latitude'],errors='coerce').values);lon=np.radians(pd.to_numeric(d['Location Longitude'],errors='coerce').values)
good=d.ov.isin(['G','O']).values;rated=(d.ov!='').values;old=d.old.values;grp=d.group.values;beds=d.beds.values
sz=d.groupby('group')['beds'].transform('size').values
out={}
for i in np.where((sz>=3)&(sz<=20))[0]:
    if np.isnan(lat[i]): P=np.zeros(len(d),bool)
    else:
        h=np.sin((lat-lat[i])/2)**2+np.cos(lat)*np.cos(lat[i])*np.sin((lon-lon[i])/2)**2
        P=(3958.8*2*np.arcsin(np.sqrt(h))<=10)&(old==old[i])&(grp!=grp[i])
    q=P&rated; x=d.iloc[i]
    g=re.sub('^BRAND ','',grp[i])
    out.setdefault(g,[]).append([x['Location Name'],x['Location Local Authority'],int(beds[i]),x['ov'],x['dt'],x.r_Safe+'|'+x.r_Effective+'|'+x.r_Caring+'|'+x.r_Responsive+'|'+x['r_Well-led'],int(P.sum()),int(q.sum()),int(good[q].sum()),int(np.median(beds[P])) if P.sum() else 0,int(old[i]),x['Location ID']])
print('groups',len(out),'homes',sum(map(len,out.values())))
out=dict(sorted(out.items(),key=lambda x:x[0].lower()))
open(O+'groups.json','w').write('[\n'+',\n'.join(json.dumps({'g':g,'h':v},separators=(',',':'),ensure_ascii=False) for g,v in out.items())+'\n]')
cand=[(g,len(v),sum(h[2] for h in v)) for g,v in out.items() if 6<=len(v)<=9 and all(h[3] in'GO' and h[3] for h in v) and all(h[10] for h in v) and any(h[3]=='O' for h in v)]
print(cand[:12])
w=c.CalamineWorkbook.from_path('build/raw/occ/occ.ods')
for n in ['Notes','Revisions']: print(w.get_sheet_by_name(n).to_python())
t=w.get_sheet_by_name('Table_4a').to_python();hdr=t[2]
wk=[re.search(r'(\d\d)/(\d\d)/(\d{4})',str(h)) for h in hdr[4:]]; wk=[f'{x[3]}-{x[2]}-{x[1]}' for x in wk if x]
print(len(wk),wk[-3:],set(x[3] for x in t[3:]))
occ={}
f=lambda v:None if not re.match(r'^[\d.]+$',str(v)) else float(v)
for x in t[3:]:
    a=occ.setdefault(x[0]+'|'+x[2],{})
    if x[3]=='Proportion of total beds occupied':a['o']=[f(v) for v in x[4:4+len(wk)]]
    if x[3]=='Proportion of total beds vacant and admittable':a['v']=[f(v) for v in x[4:4+len(wk)]]
    if x[3]=='Total number of beds':a['b']=f(x[3+len(wk)])
print(len(occ),[k for k in occ][:12],{k:v['o'][-1] for k,v in occ.items() if 'Region' in k or 'National' in k})
la=d.groupby('Location Local Authority')['Location Region'].first().to_dict()
miss=[k for k in occ if k.endswith('Local Authority') and k.split('|')[0] not in la];print('unmatched',miss)
json.dump({'weeks':wk,'areas':occ,'region':la},open(O+'occupancy.json','w'),separators=(',',':'))
