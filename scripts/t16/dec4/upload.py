import json,sys
sys.path.insert(0,'/home/user/flowops-ops/scripts/t16'); from gw import gw
B='/tmp/claude-0/-home-user/97df8f00-07e4-550b-ac1b-c25c5dd29f51/scratchpad/dec4/'
R=json.load(open(B+'READY_day4_upload.json')); M=json.load(open(B+'move_ok.json'))
mode=sys.argv[1]
mv={m['email']:m for m in M}
ST={'ignore_global_block_list':False,'ignore_unsubscribe_list':False,'ignore_duplicate_leads_in_other_campaign':False}
def up(cid,leads,ex):
    return {'tag':f'up|{cid}|{leads[0]["email"]}','method':'POST','path':f'/api/v1/campaigns/{cid}/leads','body':{'lead_list':leads,'settings':ST},'dnc_exempt_emails':ex}
if mode=='test':
    m=M[0]; cell=m['cell']; L=[l for l in R[cell]['lead_list'] if l['email'].lower()==m['email']][0]
    d=gw([{'tag':'del','method':'DELETE','path':f'/api/v1/campaigns/{m["old_campaign_id"]}/leads/{m["old_lead_id"]}'}])[0]; print('del',d['status'],str(d.get('body'))[:150])
    if d['status']==200:
        r=gw([up(m['target_campaign'],[L],[L['email']])])[0]; print('up',r['status'],r.get('dnc_dropped_emails'),str(r.get('body'))[:300])
    json.dump([m['email']],open(B+'done_test.json','w'))
elif mode=='all':
    done=set(json.load(open(B+'done_test.json')))
    rest=[m for m in M if m['email'] not in done]
    dres=gw([{'tag':f'del|{m["email"]}','method':'DELETE','path':f'/api/v1/campaigns/{m["old_campaign_id"]}/leads/{m["old_lead_id"]}'} for m in rest])
    moved=set(done)
    for m,r in zip(rest,dres):
        if r['status']==200: moved.add(m['email'])
        else: print('DEL FAIL',m['email'],r['status'],str(r.get('body'))[:150])
    reqs=[]
    for cell,v in R.items():
        leads=[l for l in v['lead_list'] if l['email'].lower() not in done]
        leads=[l for l in leads if l['email'].lower() not in mv or l['email'].lower() in moved]
        if leads: reqs.append(up(v['campaign_id'],leads,[l['email'] for l in leads if l['email'].lower() in moved]))
    for cid in [v['campaign_id'] for v in R.values()]:
        reqs.append({'tag':f'cap|{cid}','method':'POST','path':f'/api/v1/campaigns/{cid}/schedule','body':{'timezone':'America/Chicago','days_of_the_week':[0,1,2,3,4,5,6],'start_hour':'08:00','end_hour':'15:00','min_time_btw_emails':8,'max_new_leads_per_day':11}})
    res=[]
    for i in range(0,len(reqs),8): res+=gw(reqs[i:i+8])
    json.dump(res,open(B+'upload_res.json','w'),indent=1)
    for r in res:
        if r['status']!=200 or r.get('dnc_dropped_emails'): print('ISSUE',r['tag'],r['status'],r.get('dnc_dropped_emails'),str(r.get('body'))[:200])
    print('requests',len(res),'ok',sum(r['status']==200 for r in res))
    print([ (r['tag'],r.get('body').get('upload_count') if isinstance(r.get('body'),dict) else None, r.get('body').get('total_leads') if isinstance(r.get('body'),dict) else None) for r in res if r['tag'].startswith('up')])
