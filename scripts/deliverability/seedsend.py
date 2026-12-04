"""Daily inbox-placement test (Neal, Dec 4, option A: the team reads the seed inboxes).
  seedsend.py add <email> [provider]   queue a fresh seed address (gmail/outlook/yahoo/icloud/aol/other; guessed from the address)
  seedsend.py send                     one real campaign email to EACH pending seed, one sending domain per seed
  seedsend.py result <email> <inbox|spam|junk|promotions|missing>
  seedsend.py table [days]             results table per domain x provider
Rules: a seed is used once, ever. Each send goes through that domain's single-sender seed campaign (Asia/Manila
00:00-23:59, tracking off), so it takes the real campaign path. Needs the Smartlead gateway PUBLISHED for send."""
import csv,json,sys,time,datetime,collections,os
sys.path.insert(0,'/home/user/flowops-ops/scripts/t16')
HERE=os.path.dirname(os.path.abspath(__file__)); F=os.path.join(HERE,'seeds.csv')
COLS=['email','provider','added','status','domain','sender','campaign','sent_utc','result']
# one single-sender seed campaign per sending domain (roddy@ has its own; flowopsleadgen alternates john@/roddy@)
SENDERS=[('flowoperationsteam.com','neal@',4762427),('getflowoperations.com','neal@',4762430),('meetflowoperations.com','neal@',4762429),
 ('flowopsleadgen.com','john@',4762426),('flowopsleadgen.com','roddy@',4762109),('flowoperations.org','priya@',4762428)]
def load(): return list(csv.DictReader(open(F)))
def save(rows):
    with open(F,'w',newline='') as f: w=csv.DictWriter(f,COLS); w.writeheader(); w.writerows(rows)
def prov(e):
    d=e.split('@')[1].lower()
    for k,v in (('gmail','gmail'),('googlemail','gmail'),('outlook','outlook'),('hotmail','outlook'),('live.','outlook'),('msn.','outlook'),('yahoo','yahoo'),('ymail','yahoo'),('icloud','icloud'),('me.com','icloud'),('aol','aol')):
        if k in d: return v
    return 'other'
def add(e,p=None):
    rows=load(); e=e.strip().lower(); base=e.split('+')[0].split('@')[0]+'@'+e.split('@')[1]
    if any(r['email'].split('+')[0].split('@')[0]+'@'+r['email'].split('@')[1]==base for r in rows): print('ALREADY USED/QUEUED',e); return
    rows.append(dict(email=e,provider=p or prov(e),added=datetime.date.today().isoformat(),status='pending',domain='',sender='',campaign='',sent_utc='',result='')); save(rows); print('queued',e,p or prov(e))
def send():
    from gw import gw
    rows=load(); pend=[r for r in rows if r['status']=='pending']
    if not pend: print(json.dumps({'sent':[],'note':'no pending seeds'})); return
    since=(datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)-datetime.timedelta(days=14)).isoformat()
    cnt=collections.Counter((r['domain'],r['sender'],r['provider']) for r in rows if r['sent_utc']>=since)
    copies=json.load(open(os.path.join(HERE,'seed_copies.json')))
    plan=[];used_today=collections.Counter()
    for i,r in enumerate(pend):
        # least-tested sender on this provider in the last 14 days, spread across senders today
        d,s,c=min(SENDERS,key=lambda x:(cnt[(x[0],x[1],r['provider'])]+3*used_today[x],SENDERS.index(x)))
        used_today[(d,s,c)]+=1; cnt[(d,s,r['provider'])]+=1
        L=copies[i%len(copies)]; plan.append((r,d,s,c,L))
    S={'ignore_global_block_list':True,'ignore_unsubscribe_list':True,'ignore_duplicate_leads_in_other_campaign':False}
    reqs=[{'tag':r['email'],'method':'POST','path':f'/api/v1/campaigns/{c}/leads','body':{'lead_list':[{'email':r['email'],'first_name':L.get('first_name') or '','company_name':L['company_name'],'custom_fields':L['custom_fields']}],'settings':S},'dnc_exempt_emails':[r['email']]} for r,d,s,c,L in plan]
    camps=sorted({c for _,_,_,c,_ in plan})
    # make sure each seed campaign is single-sender, Manila-tz, tracking off, then start it
    pre=[{'tag':f'sch{c}','method':'POST','path':f'/api/v1/campaigns/{c}/schedule','body':{'timezone':'Asia/Manila','days_of_the_week':[0,1,2,3,4,5,6],'start_hour':'00:00','end_hour':'23:59','min_time_btw_emails':3,'max_new_leads_per_day':20}} for c in camps]
    pre+=[{'tag':f'trk{c}','method':'POST','path':f'/api/v1/campaigns/{c}/settings','body':{'track_settings':['DONT_TRACK_EMAIL_OPEN','DONT_LINK_CLICK']}} for c in camps]
    out=gw(pre+reqs); bad=[x for x in out if x['status']!=200 or (x['tag'] in [p[0]['email'] for p in plan] and not (x['body'] or {}).get('total_leads'))]
    for x in bad: print('UPLOAD PROBLEM',x['tag'],str(x.get('body'))[:200])
    gw([{'tag':f's{c}','method':'POST','path':f'/api/v1/campaigns/{c}/status','body':{'status':'START'}} for c in camps])
    want={r['email']:(r,d,s,c) for r,d,s,c,L in plan}; got={}; t0=time.time()
    while time.time()-t0<900 and len(got)<len(want):
        time.sleep(20)
        for x in gw([{'tag':str(c),'path':f'/api/v1/campaigns/{c}/statistics','query':{'offset':'0','limit':'100'}} for c in camps]):
            for st in (x['body'] or {}).get('data',[]):
                if st['lead_email'] in want and st.get('sent_time'): got[st['lead_email']]=(st['sent_time'],st.get('is_bounced'),st.get('email_subject'))
    gw([{'tag':f'p{c}','method':'POST','path':f'/api/v1/campaigns/{c}/status','body':{'status':'PAUSED'}} for c in camps])
    res=[]
    for e,(r,d,s,c) in want.items():
        r.update(domain=d,sender=s,campaign=str(c))
        if e in got:
            r.update(status='done' if got[e][1] else 'sent',sent_utc=got[e][0][:19]+'Z',result='bounced' if got[e][1] else '')
        else: r.update(status='notsent')
        res.append({'email':e,'provider':r['provider'],'from':s+d,'sent_utc':r['sent_utc'] or 'NOT SENT','subject':got.get(e,(0,0,''))[2],'bounced':bool(got.get(e,(0,0))[1])})
    save(rows); print(json.dumps({'sent':res},indent=1))
def result(e,res):
    rows=load(); hit=[r for r in rows if r['email']==e.lower()]
    if not hit: print('unknown seed',e); return
    hit[0].update(result=res,status='done'); save(rows); print('recorded',e,res)
def table(days=30):
    rows=[r for r in load() if r['result'] and r['sent_utc']>=(datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)-datetime.timedelta(days=int(days))).isoformat()]
    t=collections.defaultdict(collections.Counter)
    for r in rows: t[(r['domain'],r['provider'])][r['result']]+=1
    for (d,p),c in sorted(t.items()): print(f'{d:24} {p:16} '+'  '.join(f'{k} {v}' for k,v in sorted(c.items())))
if __name__=='__main__':
    a=sys.argv[1:]
    {'add':lambda:add(*a[1:3]),'send':send,'result':lambda:result(a[1],a[2]),'table':lambda:table(*(a[1:2] or [30]))}[a[0]]()
