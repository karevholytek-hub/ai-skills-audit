#!/usr/bin/env python3
"""Async HEAD for URLs not already verified by successful collector GET.
403/429 are unknown, not dead. No bypass or repeated retries.
"""
import argparse,asyncio,json,datetime,requests
from pathlib import Path
from urllib.parse import urlparse
p=argparse.ArgumentParser();p.add_argument('--records',required=True);p.add_argument('--get-log',required=True);p.add_argument('--output',required=True);a=p.parse_args()
known={};blocked_hosts=set()
for line in Path(a.get_log).open():
 try:r=json.loads(line)
 except Exception:continue
 u=r.get('url','');u=u[:-3] if u.endswith('.md') else u
 if r.get('status')==200:known[u]=200
 if r.get('status') in (401,403,429):blocked_hosts.add(urlparse(u).netloc)
urls=sorted(set(json.loads(l)['url'] for l in Path(a.records).open()))
def head(u):
 host=urlparse(u).netloc
 if host in blocked_hosts:return {'url':u,'method':'not requested: prior access limit','status':None,'state':'unknown_or_restricted'}
 try:
  r=requests.head(u,timeout=20,allow_redirects=True,headers={'User-Agent':'AIearnResearch/1.0 (public link check)'})
  if r.status_code in (401,403,429):blocked_hosts.add(host)
  return {'url':u,'method':'HEAD','status':r.status_code,'final_url':r.url,'state':'live' if 200<=r.status_code<400 else 'dead' if r.status_code in (404,410) else 'unknown_or_restricted'}
 except Exception as e:return {'url':u,'method':'HEAD','status':None,'state':'unknown','error':type(e).__name__}
async def main():
 sem=asyncio.Semaphore(6);hosts={};out=[]
 async def one(u):
  if u in known:return {'url':u,'method':'GET during collection','status':200,'state':'live_at_collection'}
  host=urlparse(u).netloc;hs=hosts.setdefault(host,asyncio.Semaphore(2))
  async with sem,hs:
   r=await asyncio.to_thread(head,u);await asyncio.sleep(.25);return r
 out=await asyncio.gather(*(one(u) for u in urls))
 now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3))).isoformat()
 for r in out:r['checked_msk']=now
 Path(a.output).write_text(json.dumps(out,ensure_ascii=False,indent=2))
 import collections
 print(json.dumps({'urls':len(out),'methods':collections.Counter(r['method'] for r in out),'states':collections.Counter(r['state'] for r in out)},ensure_ascii=False))
asyncio.run(main())
