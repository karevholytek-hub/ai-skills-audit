#!/usr/bin/env python3
"""Conservative, auditable rules, NOT an LLM and NOT a fact-check.
Output explicitly marks unreviewed cases as machine candidates. All quotes exact.
"""
import re,json,csv,hashlib,random,collections,html,datetime
from pathlib import Path
from urllib.parse import urlparse,urlunparse,parse_qsl,urlencode
ROOT=Path(__file__).resolve().parent
AI=re.compile(r'\b(?:AI|LLMs?|ChatGPT|GPT[- ]?[345]|Claude(?: Code)?|Midjourney|DALL.E|Stable Diffusion|Copilot|Cursor|vibe.cod\w*|OpenAI|ElevenLabs)\b|нейросет\w*|генеративн\w*|人工智能|大模型',re.I)
PERSONAL=re.compile(r"\b(?:I|we)(?:['’](?:ve|m)| have| am| are)?\s+(?:(?:have|been|now|currently|also|actually|just|already|still|recently)\s+){0,3}(?:built|launched|created|run|running|sell|selling|sold|earn|earned|started|wrote|developed|charge|charging)\b|\b(?:my|our) (?:\w+ ){0,3}(?:app|product|SaaS|bot|business|service)\b|(?:я|мы) (?:\w+ ){0,3}(?:сделал|создал|заработ|запуст|прода)|我(?:做|开发|赚|用|卖)",re.I)
BUSINESS=re.compile(r'\brevenue|\bMRR|paying|\bcustomers?|\bclients?|\bsales?|\bincome|\bprofit|\bfreelan|\bmonetiz|\bsubscription|\bSaaS|\bcharging|[$€£₽]\s?\d|\bearn|заработ|продаж|клиент|выручк|收入|赚|变现|接单',re.I)
AMOUNT=re.compile(r'(?:[$€£₽]\s?\d[\d,.]*(?:\s?[kKmM](?!\w))?|\d[\d,.]*\s?(?:USD|руб(?:лей|ля)?|dollars|EUR|RMB|元)\b)',re.I)
PROMO=re.compile(r'buy my course|join my course|enroll (?:in|now)|DM me.{0,40}(?:course|mentorship)|покупайте курс|купи.{0,15}курс|обучаю заработку|курс по заработку|报名.{0,20}课程',re.I)
HIRING=re.compile(r'who is hiring|who wants to be hired|seeking work|freelancer.*seeking|hiring thread|\|\s*(?:REMOTE|ONSITE|HYBRID)|\b(?:salary|compensation):',re.I)
CATS=[('Головоломки и настольные игры',r'crossword|puzzle|sudoku|dungeon|D&D|tabletop|кроссворд|головолом'),('Игровые/торговые боты и риск',r'poker|trading bot|gambl|casino|sports bet|покер|ставк'),('Данные, OCR, таблицы и файлы',r'\bOCR\b|spreadsheet|excel|\bPDF\b|data extract|scrap(?:er|ing)|transcrib|csv|расшифров|таблиц'),('Голос, музыка и звук',r'voice|music|audio|elevenlabs|suno|голос|музык'),('Видео (только для кругозора)',r'\bvideo\b|youtube|tiktok|видео'),('Печать, шаблоны и цифровые товары',r'etsy|coloring book|printable|print.on.demand|\bKDP\b|shopify|раскраск|шаблон'),('Фото, изображения и дизайн',r'image|photo|design|midjourney|stable diffusion|фото|изображ|дизайн'),('Обучение, языки и карьера',r'tutor|learn|language|resume|interview|study|teacher|education|обучен|язык|резюме'),('Недвижимость, право, финансы',r'real estate|legal|lawyer|accounting|invoice|tax|property|недвижим|договор|бухгалтер'),('Агенты, поддержка и продажи',r'customer support|chatbot|support bot|sales|leads|automation|agent|email|telegram|телеграм|поддержк'),('Тексты, маркетинг и SEO',r'\bSEO\b|content|writing|copywrit|marketing|newsletter|блог|текст'),('Инструменты разработчиков',r'developer|coding|code review|github|API|debug|программ'),('Микро-SaaS и приложения (прочее)',r'SaaS|app|software|tool|прилож|сервис|бот')]
def cat(t):
 return next((n for n,p in CATS if re.search(p,t,re.I)),'Прочее: нужна ручная категоризация')
def canonical(u):
 p=urlparse(u);query=urlencode([(k,v) for k,v in parse_qsl(p.query) if not k.startswith('utm_') and k not in ['ref','fbclid','gclid']]);return urlunparse((p.scheme.lower(),p.netloc.lower(),p.path.rstrip('/'),'',query,p.fragment if 'v2ex.com' in p.netloc and re.fullmatch(r'r_\d+',p.fragment) else ''))
def window(t,m,before=140,after=370):return t[max(0,m.start()-before):min(len(t),m.end()+after)]
def classify(h):
 t=' '.join(((h.get('title') or '')+' '+(h.get('text') or '')).split())
 if h['source']=='TrustMRR' and h.get('raw_kind')=='public_payment_card':
  t=re.split(r'More startups for sale|Discover more startups|AI-readable Markdown for',t,maxsplit=1,flags=re.I)[0].strip()
 if not AI.search(t):return None,'no_ai'
 trust=h['source']=='TrustMRR'
 if HIRING.search((h.get('title') or '')+' '+t[:350]):return None,'hiring'
 if not BUSINESS.search(t):return None,'no_business_context'
 claim=None
 if trust:
  if not h.get('ai_marker'):return None,'no_ai_description'
  claim=t[:650]
 else:
  for m in PERSONAL.finditer(t):
   win=window(t,m,250,500)
   if AI.search(win) and BUSINESS.search(win):claim=win;break
  if not claim:return None,'no_own_project_window'
  if re.search(r'\b(?:if|when|could|would|should)\s+(?:I|we)\s+(?:built|build|create|sell|started)',claim,re.I):return None,'hypothetical'
 promo=bool(PROMO.search(t)); tools=sorted(set(m.group(0) for m in AI.finditer(t) if m.group(0).lower() not in ['ai','llm','llms'] and not re.search('нейросет|генеративн|人工智能|大模型',m.group(0),re.I)))
 money=[]
 for m in AMOUNT.finditer(t):
  q=window(t,m,90,130)
  # Keep role separate: expenses and salaries must not become claimed revenue.
  before=t[max(0,m.start()-85):m.start()]
  role='не определено'
  if re.search(r'(?:revenue|MRR|earned|earn|profit|income|sold|sales|made|заработ|выручк|доход)\D{0,70}$',before,re.I):role='заявленный доход/выручка (не проверено)'
  if re.search(r'(?:cost|spent|pay|salary|budget|расход|потрат|стоим)\D{0,50}$',before,re.I):role='цена/затраты/зарплата — не доход автора'
  if trust:
   if re.search(r'(?:All-time revenue|MRR|Revenue \(30d\)|in the last 30 days)\D{0,30}$',before,re.I):role='метрика реестра'
   if re.search(r'(?:Pricing|/mo|price)',q,re.I) and 'метрика' not in role:role='цена продукта — не заработок'
  money.append({'value_text':m.group(0),'quote':q,'role':role})
 money=money[:20]
 outcome=None
 # Only TrustMRR has robust machine-readable outcome. Social text negatives
 # and profit labels are stored as hints, not automatically assigned.
 ev='X' if promo else 'C';ev_reason='Кандидат правил: личное действие + ИИ + коммерческий контекст; достоверность не проверена.'
 financial=None
 if trust:
  mm=re.search(r'All-time revenue\s*([$€£₽]\s?[\d,.]+[kKmM]?)',t,re.I)
  mr=re.search(r'\bMRR\s*([$€£₽]\s?[\d,.]+[kKmM]?)',t,re.I)
  verified=bool(re.search(r'Revenue is verified with .{1,70} API key',t,re.I))
  financial={'all_time_revenue':mm.group(1) if mm else None,'mrr':mr.group(1) if mr else None,'verification_quote':(re.search(r'Revenue is verified with .{1,70}?API key',t,re.I).group(0) if verified else None),'last_updated_quote':(re.search(r'Last updated:.{0,65}',t).group(0) if 'Last updated:' in t else None)}
  if mm:
   raw=mm.group(1)[1:].replace(',','')
   try:val=float(re.sub('[kKmM]','',raw));outcome='ноль' if val==0 else 'есть выручка; прибыль неизвестна'
   except Exception:pass
  if verified and outcome=='есть выручка; прибыль неизвестна':ev='A';ev_reason='Публичная карточка реестра утверждает проверку выручки через платёжный API; независимый аудит/вывод денег не проверен.'
  elif verified:ev_reason='Подключён платёжный API, но платежи/положительная выручка не показаны.'

 if trust and h.get('financial_raw'):
  financial=h['financial_raw'].copy()
  financial['revenue_last_synced_msk']=None
  sync=financial.get('last_updated_quote'); stale=None
  if sync:
   try:
    dt=datetime.datetime.fromisoformat(sync.replace('Z','+00:00'))
    financial['revenue_last_synced_msk']=dt.astimezone(datetime.timezone(datetime.timedelta(hours=3))).isoformat()
    stale=(datetime.datetime.now(datetime.timezone.utc)-dt).days>30
   except Exception:pass
  financial['sync_older_than_30d']=stale
  raw=financial.get('all_time_revenue') or financial.get('revenue_30d')
  outcome=None
  if raw and AMOUNT.search(raw):
   try:
    val=float(re.sub(r'[^0-9.]','',raw));outcome='ноль' if val==0 else 'есть выручка; прибыль неизвестна'
   except Exception:pass
  ev='A' if financial.get('verification_quote') and outcome=='есть выручка; прибыль неизвестна' and stale is not True else 'C'
  ev_reason=('Публичная карточка реестра: положительная выручка, подключён платёжный провайдер; это не аудит прибыли и не выплата владельцу.' if ev=='A' else 'Данные реестра без подтверждённой положительной выручки либо с давней синхронизацией; не доказательство заработка.')
  money=[]
  for quote in h.get('metric_quotes',[]):
   for m in AMOUNT.finditer(quote):money.append({'value_text':m.group(0),'quote':quote,'role':'цена продукта — не заработок' if 'Pricing' in quote else 'метрика реестра'})
  claim=(h.get('description') or t[:650])
 # Don't infer an income mechanism, detailed niche, human review or feasibility
 # where the source did not state it. Category is an explicitly heuristic tag.
 language=h.get('lang') or ('ru' if re.search('[а-яА-Я]',t) else 'zh' if re.search('[\u4e00-\u9fff]',t) else 'en')
 categories=cat(t)
 income_mechanism=None
 if re.search(r'\bsubscription|\bMRR|/mo\b|подписк',claim,re.I):income_mechanism='подписка (маркер в источнике)'
 elif re.search(r'\bfreelan|\bclients?|\bFiverr|\bUpwork|фриланс|клиент',claim,re.I):income_mechanism='услуги/клиентская работа (маркер в источнике)'
 elif re.search(r'\bsales?|\bsold|продаж',claim,re.I):income_mechanism='продажи (формат не установлен)'
 return {'id':hashlib.sha256(canonical(h['url']).encode()).hexdigest()[:16],'url':canonical(h['url']),'date':h.get('date'),'source':h['source'],'author_handle':h.get('author_handle'),'language':language,'what_did':h.get('title') or claim[:180],'income_mechanism':income_mechanism,'ai_tools':tools or None,'ai_tools_scope':'упоминания в исходном тексте; фактическое использование не подтверждено','claimed_amounts':money or None,'financial_metrics':financial,'result':outcome,'advertising_or_course':True if trust or promo else None,'explicit_course_promo_detected':True if promo else None,'evidence_level':ev,'evidence_reason':ev_reason,'niche':categories,'niche_is_heuristic':True,'non_obvious':None,'yuri_fit':None,'video_excluded':True if categories.startswith('Видео') else None,'ai_does_human_controls':None,'record_type':'реестр проекта' if trust else 'машинный кандидат: опыт/попытка монетизации','review_status':'не проверено человеком','claim_quote':claim,'source_text':t,'source_text_scope':h.get('raw_kind'),'related_urls':[],'project_url':h.get('project_url') or h.get('external_url'),'classification_version':'rules-v1'},None

def load():
 rows={};raw_count=0;counts=collections.Counter()
 for line in (ROOT/'raw.jsonl').open():
  try:h=json.loads(line)
  except Exception:continue
  raw_count+=1;counts[h['source']]+=1;key=canonical(h['url'])
  if key not in rows or len(h.get('text') or '')>len(rows[key].get('text') or ''):rows[key]=h
 return rows,raw_count,counts
if __name__=='__main__':
 rows,n,source=load();out=[];reject=collections.Counter()
 for h in rows.values():
  r,why=classify(h)
  if r:out.append(r)
  else:reject[why]+=1
 # Approximate dedup via normalized word shingle signatures. Bucket by author
 # plus first 35 informative tokens, then Jaccard on 5-word shingles.
 seen_text={};groups=collections.defaultdict(list);dedup=[]
 for r in out:
  norm=re.sub(r'https?://\S+','',r['source_text'].lower());norm=re.sub(r'[^\w\s]',' ',norm);words=norm.split()
  digest=hashlib.sha256(' '.join(words).encode()).hexdigest()
  if digest in seen_text:
   seen_text[digest]['related_urls'].append(r['url']);continue
  # Compare within same author, or within a prefix bucket. Never merge all
  # stories of an author just because it is the same author.
  key=(r['source'],r['author_handle'] or ' '.join(words[:12]));grams=set(' '.join(words[i:i+5]) for i in range(max(0,len(words)-4)))
  duplicate=None
  for prior,pg in groups[key]:
   if grams and pg and len(grams&pg)/len(grams|pg)>.82:duplicate=prior;break
  if duplicate:duplicate['related_urls'].append(r['url']);continue
  groups[key].append((r,grams));seen_text[digest]=r;dedup.append(r)
 with (ROOT/'classified.jsonl').open('w') as f:
  for r in dedup:f.write(json.dumps(r,ensure_ascii=False)+'\n')
 stat={'raw_posts':n,'raw_sources':source,'raw_unique_urls':len(rows),'rule_matches':len(out),'unique_rule_matches':len(dedup),'rejections':reject,'sources':collections.Counter(x['source'] for x in dedup),'evidence':collections.Counter(x['evidence_level'] for x in dedup)}
 (ROOT/'stats.json').write_text(json.dumps(stat,ensure_ascii=False,indent=2));print(json.dumps(stat,ensure_ascii=False))
 random.seed(20261112)
 # Fixed-size stratified audit: 30 social candidates + 20 payment cards.
 social=[r for r in dedup if r['source']!='TrustMRR'];trust=[r for r in dedup if r['source']=='TrustMRR']
 sample=random.sample(social,min(30,len(social)))+random.sample(trust,min(20,len(trust)))
 (ROOT/'audit-sample.json').write_text(json.dumps(sample,ensure_ascii=False))
 with (ROOT/'audit-review.txt').open('w') as f:
  for i,r in enumerate(sample,1):f.write(f"{i}. {r['id']} | {r['source']} | {r['url']}\n{r['claim_quote'][:650]}\n\n")
