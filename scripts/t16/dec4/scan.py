import json,sys,re,collections
sys.path.insert(0,'/home/user/flowops-ops/scripts/t16'); from gw import gw
B='/tmp/claude-0/-home-user/97df8f00-07e4-550b-ac1b-c25c5dd29f51/scratchpad/dec4/'
R=json.load(open(B+'READY_day4_upload.json'))
want={}
for cell,v in R.items():
    for l in v['lead_list']: want[l['email'].lower()]=(cell,str(v['campaign_id']),l['custom_fields'])
cids=sorted({v[1] for v in want.values()})
reqs=[{'tag':f'{c}|{o}','method':'GET','path':f'/api/v1/campaigns/{c}/leads','query':{'offset':str(o),'limit':'100'}} for c in cids for o in (0,100)]
res=gw(reqs); found={}; links=set(); errs=[]
for r in res:
    c=r['tag'].split('|')[0]; b=r.get('body') or {}
    for x in (b.get('data') or []):
        L=x['lead']; e=L['email'].lower()
        if e in want: found[e]=(c,x.get('status'),L.get('custom_fields') or {})
for e,(cell,cid,cf0) in want.items():
    if e not in found: errs.append(f'MISSING {cell} {e}'); continue
    c,st,cf=found[e]
    if c!=cid: errs.append(f'WRONG CAMPAIGN {e}')
    for f in ('p_subject','p_body','e2_body','subject_test','offer_test','opener_test'):
        if not str(cf.get(f) or '').strip(): errs.append(f'{cell} {e}: missing {f}')
    if re.search(r'https?://',cf.get('p_body','')): errs.append(f'{cell} {e}: link in Email 1')
    if cf.get('p_body')!=cf0.get('p_body') or cf.get('e2_body')!=cf0.get('e2_body'): errs.append(f'{cell} {e}: body differs from READY')
    copy=cell.split('|')[2]
    links.update(re.findall(r'https?://[^\s<"]+',cf.get('e2_body','')))
    if copy=='B' and cell.split('|')[0] in('gc','hs') and 'flowscore-v2' not in cf.get('e2_body',''): errs.append(f'{cell} {e}: no FlowScore link')
print('expected',len(want),'found',len(found),'status',collections.Counter(v[1] for v in found.values()))
print('errors',len(errs)); [print(' ',x) for x in errs[:40]]
print('links',links)
