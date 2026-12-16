import json, requests, uuid, sys
sys.stdout.reconfigure(encoding='utf-8')
BASE='http://localhost:3000'
s=requests.Session(); token=s.post(BASE+'/api/session',json={'username':'root@mail.com','password':'root123'},timeout=15).json()['id']; s.headers['X-Metabase-Session']=token

def req(method,path,**kw):
 r=s.request(method,BASE+path,timeout=40,**kw)
 if not r.ok: raise RuntimeError(f'{method} {path} => {r.status_code}: {r.text[:2000]}')
 return r.json() if r.content else None

filters=[
 ('course','Program studi','Program_Studi','category'),
 ('gender','Gender','Gender_Label','category'),
 ('tuition','Status pembayaran','Pembayaran_Label','category'),
 ('scholarship','Status beasiswa','Beasiswa_Label','category'),
]
db_id=req('GET','/api/card/1?legacy-mbql=true')['dataset_query']['database']
req('POST',f'/api/database/{db_id}/sync_schema')
tables=req('GET',f'/api/table?db_id={db_id}')
table=next(t for t in tables if t['name']=='students')
fields=req('GET',f"/api/table/{table['id']}/query_metadata")['fields']
field_ids={f['name']:f['id'] for f in fields}
for _,_,field_name,_ in filters:
 if field_name not in field_ids:
  raise RuntimeError(f"Kolom label {field_name} belum ada. Jalankan add_dashboard_labels.sql dan sinkronkan skema Metabase.")
params=[]
for name,label,field_name,typ in filters:
 params.append({'id':name,'name':label,'slug':name,'type':typ,'sectionId':'string','default':None})

for cid in range(1,10):
 card=req('GET',f'/api/card/{cid}?legacy-mbql=true')
 dq=card['dataset_query']; native=dq['native']; sql=native['query']
 where=' WHERE 1=1 '
 if ' WHERE ' in sql.upper():
  pos=sql.upper().index(' WHERE ')
  start=sql[:pos]; rest=sql[pos+7:]
  # add optional constraints after current fixed conditions and before GROUP BY / ORDER BY
  suffix=''
  split=len(rest)
  for key in [' GROUP BY ',' ORDER BY ']:
   ix=rest.upper().find(key)
   if ix>=0: split=min(split,ix)
  conditions=rest[:split].rstrip(); tail=rest[split:]
  filt=' '.join(f'[[AND {{{{{name}}}}}]]' for name,_,_,_ in filters if f'{{{{{name}}}}}' not in sql)
  sql=f'{start} WHERE {conditions} {filt} {tail}'.strip()
 else:
  split=len(sql)
  for key in [' GROUP BY ',' ORDER BY ']:
   ix=sql.upper().find(key)
   if ix>=0: split=min(split,ix)
  sql=f'{sql[:split].rstrip()} WHERE 1=1 '+ ' '.join(f'[[AND {{{{{name}}}}}]]' for name,_,_,_ in filters if f'{{{{{name}}}}}' not in sql)+' '+sql[split:]
 tags={}
 for name,label,field_name,_ in filters:
  tags[name]={'id':str(uuid.uuid4()),'name':name,'display-name':label,'type':'dimension','dimension':['field',field_ids[field_name],None],'widget-type':'category','default':None}
 native['query']=sql; native['template-tags']=tags
 body={k:card[k] for k in ['name','description','display','visualization_settings','dataset_query','collection_id','type'] if k in card}
 body['dataset_query']=dq
 req('PUT',f'/api/card/{cid}',json=body)
 # Validate saved SQL executes with all optional filters unset.
 result=req('POST','/api/dataset',json={'database':dq['database'],'type':'native','native':{'query':sql,'template-tags':tags}})
 print(f'Kartu {cid}: tersimpan, hasil={len(result.get("data",{}).get("rows",[]))}, SQL filter={sql.count("[[AND")}')

# Dashboard parameters attach to every card using each matching native template tag.
d=req('GET','/api/dashboard/1')
for dc in d['dashcards']:
 dc['parameter_mappings']=[{'parameter_id':name,'card_id':dc['card_id'],'target':['dimension',['template-tag',name]]} for name,_,_,_ in filters]
req('PUT','/api/dashboard/1',json={'parameters':params,'dashcards':d['dashcards']})
check=req('GET','/api/dashboard/1')
print('DASHBOARD_FILTERS',json.dumps(check.get('parameters'),ensure_ascii=False))
print('MAPPINGS_PER_CARD',[len(dc.get('parameter_mappings',[])) for dc in check.get('dashcards',[])])
