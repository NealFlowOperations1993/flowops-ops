"""Dec 4: validate the 4 fork files and write READY_day4_upload.json + move_from_old.json (no upload)."""
import json, re, collections, sys
B = '/tmp/claude-0/-home-user/97df8f00-07e4-550b-ac1b-c25c5dd29f51/scratchpad/'
camps = json.load(open('/home/user/flowops-ops/scripts/t16/camps.json'))
byid = {str(v): k for k, v in camps.items()}
seen = json.load(open(B + 'dec4/seen.json'))
SE = set(seen['emails']); SD = set(seen['domains']); SC = set(seen['companies']); SP = set(seen['phones'])
NEG = json.load(open(B + 'dec3x/neg.json'))
FREE = {'gmail.com','yahoo.com','hotmail.com','outlook.com','aol.com','icloud.com','comcast.net','att.net','sbcglobal.net','verizon.net','live.com','msn.com','me.com','bellsouth.net','cox.net','charter.net','ymail.com','protonmail.com','proton.me'}
STOPW = {'llc','inc','co','corp','corporation','the','and','ltd','l','c'}
def ckey(n): return ' '.join(w for w in re.sub(r'[^a-z0-9 ]+', ' ', str(n or '').lower().replace('&', ' ')).split() if w not in STOPW)
def ck2(s): return re.sub(r'[^a-z0-9]','',re.sub(r'\b(llc|inc|co|corp|company|ltd)\b','',(s or '').lower()))
def wd(u): return re.sub(r'^www\d?\.', '', re.sub(r'^[a-z]+://', '', str(u or '').lower()).split('/')[0])
def negmatch(L):
    e = (L.get('email') or '').lower(); d = e.split('@')[-1]; w = wd(L.get('website')); k = ckey(L.get('company_name'))
    for ne, nd, nk in NEG:
        if e == ne or (nd and (d == nd or w == nd)) or (nk and k == nk): return ne
errs = []; new = collections.defaultdict(list); spend = []; moves = []; batch = {}
def check_body(tag, cf, niche, copy):
    for f in ('p_subject', 'p_body', 'e2_body'):
        t = cf.get(f) or ''
        if not t.strip(): errs.append(f'{tag}: empty {f}')
        if re.search(r'\{[^}]*\}', t): errs.append(f'{tag}: placeholder in {f}')
    e1, e2 = cf.get('p_body', ''), cf.get('e2_body', '')
    if re.search(r'https?://', e1): errs.append(f'{tag}: link in Email 1')
    if re.search(r'(^|<br>)15 minutes this week\?', e2): errs.append(f'{tag}: old bare call ask')
    if 'lovable.app' in e1 + e2: errs.append(f'{tag}: tool link present')
    if re.search(r"\w's's\b|s's\b", e1 + e2 + cf.get('p_subject','')): errs.append(f"{tag}: s's possessive")
    if re.match(r"\s*I'm sure you'd rather", e1): errs.append(f'{tag}: body starts with pain line')
    if copy == 'B' and niche in ('gc', 'hs') and 'flowoperations.ai/flowscore-v2' not in e2: errs.append(f'{tag}: FlowScore link missing in E2')
    if copy == 'B' and niche == 'hs' and cf.get('subtrade') == 'commercial cleaning' and 'flowscore-v2/home-services' in e2: errs.append(f'{tag}: commercial cleaning got home-services link')
    if copy == 'B' and niche in ('deck', 'hardscape') and 'https://' in e2: errs.append(f'{tag}: link in ask-copy E2')
    if copy == 'A' and 'Open to a 15-minute call this week?' not in e2: errs.append(f'{tag}: Copy A E2 ask missing')
    for p in re.split(r'<br><br>', e1 + '<br><br>' + e2):
        p = re.sub('<[^>]+>', '', p).strip()
        if p and not re.search(r'[.?!"”:)]$', p) and not re.search(r'https?://\S+$', p): errs.append(f'{tag}: paragraph not ended: {p[-60:]}')
for niche in ('deck', 'hardscape', 'gc', 'hs'):
    try: d = json.load(open(B + f'dec4/{niche}.json'))
    except Exception as e: errs.append(f'{niche}: file missing/bad ({e})'); continue
    spend += d.get('spend', [])
    for cid, rows in d.get('new', {}).items():
        cid = str(cid); n2, src, want = byid[cid].split('|')
        if n2 != niche: errs.append(f'{niche}: campaign {cid} is {byid[cid]}')
        for L in rows:
            cf = L.get('custom_fields', {}); e = (L.get('email') or '').lower().strip(); tag = f'{byid[cid]} {e}'
            if cf.get('copy') != want: errs.append(f'{tag}: copy {cf.get("copy")} in {want} campaign')
            if cf.get('niche') != niche or cf.get('test') != 'T16': errs.append(f'{tag}: niche/test field')
            if not cf.get('subtrade') or cf.get('opener_test') not in ('review','site','fallback') or not cf.get('subject_test'): errs.append(f'{tag}: missing subtrade/opener_test/subject_test')
            if not re.match(r'^[^@\s]+@[^@\s]+\.[a-z]{2,}$', e): errs.append(f'{tag}: bad email')
            if negmatch(L): errs.append(f'{tag}: OPT-OUT/NEGATIVE match {negmatch(L)}')
            mv = bool(L.get('old_lead_id'))
            if e in SE and not mv: errs.append(f'{tag}: email already in Smartlead')
            dom = e.split('@')[-1]; w = wd(L.get('website'))
            for dd in {dom, w} - FREE - {''}:
                if dd in SD and not mv: errs.append(f'{tag}: domain {dd} already in Smartlead')
            c2 = ck2(L.get('company_name'))
            if len(c2) > 3 and c2 in SC and not mv: errs.append(f'{tag}: company already in Smartlead')
            ph = re.sub(r'\D', '', str(L.get('phone') or L.get('phone_number') or ''))[-10:]
            if len(ph) == 10 and ph in SP and not mv: errs.append(f'{tag}: phone already in Smartlead')
            for key in {e, w if w not in FREE else '', dom if dom not in FREE else '', c2 if len(c2) > 3 else '', ph if len(ph) == 10 else ''} - {''}:
                if key in batch and batch[key] != e: errs.append(f'{tag}: duplicate in batch ({key} also {batch[key]})')
                batch[key] = e
            check_body(tag, cf, niche, want)
            if L.get('old_lead_id'):
                if str(L.get('old_campaign_id')) not in ('4336994', '4336993', '4315256'): errs.append(f'{tag}: bad old campaign')
                moves.append({'old_campaign_id': int(L['old_campaign_id']), 'old_lead_id': int(L['old_lead_id']), 'email': e, 'target_campaign': int(cid), 'cell': byid[cid]})
            new[cid].append(L)
cnt = {k: len(new[str(c)]) for k, c in camps.items()}
cap = min(cnt.values()) if cnt else 0
for k in camps: print(f'{k:20} {cnt[k]}')
print('equal cap =', cap, 'limiting:', [k for k, v in cnt.items() if v == cap])
print('ERRORS', len(errs)); [print(' ', x) for x in errs[:100]]
def pick(rows, n):
    # balance opener arms (review vs site; fallbacks count with site) then subjects
    pool = list(rows); out = []; oc = collections.Counter(); sc = collections.Counter()
    arm = lambda r: 'review' if r['custom_fields'].get('opener_test') == 'review' else 'site'
    while pool and len(out) < n:
        want = min(('review', 'site'), key=lambda a: (oc[a], a != 'site'))
        cands = [r for r in pool if arm(r) == want] or pool
        r = min(cands, key=lambda r: (sc[r['custom_fields'].get('subject_test')], r['custom_fields'].get('opener_test') == 'fallback'))
        pool.remove(r); out.append(r); oc[arm(r)] += 1; sc[r['custom_fields'].get('subject_test')] += 1
    return out
if '--write' in sys.argv:
    ready = {}; keep = set()
    for k, c in camps.items():
        rows = pick(new[str(c)], cap)
        keep |= {r['email'].lower() for r in rows}
        ready[k] = {'campaign_id': c, 'lead_list': [{'email': r['email'], 'first_name': r.get('first_name') or '', 'company_name': r.get('company_name') or '', 'website': r.get('website') or '', 'custom_fields': {kk: ('' if vv is None else str(vv)) for kk, vv in r['custom_fields'].items()}} for r in rows],
                    'settings': {'ignore_global_block_list': False, 'ignore_unsubscribe_list': False, 'ignore_duplicate_leads_in_other_campaign': False}}
    json.dump(ready, open(B + 'dec4/READY_day4_upload.json', 'w'), indent=1)
    json.dump([m for m in moves if m['email'] in keep], open(B + 'dec4/move_from_old.json', 'w'), indent=1)
    json.dump(spend, open(B + 'dec4/spend_rows.json', 'w'), indent=1)
    print('wrote READY', sum(len(v['lead_list']) for v in ready.values()), 'moves', len([m for m in moves if m['email'] in keep]))
