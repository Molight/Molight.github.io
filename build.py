from pathlib import Path as P
import json,html,re,shutil,datetime,sys
from urllib.parse import urlparse,unquote
from xml.etree import ElementTree as ET
from portal.lattice import draw
base='https://molight.github.io'
out=P('_site')
def read(name):return json.loads(P('content/'+name+'.json').read_text(encoding='utf8'))
def put(path,data):
 p=out/path.strip('/')
 if path.endswith('/'):p=p/'index.html'
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(data,encoding='utf8')
def e(s):return html.escape(str(s),quote=True)
def check(x,msg):
 if not x:raise ValueError(msg)
def link(url):
 u=urlparse(url)
 check((u.scheme=='https' and u.netloc) or (url.startswith('/media/') and '..' not in url and not u.netloc),url)
 return e(url)
topics=read('topics')
fields={t[0]:t for t in topics}
summaries=read('summaries')
check(fields.keys()==summaries.keys() and all(len(pair)==2 and all(pair) for pair in summaries.values()),'Check bilingual home summaries')
cats=read('categories')
social=read('social')
data=sorted(read('records'),key=lambda x:x['date'],reverse=True)
states={'publications':['Preprint','Under Review','Accepted','Published'],'software':['Concept','In Development','Experimental','Validated','Released']}
ids=set()
for r in data:
 i=r['id'];sec=r['section']
 check(re.fullmatch('[a-z0-9-]+',i) and i not in ids and i not in fields,i)
 ids.add(i)
 check(r['approved'] is True and r['source'].strip() and r['category'] in cats[sec],i)
 check(r['topics'] and set(r['topics'])<=fields.keys() and any(r['title'].values() if isinstance(r['title'],dict) else [r['title']]),i)
 check(re.fullmatch(r'\d{4}(-\d\d-\d\d)?',r['date']),i)
 datetime.date.fromisoformat(r['date'] if len(r['date'])>4 else r['date']+'-01-01')
 if sec in states:check(r['status'] in states[sec],i)
 if sec=='publications':
  check(r['authors'] and (r['category']!='Preprints' or r['status']!='Published') and (r['status']!='Preprint' or r['category']=='Preprints'),i)
 if sec=='software' and r['status']=='Validated':check(r.get('validation'),i)
 for u in list(r['links'].values())+[r.get('image'),r.get('animation')]:
  if u:link(u)
 if r.get('image') or r.get('animation'):check(r.get('alt'),i)
for r in data:check(set(r.get('related',[]))<=ids,r['id'])
# Academic Profile keeps its own complete publication archive.
data=[r for r in data if r['section']!='publications' or r.get('portal') is True]
if out.exists():
 check((out/'.generated').exists() and not out.is_symlink(),'Use a clean _site directory')
 shutil.rmtree(out)
put('.generated','Molight')
shutil.copytree('homepage/academic',out/'academic')
for file in ['profile.jpg','favicon.svg','style.css','app.js']:shutil.copy(out/'academic'/file,out/file)
for file in ['mark.svg','portal.css','portal.js','surface.webp','symbols.svg']:shutil.copy('portal/'+file,out/file)
for r in data:
 for u in [*r['links'].values(),r.get('image'),r.get('animation')]:
  if u and u.startswith('/media/'):
   src=P(u[1:])
   check(src.resolve().is_relative_to(P('media').resolve()) and src.suffix.lower() in ('.png','.jpg','.jpeg','.gif','.webp','.mp4','.webm','.pdf') and not src.is_symlink(),u)
   (out/src).parent.mkdir(parents=True,exist_ok=True)
   shutil.copy(src,out/src)
put('lattice.svg',draw())
put('talks/',(out/'academic/talks/index.html').read_text(encoding='utf8').replace('../index.html','/academic/index.html').replace('../style.css','/academic/style.css').replace('../app.js','/academic/app.js'))
for slug,anchor in read('redirects').items():
 check(re.fullmatch('[a-z0-9-]+',slug) and f'id="{anchor}"' in (out/'talks/index.html').read_text(encoding='utf8'),slug)
 put('talks/'+slug+'/',f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=/talks/#{anchor}"><a href="/talks/#{anchor}">View talk</a>')
nav={'':('Home','首页'),'research':('Research','科学研究'),'publications':('Publications','科研论文'),'software':('Software & Models','软件与模型'),'reports':('Technical Reports','技术报告'),'insights':('Insights','科研洞察'),'collaboration':('Collaboration','科研合作'),'academic':('Academic Profile','学术名片')}
urls=['/academic/','/academic/publications/','/academic/talks/']
def tr(a,b):return b if zh else a
def loc(x):
 if isinstance(x,dict):return x.get(lang) or x.get('en') or x.get('zh') or ''
 return x
def url(key,z=None):
 return ('/zh/' if (zh if z is None else z) and key!='academic' else '/')+(key+'/' if key else '')
def A(key,label):return f'<a href="{url(key)}">{e(label)} ↗</a>'
def item(r):return r['section']+'/'+r['id']
def title(r):return e(loc(r['title']))
def section(name,body,action=''):return f'<section><div class="heading"><h2>{e(name)}</h2>{action}</div>{body}</section>'
def card(r):
 meta=' · '.join(filter(None,[r.get('journal',r['category']),r.get('status'),r.get('version')]))
 pic=f'<img src="{link(r["image"])}" alt="{e(loc(r["alt"]))}">' if r.get('image') else ''
 authors=e(r.get('authors',''))
 hay=e(json.dumps([r['title'],r.get('summary'),r['keywords'],r.get('authors'),r.get('links'),meta],ensure_ascii=False))
 return f"""<article data-search="{hay}" data-kind="{e(r['category'])}" data-year="{r['date'][:4]}" data-area="{' '.join(r['topics'])}" data-status="{e(r.get('status',''))}">
 <time>{r['date']}</time><div>{pic}<small>{e(meta)}</small><h3><a href="{url(item(r))}">{title(r)}</a></h3><p>{authors}</p></div><span>↗</span></article>"""
def listing(rows):return ''.join(map(card,rows))
def topic(t,n):
 return f'<a class="topic" href="{url("research/"+t[0])}"><b>0{n}</b><div><h3>{e(t[1+zh])}</h3><p>{e(t[3+zh])}</p></div><span>↗</span></a>'
def areas():return ''.join(topic(t,n) for n,t in enumerate(topics,1))
# Only the homepage uses a fixed phrase break. Keep the original titles in topics.json.
home_breaks={
 'atoms':('Atomistic','原子尺度'),
 'methods':('Computational','计算方法'),
 'potentials':('Machine Learning','机器学习'),
 'experiments':('Experiment-driven','实验驱动的'),
 'ai':('AI','人工智能'),
}
def home_topic(t):
 code=t[0]
 first=home_breaks[code][zh]
 label=t[1+zh]
 second=label.removeprefix(first).strip()
 check(label.startswith(first) and second, 'Review homepage line break for '+code)
 return f"""<a class="topic" href="{url('research/'+code)}">
   <svg class="glyph" aria-hidden="true" viewBox="0 0 64 56"><use href="/symbols.svg?v=areas2#{code}"/></svg>
   <h3 aria-label="{e(label)}">{e(first)}<br>{e(second)}</h3>
   <p>{e(summaries[code][zh])}</p>
   <svg class="arrow" aria-hidden="true" viewBox="0 0 24 24"><path d="M4 20 20 4M6 4h14v14"/></svg>
 </a>"""
def page(key,name,body,desc='',image=''):
 path=url(key)
 urls.append(path)
 desc=e(desc or intro)
 tab=key.split('/')[0]
 links=''.join(f'<a href="{url(k)}" class="{"active" if tab==k else ""}">{e(v[zh])}{" ↗" if k=="academic" else ""}</a>' for k,v in nav.items())
 socials=''.join(f'<a href="{link(v)}">{e(k)} ↗</a>' for k,v in social.items() if v)
 name=e(name)
 share=image or '/lattice.svg'
 if share.startswith('/'):share=base+share
 put(path,f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
 <title>{name} · Molight</title><meta name="description" content="{desc}"><link rel="canonical" href="{base+path}">
 <link rel="alternate" hreflang="en" href="{base+url(key,False)}"><link rel="alternate" hreflang="zh" href="{base+url(key,True)}">
 <meta property="og:title" content="{name} · Molight"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:url" content="{base+path}"><meta property="og:image" content="{e(share)}">
 <link rel="alternate" type="application/rss+xml" href="/feed.xml"><link rel="icon" href="/mark.svg?v=atoms"><link rel="stylesheet" href="/portal.css?v=surface1"><script defer src="/portal.js"></script></head>
 <body class="{'front' if not key else 'detail'}"><header><div class="wrap bar"><a href="{url('')}" class="brand"><img src="/mark.svg?v=atoms" alt="">Molight</a><nav id="nav">{links}</nav><a class="lang" href="{url(key,not zh)}">{tr('中文','EN')}</a><button aria-controls="nav" aria-expanded="false">{tr('Menu','菜单')} ☰</button></div></header>
 <main>{body}</main><footer><div class="wrap"><a href="{url('')}">Molight · Modeling Light</a>{socials}<a href="mailto:yibindong@sdu.edu.cn">yibindong@sdu.edu.cn</a></div></footer></body></html>""")
def head(name,desc='',parent=''):
 return f'<div class="wrap inner">'+(A(parent,nav[parent][zh]) if parent else '')+f'<h1>{e(name)}</h1><p class="intro">{e(desc)}</p>'
def select(key,label,pairs):
 return f'<select aria-label="{label}" data-filter="{key}"><option value="">{label}</option>'+''.join(f'<option value="{e(k)}">{e(v)}</option>' for k,v in pairs)+'</select>'
for zh in [False,True]:
 lang=tr('en','zh')
 intro=tr('Molight is Yibin Dong’s research portal for computational materials science, multiscale modeling and AI.','模拟之光是董怡斌的个人科研门户，聚焦计算材料科学、多尺度模拟与科学智能。')
 home=f"""<div class="cover">
   <figure><img src="/surface.webp" width="2240" height="1280" fetchpriority="high" alt="{tr('Schematic of a curved atomic lattice','弯曲晶格示意图')}">
   </figure>
   <div class="wrap cover-copy">
     <div class="eyebrow">{tr('Modeling Light','Modeling Light · 模拟之光')}</div>
     <h1>MOLIGHT</h1>
     <p class="motto">{tr('Illuminating the Unknown<br>through Modeling.','以模拟之光，照亮未知。')}</p>
   </div>
 </div>
 <section class="wrap directions" id="directions" aria-labelledby="areas-title">
   <div class="directions-title"><h2 id="areas-title">{tr('Research areas','研究方向')}</h2><p>{tr('From Atoms to Applications.','从原子到应用。')}</p></div>
   <div class="areas">{''.join(home_topic(t) for t in topics)}</div>
 </section>"""
 page('',tr('Modeling Light','模拟之光'),home,image='/surface.webp')
 page('research',nav['research'][zh],head(nav['research'][zh])+areas()+'</div>')
 # Multiscale modeling now belongs to computational methods. Keep old bookmarks working.
 methods_url=url('research/methods')
 put(url('research/scales'),f'<!doctype html><html lang="{lang}"><meta charset="utf-8"><title>{e(fields["methods"][1+zh])}</title><link rel="canonical" href="{base+methods_url}"><meta http-equiv="refresh" content="0;url={methods_url}">{A("research/methods",fields["methods"][1+zh])}</html>')
 for t in topics:
  rows=[r for r in data if t[0] in r['topics']]
  page('research/'+t[0],t[1+zh],head(t[1+zh],t[3+zh],'research')+section(tr('Related work','相关成果'),listing(rows) or A('collaboration',tr('Discuss this research direction','探讨这一研究方向')),A('publications',nav['publications'][zh]))+'</div>',t[3+zh])
 empty={'software':tr('This catalogue will document research software, algorithms and interatomic potentials, including versions, licenses and validation cases. No public releases are listed yet.','本栏目将记录科研软件、算法与原子间势的版本、许可和验证案例。目前暂无公开项目。'),
 'reports':tr('Technical reviews and annual reports will appear here. Conference presentations and posters are available in the academic archive.','本栏目用于发布技术调研和年度报告。会议报告与海报请查阅学术档案。'),
 'insights':tr('Research notes on atomic mechanisms, modeling across scales and the role of AI in materials science. No articles have been posted yet.','从原子机制到跨尺度建模，探讨人工智能在材料研究中的作用。目前暂无公开文章。')}
 for sec,options in cats.items():
  rows=[r for r in data if r['section']==sec]
  name=nav[sec][zh]
  if sec=='publications':name=tr('Selected publications','代表性论文')
  body=head(name)
  if sec=='publications' and len(rows)<=2:
   body+=listing(rows)
  elif rows:
   filters='<input type="search" aria-label="Search" placeholder="'+tr('Search titles, authors, keywords…','搜索标题、作者、关键词…')+'">'
   filters+=select('kind',tr('All types','所有分类'),[(k,k) for k in options])
   filters+=select('year',tr('All years','所有年份'),[(y,y) for y in sorted({r['date'][:4] for r in rows},reverse=True)])
   filters+=select('area',tr('All research areas','全部研究方向'),[(t[0],t[1+zh]) for t in topics])
   if sec in states:filters+=select('status',tr('All statuses','所有状态'),[(s,s) for s in states[sec]])
   body+='<div class="filters">'+filters+'</div><output aria-live="polite"></output>'+listing(rows)
  else:
   body+='<p class="intro">'+empty.get(sec,'')+'</p>'
   if sec=='insights':body+='<p>'+ ' · '.join(['原子世界','跨越尺度','科学智能','未来材料','科研思想'] if zh else options)+'</p>'
   body+=A('research',nav['research'][zh])
  if sec=='publications':
   body+=f'<p><a href="/academic/publications/">{tr("Full publication list","完整论文列表")} ↗</a></p>'
  if sec=='reports':body+=f'<p><a href="/academic/talks/">{tr("Conference talks & posters","会议报告与海报")} ↗</a></p>'
  page(sec,name,body+'</div>',empty.get(sec,'') if not rows else name+' · Molight')
 for r in data:
  name=loc(r['title'])
  body=head(name,' · '.join(filter(None,[r['date'],r.get('journal'),r['category'],r.get('status')])),r['section'])
  body+='<p>'+e(r.get('authors',''))+'</p><p class="tags">'+' '.join(A('research/'+k,fields[k][1+zh]) for k in r['topics'])+'</p><p>'+e(' · '.join(r['keywords']))+'</p>'
  if r.get('image'):body+=f'<img class="media" src="{link(r["image"])}" alt="{e(loc(r["alt"]))}">'
  if r.get('animation'):body+=f'<video controls class="media" aria-label="{e(loc(r["alt"]))}" src="{link(r["animation"])}"></video>'
  for key,en,cn in [('summary','Summary','摘要'),('body','Full text','正文'),('principle','Method','技术原理'),('applications','Applications','应用'),('validation','Validation','验证案例'),('version','Version','版本'),('license','License','许可'),('history','Version history','版本记录'),('references','References','参考资料')]:
   value=r.get(key)
   if value and loc(value):body+=section(tr(en,cn),'<p class="prose">'+e('\n'.join(value) if isinstance(value,list) else loc(value))+'</p>')
  body+='<div class="tags">'+''.join(f'<a href="{link(v)}" '+('download ' if k=='PDF' and v.startswith('/') else '')+f'>{e(k)} ↗</a>' for k,v in r['links'].items() if v)+'</div>'
  if r.get('related'):body+=section(tr('Related work','相关成果'),listing([q for q in data if q['id'] in r['related']]))
  page(item(r),name,body+'</div>',loc(r.get('summary')) or name,r.get('image'))
 name=nav['collaboration'][zh]
 body=head(name,tr('What changes in the material, under which conditions, and how is it measured? These three questions are a starting point for a joint study.','材料发生了什么变化？变化出现在什么条件下？如何测量？我们可以从这三个问题开始讨论合作。'))
 body+=section(tr('Published work','已有研究'),'<p>'+tr('These studies examine how phase transformations and periodic interface structures affect radiation resistance.','这两项研究探讨相变和周期性界面结构如何影响材料的抗辐照性能。')+'</p>'+listing([r for r in data if r['id'] in ('paper-1','paper-2')]))
 body+=section(tr('Current research','正在研究'),'<p>'+tr('Linking defect evolution to multiscale predictions of mechanical behavior and evaluating machine learning potentials for changing atomic environments.','研究如何从缺陷演化跨尺度预测力学行为，以及如何评估机器学习势在不同原子环境中的可靠性。')+'</p>')
 body+=section(tr('Open questions for collaboration','合作设想'),'<p>'+tr('Can diffusion explain high-temperature corrosion or degradation in extreme environments? Can AI-assisted screening narrow the experimental search? Potential projects include developing simulation methods and reproducible research software for these questions.','扩散能否解释高温腐蚀或极端环境下的退化？能否用人工智能辅助材料筛选，缩小实验范围？欢迎围绕这些问题共同开发计算方法和可复现的科研软件。')+'</p><a href="mailto:yibindong@sdu.edu.cn">yibindong@sdu.edu.cn ↗</a>')
 page('collaboration',name,body+'</div>')
zh=False;lang='en'
put('sitemap.xml','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+base+x+'</loc></url>' for x in urls)+'</urlset>')
put('robots.txt','User-agent: *\nAllow: /\nSitemap: '+base+'/sitemap.xml')
put('feed.xml','<rss version="2.0"><channel><title>Molight</title><link>'+base+'/</link><description>Modeling Light</description>'+''.join(f'<item><title>{title(r)}</title><link>{base+url(item(r))}</link><guid>{base+url(item(r))}</guid><description>{e(r["date"]+" · "+r["category"]+" · "+r.get("status",""))}</description></item>' for r in data)+'</channel></rss>')
for xml in ['feed.xml','sitemap.xml','lattice.svg']:ET.parse(out/xml)
for p in out.rglob('*.html'):
 s=p.read_text(encoding='utf8')
 for ref in re.findall(r'(?:href|src)="([^"]+)"',s):
  u=urlparse(html.unescape(ref))
  if u.scheme:continue
  dest=(out/u.path[1:] if ref.startswith('/') else p.parent/u.path if u.path else p).resolve()
  check(dest.is_relative_to(out.resolve()),ref)
  if dest.is_dir():dest=dest/'index.html'
  check(dest.is_file(),(p,ref))
  if u.fragment:check('id="'+u.fragment+'"' in dest.read_text(encoding='utf8'),(p,ref))
print('PASS',len(urls),'canonical pages,',len(data),'records, internal links, resources, fragments, sitemap and RSS')
