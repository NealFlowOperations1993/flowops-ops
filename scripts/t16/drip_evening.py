"""Evening step of the 50/50 rule (Neal, Dec 2): after the send window, pause every old-campaign lead that is still
INPROGRESS (released but not yet sent) and put it back at the FRONT of the queue, so the next morning's release
(drip.py N, N = that day's follow-up budget) is the only old-follow-up volume that day. Gateway must be published."""
import json,time
from gw import gw
F='followup_drip.json'
OLD=['4336994','4336993','4315256']
p=json.load(open(F))
pend=[]
for c in OLD:
    for x in gw([{'tag':c,'path':f'/api/v1/campaigns/{c}/leads','query':{'offset':o,'limit':100}} for o in range(0,2100,100)]):
        b=x['body']
        if isinstance(b,dict):
            pend+=[[c,l['lead']['id']] for l in b.get('data',[]) if l['status']=='INPROGRESS']
fail=[]
for k in range(0,len(pend),90):
    r=gw([{'tag':f'{c}|{i}','method':'POST','path':f'/api/v1/campaigns/{c}/leads/{i}/pause'} for c,i in pend[k:k+90]])
    fail+=[x['tag'] for x in r if x['status']!=200]; time.sleep(40)
ok=[x for x in pend if f'{x[0]}|{x[1]}' not in fail]
s={(str(c),i) for c,i in ok}
p['released']=[x for x in p['released'] if (str(x[0]),x[1]) not in s]
q=[x for x in p['queue'] if (str(x[0]),x[1]) not in s]
p['queue']=[[c,i] for c,i in ok]+q
json.dump(p,open(F,'w'))
print(f'paused {len(ok)} pending follow-ups back to the front of the queue (failed {len(fail)}); queue now {len(p["queue"])}')
