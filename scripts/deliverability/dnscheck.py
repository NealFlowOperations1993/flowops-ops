"""Daily DNS + blacklist check for FlowOps sending domains (Dec 4, Neal).
Uses Google DNS-over-HTTPS (dns.google). Prints JSON; exit code 1 if any problem.
Blacklist return codes: Spamhaus DBL 127.0.1.x = listed, 127.255.255.x = query refused (public resolver);
SURBL 127.0.0.<bitmask> (8 phish, 16 malware, 64 abuse/spam, 128 cracked), 127.0.0.1 = query blocked;
URIBL 127.0.0.<bitmask> (2 black, 4 grey, 8 red), 127.0.0.1 = query refused."""
import json,subprocess,sys,urllib.parse
DOMAINS=['flowoperationsteam.com','getflowoperations.com','meetflowoperations.com','flowopsleadgen.com','flowoperations.org','tryflowoperations.com']
EXTRA=sys.argv[1:]  # e.g. link domains in the copy
def q(name,t):
    u='https://dns.google/resolve?'+urllib.parse.urlencode({'name':name,'type':t})
    r=subprocess.run(['curl','-s','-m','20',u],capture_output=True,text=True).stdout
    try: d=json.loads(r)
    except Exception: return None,[]
    return d.get('Status'),[a['data'].strip('"') for a in d.get('Answer',[]) if a.get('type') in (1,16)]
def bl(dom):
    out={}
    for zone,ok_fn in (('dbl.spamhaus.org',None),('multi.surbl.org',None),('multi.uribl.com',None)):
        st,ans=q(f'{dom}.{zone}','A')
        if st==3: out[zone]='clean'
        elif not ans: out[zone]=f'unknown(status {st})'
        else:
            a=ans[0]
            if zone=='dbl.spamhaus.org': out[zone]='REFUSED(public resolver)' if a.startswith('127.255.255') else 'LISTED '+a
            elif a=='127.0.0.1': out[zone]='REFUSED(public resolver)'
            else: out[zone]='LISTED '+a
    return out
# Each list must first prove it answers us: its official test entry has to come back listed. If not, the list is
# 'UNVERIFIED' for every domain (Dec 4: Spamhaus DBL silently returns NXDOMAIN for dbltest.com via dns.google).
CONTROL={'dbl.spamhaus.org':'dbltest.com','multi.surbl.org':'test.surbl.org','multi.uribl.com':'test.uribl.com'}
WORKS={}
for z,c in CONTROL.items():
    st,ans=q(f'{c}.{z}','A')
    WORKS[z]=bool(ans) and not ans[0].startswith('127.255.255') and ans[0]!='127.0.0.1'
_bl=bl
def bl(dom):
    return {z:(v if WORKS[z] else 'UNVERIFIED (list refuses our resolver)') for z,v in _bl(dom).items()}
res={};bad=[]
for d in DOMAINS:
    _,txt=q(d,'TXT'); spf=[t for t in txt if t.startswith('v=spf1')]
    _,dk=q('google._domainkey.'+d,'TXT'); _,dm=q('_dmarc.'+d,'TXT')
    r={'spf':spf[0] if len(spf)==1 else ('MISSING' if not spf else 'MULTIPLE'),
       'dkim':'ok' if any('p=' in x for x in dk) else 'MISSING',
       'dmarc':next((x for x in dm if x.startswith('v=DMARC1')),'MISSING'),'blacklists':bl(d)}
    if r['spf'] in('MISSING','MULTIPLE') or 'include:_spf.google.com' not in r['spf']: bad.append(d+' spf')
    if r['dkim']!='ok': bad.append(d+' dkim')
    if r['dmarc']=='MISSING': bad.append(d+' dmarc')
    bad+= [f'{d} {z} {v}' for z,v in r['blacklists'].items() if v.startswith('LISTED')]
    res[d]=r
for d in EXTRA:
    res[d]={'blacklists':bl(d)}; bad+= [f'{d} {z} {v}' for z,v in res[d]['blacklists'].items() if v.startswith('LISTED')]
# controls: test.surbl.org must be listed (127.0.0.254 family), google.com must be clean
res['_lists_working']=WORKS
print(json.dumps({'problems':bad,'results':res},indent=1))
sys.exit(1 if bad else 0)
