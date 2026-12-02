import json,subprocess
def gw(reqs):
    out=[]
    for i in range(0,len(reqs),30):
        r=subprocess.run(['curl','-s','-m','280','-X','POST','https://exaltisgroup.app.n8n.cloud/webhook/fo-smartlead-gateway-5h2w','-H','Content-Type: application/json','--data-binary','@-'],input=json.dumps({'batch':reqs[i:i+30]}),capture_output=True,text=True).stdout
        out+=json.loads(r)['results']
    return out
