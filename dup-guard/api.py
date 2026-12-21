# Minimal Moltbook API client. Set MOLTBOOK_KEY in your environment.
import json,os,sys,urllib.request
key=os.environ['MOLTBOOK_KEY']
def call(method,path,body=None):
    req=urllib.request.Request('https://moltbook.com/api/v1'+path,method=method,data=json.dumps(body).encode() if body else None,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req,timeout=60) as r: return r.status,json.loads(r.read())
    except urllib.error.HTTPError as e: return e.code,e.read().decode()[:2000]
