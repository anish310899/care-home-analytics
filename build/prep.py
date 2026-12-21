import python_calamine as c, pandas as pd, glob
w=c.CalamineWorkbook.from_path('build/raw/occ/occ.ods')
for n in w.sheet_names:
    r=w.get_sheet_by_name(n).to_python(); print('##',n,len(r))
    if n.lower() in('contents','table_of_contents') or '4' in n or n.startswith('8') or n.endswith('_8'):
        for x in r[:9]:print([str(v)[:60] for v in x][:14])
        print([str(v)[:30] for v in r[-1]][:14])
f=glob.glob('build/raw/cqc/*HSCA*')[0]
r=c.CalamineWorkbook.from_path(f).get_sheet_by_name('HSCA_Active_Locations').to_python()
d=pd.DataFrame(r[1:],columns=r[0]); d=d[(d['Care home?']=='Y')&(d['Dormant (Y/N)']!='Y')]
keep=['Location ID','Location Name','Care homes beds','Location Latest Overall Rating','Publication Date','Location Region','Location Local Authority','Location Latitude','Location Longitude','Brand ID','Brand Name','Provider ID','Provider Name','Provider Companies House Number','Provider Ownership Type','Location Dual Registered','Primary ID (Dual registration locations)','Service user band - Older People','Service type - Care home service with nursing']
d=d[[k for k in keep if k in d.columns]]
print(len(r)-1,len(d),d.isna().sum().sum()); print(d['Location Latest Overall Rating'].value_counts()); print(d.iloc[:,15:17].value_counts().head())
d['group']=d['Brand Name'].where(~d['Brand Name'].isin(['-','']),d['Provider Name'])
d.to_pickle('build/homes.pkl')
x=d[d.iloc[:,16]!='N']
print('after dual',len(x),'beds',pd.to_numeric(x['Care homes beds']).sum())
g=x.groupby('group').size(); print('groups 2+',(g>=2).sum(),'3-20',((g>=3)&(g<=20)).sum(),'3-6',((g>=3)&(g<=6)).sum(),'7-12',((g>=7)&(g<=12)).sum(),'13-20',((g>=13)&(g<=20)).sum())
o=x[x['Service user band - Older People']=='Y'].groupby('group').size(); print('older people homes, 3-20:',((o>=3)&(o<=20)).sum())
