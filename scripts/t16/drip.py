"""Old Deck/Hardscape follow-up drip (Neal, Dec 2): release the next N paused follow-up leads per day.
Only leads in followup_drip.json 'queue' (paused by us on Dec 2) are ever resumed; held leads and the
176 never-emailed W1-B leads ('notstarted_paused') stay paused. Usage: python3 drip.py [N] (gateway must be published)."""
import json,sys,time,datetime
from gw import gw
F='followup_drip.json'
p=json.load(open(F)); args=[a for a in sys.argv[1:] if not a.startswith('--')]
n=int(args[0]) if args else p['per_day']
today=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-6))).date().isoformat()
force='--extra' in sys.argv
if not force and any(r[2]==today for r in p['released']): sys.exit(f'already released today ({today})')
batch,p['queue']=p['queue'][:n],p['queue'][n:]
fail=[]
for k in range(0,len(batch),90):
    r=gw([{'tag':f'{c}|{i}','method':'POST','path':f'/api/v1/campaigns/{c}/leads/{i}/resume','body':{'resume_lead_with_delay_days':0}} for c,i in batch[k:k+90]])
    fail+=[x['tag'] for x in r if x['status']!=200]; time.sleep(45)
ok=[b for b in batch if f'{b[0]}|{b[1]}' not in fail]
p['released']+=[[c,i,today] for c,i in ok]
p['queue']=[[int(t.split('|')[0]) if False else t.split('|')[0],int(t.split('|')[1])] for t in fail]+p['queue']
json.dump(p,open(F,'w'))
print(f'{today}: released {len(ok)}, failed {len(fail)} (requeued), {len(p["queue"])} left in queue')
