"""Daily deliverability health check (Neal, Dec 4). Needs Smartlead gateway vLADM6PiJ14ItZsv PUBLISHED.
Per inbox: connection, warmup status/reputation/spam count, daily cap. Per sending domain (last 7 days, all T16 +
follow-up campaigns): sends, bounces, replies. Sender is read from the signature name in each sent body (names are
locked per inbox). Prints JSON with 'flags'; exit 1 if anything is flagged."""
import json,sys,re,datetime,collections
sys.path.insert(0,'/home/user/flowops-ops/scripts/t16'); from gw import gw
camps=json.load(open('/home/user/flowops-ops/scripts/t16/camps.json'))
CIDS=sorted(set(camps.values())|{4336994,4336993,4315256})
EXCLUDED={26541855,26541869}   # tryflowoperations.com: off cold sending for good
since=(datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)-datetime.timedelta(days=7)).isoformat()
acc=gw([{'tag':'acc','method':'GET','path':'/api/v1/email-accounts/','query':{'offset':0,'limit':100}}])[0]['body']
on={a['id'] for x in gw([{'tag':str(c),'method':'GET','path':f'/api/v1/campaigns/{c}/email-accounts'} for c in CIDS]) for a in (x['body'] or [])}
flags=[];inboxes={};name2dom=collections.defaultdict(set)
for a in acc:
    w=a.get('warmup_details') or {}; rep=float(str(w.get('warmup_reputation') or '0').rstrip('%') or 0)
    dom=a['from_email'].split('@')[1]; name2dom[(a.get('from_name') or '').strip()].add(dom)
    i={'domain':dom,'sending':a['id'] in on,'connected':bool(a.get('is_smtp_success') and a.get('is_imap_success')),
       'warmup':w.get('status'),'reputation':rep,'warmup_spam':w.get('total_spam_count'),'cap':a.get('message_per_day'),'sent_today':a.get('daily_sent_count')}
    inboxes[a['from_email']]=i
    if a['id'] in EXCLUDED and i['sending']: flags.append(f"{a['from_email']} is EXCLUDED but attached to a campaign")
    if not i['connected']: flags.append(f"{a['from_email']} disconnected (SMTP/IMAP)")
    if i['warmup']!='ACTIVE': flags.append(f"{a['from_email']} warmup {i['warmup']} ({w.get('blocked_reason')})")
    if rep and rep<95: flags.append(f"{a['from_email']} warmup reputation {rep:.0f}% (<95%)")
    if (w.get('total_spam_count') or 0)>0: flags.append(f"{a['from_email']} warmup spam count {w.get('total_spam_count')}")
reqs=[{'tag':str(c),'path':f'/api/v1/campaigns/{c}/statistics','query':{'offset':str(o),'limit':'1000'}} for c in CIDS for o in range(0,6000,1000)]
per=collections.defaultdict(lambda:{'sent':0,'bounced':0,'replied':0});unknown=0
for x in gw(reqs):
    for s in (x['body'] or {}).get('data',[]) if isinstance(x['body'],dict) else []:
        if (s.get('sent_time') or '')<since: continue
        m=re.search(r'<div>([^<]+)</div><div>FlowOperations</div>',s.get('email_message') or '')
        ds=name2dom.get(m.group(1).strip()) if m else None
        # several inboxes share a sender name across domains (e.g. Neal Thakkar): report those as one group, never guess
        dom=(next(iter(ds)) if len(ds)==1 else m.group(1).strip()+' ('+'/'.join(sorted(ds))+')') if ds else None
        if not dom: unknown+=1; continue
        d=per[dom]; d['sent']+=1
        if s.get('is_bounced'): d['bounced']+=1
        elif s.get('reply_time'): d['replied']+=1
for dom,d in per.items():
    d['bounce_rate']=round(100*d['bounced']/d['sent'],1) if d['sent'] else 0
    d['reply_rate']=round(100*d['replied']/d['sent'],2) if d['sent'] else 0
    if d['bounced']>=3 and d['bounce_rate']>3: flags.append(f"{dom} bounce rate {d['bounce_rate']}% over 7 days ({d['bounced']}/{d['sent']})")
print(json.dumps({'flags':flags,'domains_7d':per,'unattributed_sends':unknown,'inboxes':inboxes},indent=1,default=dict))
sys.exit(1 if flags else 0)
