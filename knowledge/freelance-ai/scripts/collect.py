#!/usr/bin/env python3
"""Public HN Algolia / RSS / public HTML collector. No auth, no bypasses.
Resume-safe JSONL; requests stop on 401/403/429 per host. Python requests/bs4.
"""
import requests,json,time,html,re,threading,itertools,concurrent.futures,xml.etree.ElementTree as ET,os
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin,urlparse
ROOT=Path(os.environ.get('AI_EARN_WORKDIR',str(Path(__file__).resolve().parent)))
ROOT.mkdir(parents=True,exist_ok=True)
RAW=ROOT/'raw.jsonl';LOG=ROOT/'fetch-log.jsonl';lock=threading.Lock();rate=threading.Lock();last={};blocked=set()
s=requests.Session();s.headers['User-Agent']='AIearnResearch/1.0 (public-source research, no authentication)'
def emit(row):
 with lock:
  with RAW.open('a') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
def fetch(url,params=None,delay=.8):
 host=urlparse(url).netloc
 with rate:
  if host in blocked:return None
  time.sleep(max(0,delay-(time.monotonic()-last.get(host,0))));last[host]=time.monotonic()
 try:
  r=s.get(url,params=params,timeout=35)
  with lock:
   with LOG.open('a') as f:f.write(json.dumps({'url':r.url,'status':r.status_code,'bytes':len(r.content)},ensure_ascii=False)+'\n')
  if r.status_code in (401,403,429):blocked.add(host)
  if r.status_code==200:return r
 except Exception as e:
  with lock:
   with LOG.open('a') as f:f.write(json.dumps({'url':url,'error':type(e).__name__})+'\n')
 return None
def hn(task):
 q,tags,yr=task
 p={'query':q,'hitsPerPage':1000,'page':0,'tags':tags}
 if yr:
  import datetime
  a=int(datetime.datetime(yr,1,1,tzinfo=datetime.timezone.utc).timestamp());b=int(datetime.datetime(yr+1,1,1,tzinfo=datetime.timezone.utc).timestamp());p['numericFilters']=f'created_at_i>={a},created_at_i<{b}'
 r=fetch('https://hn.algolia.com/api/v1/search',p,delay=.65)
 if r is None:return
 try:d=r.json()
 except Exception:return
 for h in d.get('hits',[]):
  text=BeautifulSoup(h.get('comment_text') or h.get('story_text') or '', 'html.parser').get_text(' ',strip=True)
  emit({'id':'hn-'+h['objectID'],'url':'https://news.ycombinator.com/item?id='+h['objectID'],'date':h.get('created_at'),'source':'Hacker News','author_handle':h.get('author'),'title':h.get('title') or h.get('story_title'),'text':text,'external_url':h.get('url') or h.get('story_url'),'parent_id':h.get('parent_id'),'story_id':h.get('story_id'),'query':q,'raw_kind':tags})
 print(json.dumps({'query':q,'year':yr,'tags':tags,'found':len(d.get('hits',[]))}),flush=True)
def rss(url,source):
 r=fetch(url,delay=1.2)
 if r is None:return
 try:d=ET.fromstring(r.content)
 except Exception:return
 for it in list(d.findall('.//item'))+list(d.findall('.//{http://www.w3.org/2005/Atom}entry')):
  def val(key):
   x=it.find(key)
   if x is None:x=it.find('{http://www.w3.org/2005/Atom}'+key)
   return x.text if x is not None else None
  link=val('link')
  if not link:
   li=it.find('{http://www.w3.org/2005/Atom}link');link=li.get('href') if li is not None else None
  if not link:continue
  text=' '.join(it.itertext());text=BeautifulSoup(text,'html.parser').get_text(' ',strip=True)
  emit({'url':link,'date':val('pubDate') or val('published'),'source':source,'author_handle':val('author'),'title':val('title'),'text':text,'query':url,'raw_kind':'rss'})
def html_page(url,source):
 r=fetch(url,delay=1)
 if r is None:return None
 so=BeautifulSoup(r.text,'html.parser')
 for x in so(['script','style','nav','footer','header']):x.decompose()
 title=so.title.get_text(' ',strip=True) if so.title else None
 emit({'url':url,'date':None,'source':source,'author_handle':None,'title':title,'text':so.get_text(' ',strip=True),'raw_kind':'public_html'})
 return so
if __name__=='__main__':
 terms=['ChatGPT','Claude','Midjourney','Stable Diffusion','LLM','AI']
 money=['revenue','earned','income','MRR','paying customers','first sale','freelance','side project','side hustle','profit','sold','zero sales','lost money','banned']
 tasks=[(a+' '+b,'comment',None) for a,b in itertools.product(terms,money)]
 tasks += [(a,'story',y) for a in terms for y in [2023,2024,2025,2026]]
 tasks += [(q,'comment',None) for q in ['Ask HN side income','Ask HN making money','Ask HN passive income','AI automation clients','AI Etsy','AI poker','ChatGPT Fiverr','Claude Code customers','AI coloring books','AI transcription clients']]
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:list(ex.map(hn,tasks))
 queries=['нейросети заработок','ChatGPT заработал','ИИ доход','нейросети фриланс','нейросети бот','Claude заработал','Midjourney деньги','ИИ SaaS','нейросети продажи','нейросети провал','нейросети Etsy','ИИ клиенты','нейросети опыт']
 for q in queries:rss('https://habr.com/ru/rss/search/?q='+requests.utils.quote(q)+'&target_type=posts&order_by=relevance','Habr')
 rss('https://vc.ru/rss','vc.ru');rss('https://www.producthunt.com/feed','Product Hunt')
 r=fetch('https://www.v2ex.com/api/topics/latest.json')
 if r:
  for h in r.json():emit({'url':h['url'],'date':h.get('created'),'source':'V2EX','author_handle':h.get('member',{}).get('username'),'title':h.get('title'),'text':h.get('content'),'raw_kind':'api'})
 for page in ['https://www.indiehackers.com','https://www.indiehackers.com/stories','https://www.indiehackers.com/products']:
  so=html_page(page,'Indie Hackers')
  if so:
   links=sorted(set(urljoin(page,a['href']) for a in so.select('a[href]') if a['href'].startswith('/post/')))
   for link in links[:65]:html_page(link,'Indie Hackers')
 print('DONE',flush=True)
