"""Old Deck/Hardscape follow-up drip, 50/50 rule (Neal, Dec 2): each morning release exactly N follow-ups that are DUE today
(N = that day's follow-up budget = first emails that day minus T16 follow-ups due). Leads not yet due stay paused in the queue.
Never touches held/never-emailed leads. Usage: python3 drip.py N [--extra]   (gateway must be published)
Evening: drip_evening.py pauses anything still unsent and puts it back at the front of the queue."""
import json,sys,time,datetime as dt
from gw import gw
F='followup_drip.json'
DELAY={2:3,3:4}   # days after the previous email (sequences of 4336994, 4336993, 4315256)
p=json.load(open(F))
args=[a for a in sys.argv[1:] if not a.startswith('--')]
n=int(args[0]) if args else p.get('per_day',0)
now=dt.datetime.now(dt.timezone.utc)
today=(now-dt.timedelta(hours=6)).date().isoformat()
if '--extra' not in sys.argv and any(r[2]==today for r in p['released']): sys.exit(f'already released today ({today})')
# last email sent per lead, per old campaign
last={}
for c in {str(x[0]) for x in p['queue']}:
    for x in gw([{'tag':c,'path':f'/api/v1/campaigns/{c}/statistics','query':{'offset':o,'limit':1000}} for o in range(0,6000,1000)]):
        b=x['body']
        for r in (b.get('data',[]) if isinstance(b,dict) else []):
            if r.get('sent_time'):
                k=(c,r['lead_email'].lower()); t=dt.datetime.fromisoformat(r['sent_time'].replace('Z','+00:00'))
                if k not in last or r['sequence_number']>last[k][0]: last[k]=(r['sequence_number'],t)
# lead id -> email
emails={}
for c in {str(x[0]) for x in p['queue']}:
    for x in gw([{'tag':c,'path':f'/api/v1/campaigns/{c}/leads','query':{'offset':o,'limit':100}} for o in range(0,2100,100)]):
        b=x['body']
        for l in (b.get('data',[]) if isinstance(b,dict) else []): emails[(c,l['lead']['id'])]=l['lead']['email'].lower()
due,notdue,done=[],[],[]
for c,i in p['queue']:
    s=last.get((str(c),emails.get((str(c),i),'')))
    if not s: notdue.append([c,i]); continue          # never emailed: should not be here; keep untouched
    seq,t=s
    if seq>=3: done.append([c,i]); continue           # sequence finished
    when=t+dt.timedelta(days=DELAY[seq+1])
    (due if when<=now+dt.timedelta(hours=8) else notdue).append([c,i,when.isoformat()])
due.sort(key=lambda x:x[2])
batch=[[c,i] for c,i,_ in due[:n]]
fail=[]
for k in range(0,len(batch),90):
    r=gw([{'tag':f'{c}|{i}','method':'POST','path':f'/api/v1/campaigns/{c}/leads/{i}/resume','body':{'resume_lead_with_delay_days':0}} for c,i in batch[k:k+90]])
    fail+=[x['tag'] for x in r if x['status']!=200]; time.sleep(45)
ok=[b for b in batch if f'{b[0]}|{b[1]}' not in fail]
okset={(str(c),i) for c,i in ok}
p['released']+=[[c,i,today] for c,i in ok]
p['queue']=[[c,i] for c,i,*_ in due if (str(c),i) not in okset]+[[x[0],x[1]] for x in notdue]
p['completed']=p.get('completed',[])+done
json.dump(p,open(F,'w'))
print(f'{today}: budget {n}, due {len(due)}, released {len(ok)}, failed {len(fail)}, not yet due {len(notdue)}, finished {len(done)}, queue {len(p["queue"])}')
