"""Pre-send spam-trigger check (Neal, Dec 4). Usage: spamcheck.py READY_upload.json [more.json]
Checks every lead's p_subject / p_body / e2_body. BLOCK = must fix before upload; WARN = review.
Exit 1 if any BLOCK. Proven lines Neal approved ("$20M in jobs", "free <tool>") are reported as WARN counts only."""
import json,re,sys,collections
BLOCK_RULES=[
 ('link in Email 1',lambda f,t: f=='p_body' and re.search(r'https?://|www\.',t)),
 ('more than 1 link',lambda f,t: len(re.findall(r'https?://',t))>1),
 ('image/attachment',lambda f,t: re.search(r'<img|\.(png|jpe?g|gif|pdf)\b',t,re.I)),
 ('URL shortener',lambda f,t: re.search(r'\b(bit\.ly|tinyurl|t\.co|goo\.gl|ow\.ly|rebrand\.ly|cutt\.ly)/',t,re.I)),
 ('3+ ALL-CAPS words',lambda f,t: len([w for w in re.findall(r'\b[A-Z]{4,}\b',re.sub('<[^>]+>','',t)) if w not in('HVAC','TREX','LLC','DBA','USA')])>=3),
 ('!! or multiple !',lambda f,t: t.count('!')>=2),
 ('unfilled merge tag',lambda f,t: re.search(r'\{\{|\}\}|<(Co|Company|Name|First|tool|project)>|\[(first|company|name)\]',t,re.I)),
 ('subject too long (>60)',lambda f,t: f=='p_subject' and len(t)>60),
 ('RE:/FWD: fake reply subject',lambda f,t: f=='p_subject' and re.match(r'\s*(re|fwd?):',t,re.I)),
]
RISKY=['guarantee','guaranteed','risk-free','no obligation','act now','limited time','urgent','click here','buy now','100%',
 'free','cash','earn','income','winner','congratulations','special offer','discount','cheap','lowest price','$$','unsubscribe',
 'increase sales','double your','million','no cost','apply now','order now','call now','dear friend','100% free']
def check(leads):
    blocks=collections.Counter();warns=collections.Counter();ex={}
    for L in leads:
        cf=L.get('custom_fields') or {}
        for f in ('p_subject','p_body','e2_body'):
            t=str(cf.get(f) or '')
            if not t.strip(): continue
            for name,fn in BLOCK_RULES:
                if fn(f,t): blocks[f'{f}: {name}']+=1; ex.setdefault(f'{f}: {name}',L.get('email'))
            low=re.sub('<[^>]+>',' ',t).lower()
            for w in RISKY:
                if re.search(r'(?<![a-z])'+re.escape(w)+r'(?![a-z])',low): warns[f'{f}: "{w}"']+=1
            if len(re.findall(r'\$\s?\d',low))>=2: warns[f'{f}: 2+ dollar amounts']+=1
            if len(re.sub('<[^>]+>',' ',t).split())>170: warns[f'{f}: over 170 words']+=1
    return blocks,warns,ex
if __name__=='__main__':
    leads=[]
    for p in sys.argv[1:]:
        d=json.load(open(p))
        for v in (d.values() if isinstance(d,dict) else [d]):
            leads+= v.get('lead_list',[]) if isinstance(v,dict) else []
    b,w,ex=check(leads)
    print(json.dumps({'leads':len(leads),'BLOCK':dict(b),'block_examples':ex,'WARN':dict(w)},indent=1))
    sys.exit(1 if b else 0)
