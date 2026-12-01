import json,sys,time
sys.path.insert(0,'/tmp/claude-0/-home-user/97df8f00-07e4-550b-ac1b-c25c5dd29f51/scratchpad/dec1/build'); from gw import gw
camps=json.load(open('/tmp/claude-0/-home-user/97df8f00-07e4-550b-ac1b-c25c5dd29f51/scratchpad/dec1/camps.json'))
base=None
while True:
    try:
        r=gw([{'tag':'acc','method':'GET','path':'/api/v1/email-accounts/','query':{'offset':0,'limit':100}}])
        A=r[0]['body']; A=A if isinstance(A,list) else A.get('data',[])
        cur={a['from_email']:a.get('daily_sent_count') or 0 for a in A}
        if base is None: base=cur
        new={k:v for k,v in cur.items() if v>base.get(k,0)}
        tot=sum(cur.values())
        if new:
            print(time.strftime('%H:%M:%S',time.gmtime()),'UTC total',tot,'new sends:',new,flush=True); base=cur
            idle=[k for k in new if base.get(k) and k.split('@')[0] in ('lilly','priya','ryan') or 'flowoperations.com' in k or 'flowoperationsteam' in k]
            if any(not k.endswith(('flowopsleadgen.com',)) and k not in ('ashley@flowoperations.org','nealt@flowoperations.org') for k in new): print('IDLE INBOX SENT - fix confirmed',flush=True); break
    except Exception as e: print('err',e,flush=True)
    time.sleep(60)
