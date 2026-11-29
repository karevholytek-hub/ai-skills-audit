#!/usr/bin/env python3
"""Fetch direct known public .md profiles advertised by TrustMRR llms.txt.
No full marketplace API/search/pagination; known AI-name sitemap subset only.
One request per 0.8 seconds globally, 6 in flight; stop host on 401/403/429.
"""
from collect import fetch,emit,ROOT
import concurrent.futures,json,re,xml.etree.ElementTree as ET
if not (ROOT/'startup-sitemap.xml').exists():
 r=fetch('https://trustmrr.com/startup-sitemap.xml',delay=1)
 if r is None:raise SystemExit('Public sitemap unavailable; stop')
 (ROOT/'startup-sitemap.xml').write_text(r.text)
urls=[x.text for x in ET.parse(ROOT/'startup-sitemap.xml').iter() if x.tag.endswith('loc')]
selected=[u for u in urls if re.search(r'ai|gpt|llm|claude|chatbot|neural|openclaw',u.rsplit('/',1)[-1])]
seen=set()
for line in ((ROOT/'raw.jsonl').open() if (ROOT/'raw.jsonl').exists() else []):
 try:
  d=json.loads(line)
  if d.get('source')=='TrustMRR':seen.add(d['url'])
 except Exception:pass
selected=[u for u in selected if u not in seen]
def go(u):
 r=fetch(u+'.md',delay=.8)
 if r is None:return
 t=r.text.split('## Discover More Startups')[0]
 if not t.startswith('# '):return
 def field(key):
  m=re.search(r'^- '+re.escape(key)+r': (.*)$',t,re.M);return m.group(1) if m else None
 desc=field('Description');ins=t.split('## Startup Insights')[-1].split('## ')[0] if '## Startup Insights' in t else ''
 ai=bool(re.search(r'\bAI\b|artificial intelligence|\bLLM\b|GPT|Claude|ChatGPT|Midjourney|machine learning|Stable Diffusion|neural|人工智能',(desc or '')+' '+ins,re.I))
 title=t.splitlines()[0][2:];founder=field('Founder');fm=re.search(r'/founder/([\w-]+)',founder or '')
 site=field('Website');sm=re.search(r'\((https?://[^)]+)\)',site or '')
 metric_quotes=[line for line in t.splitlines() if any(line.startswith('- '+x+':') for x in ['All-time revenue snapshot','Last 30 days revenue snapshot','Current MRR','Pricing model','Active subscriptions'])]
 emit({'url':u,'date':None,'source':'TrustMRR','author_handle':fm.group(1) if fm else None,'title':title,'text':t,'raw_kind':'public_documented_markdown','ai_marker':ai,'project_url':sm.group(1) if sm else None,'description':desc,'fetched_at':'2026-11-12','financial_raw':{'all_time_revenue':field('All-time revenue snapshot'),'mrr':field('Current MRR'),'revenue_30d':field('Last 30 days revenue snapshot'),'verification_quote':field('Verified payment provider API source'),'last_updated_quote':field('Revenue last synced')},'metric_quotes':metric_quotes})
 print(json.dumps({'url':u,'ai_marker':ai,'chars':len(t)}),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:list(ex.map(go,selected))
print('DONE',flush=True)
