"""Keep open + click tracking OFF on every Smartlead campaign (Neal, Dec 4/5). Lists all campaigns, turns tracking off on any
that has it on (POST /settings with body exactly {track_settings}: the only write the gateway allows on every campaign; it
changes nothing else), then re-reads and prints the result. Gateway vLADM6PiJ14ItZsv must be published. Usage: python3 tracking_guard.py"""
import time
from gw import gw
OFF=['DONT_EMAIL_OPEN','DONT_LINK_CLICK']
def bad(cs): return [str(c['id']) for c in cs if not all(x in (c.get('track_settings') or []) for x in OFF)]
cs=gw([{'tag':'l','path':'/api/v1/campaigns/'}])[0]['body']
todo=bad(cs); fail=[]
for k in range(0,len(todo),10):
    r=gw([{'tag':c,'method':'POST','path':f'/api/v1/campaigns/{c}/settings','body':{'track_settings':OFF}} for c in todo[k:k+10]])
    fail+=[x['tag'] for x in r if x['status']!=200]
if todo: time.sleep(3)
left=bad(gw([{'tag':'l','path':'/api/v1/campaigns/'}])[0]['body'])
print(f'tracking: {len(cs)} campaigns, had tracking on {len(todo)} {todo}, fixed {len(todo)-len(left)}, still on {left}, failed {fail}')
