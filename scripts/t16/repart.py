import json,sys
sys.path.insert(0,__import__('os').path.dirname(__file__)); from gw import gw
camps=json.load(open(__import__('os').path.join(__import__('os').path.dirname(__file__),'camps.json')))
APPLY='--apply' in sys.argv
acc=gw([{'tag':'acc','method':'GET','path':'/api/v1/email-accounts/','query':{'offset':0,'limit':100}}])[0]['body']
acc=acc if isinstance(acc,list) else acc.get('data',[])
id_of={a['from_email']:a['id'] for a in acc}; em_of={v:k for k,v in id_of.items()}
health={a['id']:(a.get('is_smtp_success') and a.get('is_imap_success')) for a in acc}
# sent pairs
res=gw([{'tag':k,'method':'GET','path':f'/api/v1/campaigns/{c}/leads','query':{'limit':100,'offset':0}} for k,c in camps.items()])
reqs=[]
for r in res:
    for x in r['body'].get('data',[]):
        if x.get('status') in ('INPROGRESS','COMPLETED','PAUSED','STOPPED'):
            reqs.append({'tag':r['tag'],'method':'GET','path':f"/api/v1/campaigns/{camps[r['tag']]}/leads/{x['lead']['id']}/message-history"})
keep={k:set() for k in camps}
for r in gw(reqs):
    h=r['body'].get('history',[]) if isinstance(r['body'],dict) else []
    for m in h:
        if m.get('type')=='SENT' and m.get('from') in id_of: keep[r['tag']].add(id_of[m['from']])
used=set().union(*keep.values())
# Dec 4 (Neal): inboxes that landed in Gmail spam (tryflow x2, also spam with tracking off) -> never attach to cold campaigns. roddy@flowopsleadgen (18018031) passed with tracking off and is back (Neal, Dec 4).
SPAM_INBOXES={26541855,26541869}
idle=sorted(i for i in id_of.values() if i not in used and health.get(i) and i not in SPAM_INBOXES)
order=[k for n in ['deck','hardscape','gc','hs'] for s in ['apify','apollo'] for c in ['A','B'] for k in [f'{n}|{s}|{c}']]
slots=max(3*len(order), len(idle)*((3*len(order)+len(idle)-1)//len(idle)))
target={}; p=0
per=[3]*len(order)
extra=len(idle)*((3*len(order)+len(idle)-1)//len(idle))-3*len(order)
for i in range(extra): per[i*len(order)//max(extra,1)]+=1
for k,n in zip(order,per):
    s=set()
    while len(s)<n: s.add(idle[p%len(idle)]); p+=1
    target[k]=s|(keep[k]-SPAM_INBOXES)
cur={r['tag']:set(a['id'] for a in r['body']) for r in gw([{'tag':k,'method':'GET','path':f'/api/v1/campaigns/{c}/email-accounts'} for k,c in camps.items()])}
dels=[];adds=[]
for k in order:
    rm=sorted(cur[k]-target[k]); ad=sorted(target[k]-cur[k])
    print(k.ljust(20),'keep(sent)',len(keep[k]),'target',len(target[k]),'remove',len(rm),'add',len(ad))
    if rm: dels.append({'tag':k,'method':'DELETE','path':f'/api/v1/campaigns/{camps[k]}/email-accounts','body':{'email_account_ids':rm}})
    if ad: adds.append({'tag':k,'method':'POST','path':f'/api/v1/campaigns/{camps[k]}/email-accounts','body':{'email_account_ids':ad}})
from collections import Counter
cnt=Counter(i for k in order for i in target[k]); print('campaigns per inbox:',{em_of[i].split('@')[0]+'@'+em_of[i].split('@')[1][:5]:c for i,c in sorted(cnt.items())})
print('inboxes covered',len(cnt),'of',len(id_of))
if APPLY:
    for r in gw(adds+dels): print('applied',r['tag'],r['status'],str(r['body'])[:60])
    after={r['tag']:set(a['id'] for a in r['body']) for r in gw([{'tag':k,'method':'GET','path':f'/api/v1/campaigns/{c}/email-accounts'} for k,c in camps.items()])}
    bad=[k for k in order if after[k]!=target[k]]
    print('verify mismatches:',bad, 'min inboxes per campaign',min(len(v) for v in after.values()))
    json.dump({k:sorted(v) for k,v in after.items()},open('inbox_partition_dec1.json','w'),indent=0)
