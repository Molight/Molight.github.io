from playwright.sync_api import sync_playwright
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
import json
u='http://127.0.0.1:8787'
topics=json.loads(Path('content/topics.json').read_text(encoding='utf8'))
records=json.loads(Path('content/records.json').read_text(encoding='utf8'))
features=json.loads(Path('content/features.json').read_text(encoding='utf8'))
log_rows=sorted((r for r in records if r['section']=='insights'),key=lambda r:r['date'],reverse=True)
assert [row[0] for row in topics]==['atoms','methods','potentials','experiments','ai']
paths=[urlsplit(loc.text).path for loc in ET.parse('_site/sitemap.xml').iterfind('.//{*}loc')]
portal=[path for path in paths if not path.startswith('/academic/')]
assert '/' in portal and '/zh/' in portal and len(portal)==len(set(portal))

def shared_layout(page):
 # Body lengths differ, so compare footer positions relative to the footer itself.
 return page.evaluate('''() => {
  const region=(tag,selector)=>{
   const root=document.querySelector(tag), top=root.getBoundingClientRect().top
   return [root,...root.querySelectorAll(selector)].map(el=>{
    const {x,y,width,height}=el.getBoundingClientRect(), style=getComputedStyle(el)
    const border=style.borderBottomWidth==='0px' ? null : style.borderBottom
    return [x,y-top,width,height,style.backgroundColor,border,style.fontSize]
   })
  }
  return [region('header','.bar,.brand,.brand img,nav,nav a,.lang,button'),
          getComputedStyle(document.querySelector('nav .active')).color,
          region('footer','.wrap,a')]
 }''')
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge')
 p=b.new_page(reduced_motion='reduce')
 errors=[]
 p.on('pageerror',lambda err:errors.append(str(err)))
 p.on('response',lambda r:errors.append(r.url) if r.status>=400 else None)
 p.goto(u+'/')
 entry=p.locator('dialog.entrance')
 logo=p.get_by_role('button',name='Enter Molight')
 assert entry.is_visible() and logo.evaluate('el=>el===document.activeElement')
 assert entry.locator('#wordmark').text_content().strip()=='MOLIGHT'
 assert entry.locator('#wordmark path').count()==7
 assert p.locator('.motto').inner_text().split()==['Illuminating','the','Unknown','through','Modeling.']
 assert logo.locator('img').evaluate('el=>el.naturalWidth>0')
 for w,h in [(1440,900),(653,729),(390,844),(320,560),(740,320)]:
  p.set_viewport_size(dict(width=w,height=h))
  assert entry.evaluate('el=>el.scrollWidth===innerWidth && el.scrollHeight<=innerHeight'),(w,h)
  box=logo.locator('.enter').bounding_box()
  assert abs(box['x']+box['width']/2-w/2)<1
  word=entry.locator('#wordmark svg').bounding_box()
  assert abs(word['x']+word['width']/2-w/2)<1 and word['x']>=24
  assert word['y']>box['y']+box['height'] and word['y']+word['height']<h
  p.screenshot(path=f'../outputs/entrance{w}.png')
 assert logo.locator('.enter-prompt').is_visible()
 logo.locator('#wordmark').click()
 assert not entry.is_visible()
 p.wait_for_function("document.activeElement.matches('.brand')")
 p.reload()
 assert not entry.is_visible()
 for action in ['tap','Enter','Space']:
  q=b.new_page(has_touch=True,viewport=dict(width=390,height=844))
  q.on('pageerror',lambda err:errors.append(str(err)))
  q.goto(u+'/zh/')
  trigger=q.get_by_role('button',name='进入模拟之光')
  assert trigger.is_visible()
  assert q.get_by_role('dialog',name='MOLIGHT',exact=True).is_visible()
  if action=='tap':trigger.locator('.enter-prompt').tap()
  else:q.keyboard.press(action)
  q.locator('.entrance').wait_for(state='hidden',timeout=2500)
  q.locator('.lang').click()
  assert q.url==u+'/' and not q.locator('.entrance').is_visible()
  q.close()
 q=b.new_page()
 q.goto(u+'/#directions')
 assert not q.locator('.entrance').is_visible()
 q.goto(u+'/research/')
 q.locator('.brand').click()
 assert q.url==u+'/' and not q.locator('.entrance').is_visible()
 q.close()
 q=b.new_page(reduced_motion='reduce')
 q.add_init_script("Object.defineProperty(window,'sessionStorage',{get(){throw new Error('Storage unavailable')}})")
 q.on('pageerror',lambda err:errors.append(str(err)))
 q.goto(u+'/')
 q.get_by_role('button',name='Enter Molight').click(timeout=3000)
 assert not q.locator('.entrance').is_visible()
 q.locator('.lang').click()
 assert q.url==u+'/zh/' and not q.locator('.entrance').is_visible()
 q.close()
 q=b.new_page(java_script_enabled=False)
 q.goto(u+'/')
 assert not q.locator('dialog').is_visible() and q.locator('.areas .topic').first.is_visible()
 q.close()
 print('PASS English and Chinese entrance, 5 viewport sizes, mouse, touch, keyboard, reload, language switch, direct link, return, blocked storage, no JS',flush=True)
 for w in [1440,653,390]:
  p.set_viewport_size(dict(width=w,height=920))
  headers={}
  home_icons={}
  for path in sorted(paths):
   p.goto(u+path)
   if not path.startswith('/academic/'):
    prefix='/zh/' if path.startswith('/zh/') else '/'
    log_title='科研日志' if prefix=='/zh/' else 'Research Log'
    brand=p.locator('header .brand')
    assert not brand.text_content().strip() and brand.locator('img').evaluate('img=>img.naturalWidth>0'),path
    assert brand.get_attribute('href')==prefix and brand.get_attribute('aria-label')
    footer=p.locator('footer')
    assert 'Molight · Modeling Light' not in footer.inner_text()
    assert not footer.locator(f'a[href="{prefix}"]').count()
    assert footer.locator('a[href="https://github.com/Molight"],a[href="mailto:yibindong@sdu.edu.cn"]').count()==2
    geometry=shared_layout(p)
    if path==prefix:headers[prefix]=geometry
    assert geometry==headers[prefix],(path,w,geometry,headers[prefix])
    section=path.removeprefix(prefix).split('/')[0]
    assert p.locator('nav .active').get_attribute('href')==(prefix+section+'/' if section else prefix)
    assert p.locator('nav a').first.evaluate('el=>parseFloat(getComputedStyle(el).fontSize)')>=17
    assert p.locator('nav a').evaluate_all('els=>els.map(a=>a.pathname)')==[prefix+s for s in ('','research/','publications/','software/','insights/')]+['/academic/']
    assert p.locator(f'nav a[href="{prefix}insights/"]').text_content()==log_title
    if path in (prefix,prefix+'research/'):
     icons=p.locator('main .topic').evaluate_all('''links=>links.map(a=>{
      const icon=a.querySelector('.glyph'),use=icon.querySelector('use')
      const {width,height}=icon.getBBox()
      return [a.pathname,use.getAttribute('href'),a.querySelectorAll('.glyph').length,width>0 && height>0]
     })''')
     assert len(icons)==5 and all(n==1 and drawn and ref.endswith('#'+row[0]) for (_,ref,n,drawn),row in zip(icons,topics)),(path,icons)
     if path==prefix:home_icons[prefix]=icons
     else:
      assert icons==home_icons[prefix],(path,icons)
      assert not p.locator('main .topic b').count()
      assert p.locator('main .topic p').all_text_contents()==[row[3+(prefix=='/zh/')] for row in topics]
      assert p.locator('main .topic').evaluate_all('''links=>links.every(a=>{
       const [icon,title,arrow]=['.glyph','h3','.arrow'].map(s=>a.querySelector(s).getBoundingClientRect())
       return icon.right<title.left && title.right<arrow.left && icon.top<title.bottom && icon.bottom>title.top
      })'''),(path,w)
    if path==prefix+'insights/':
     assert p.locator('main h1').inner_text()==log_title and p.title()==log_title+' · Molight'
     assert not p.locator('main select,main input,main .filters,main [data-kind]').count()
     assert p.locator('main article time').all_text_contents()==[r['date'] for r in log_rows]
     assert p.locator('main article a').evaluate_all('els=>els.map(a=>a.pathname)')==[path+r['id']+'/' for r in log_rows]
     if not log_rows:
      assert list(filter(None,p.locator('main').inner_text().splitlines()))==[log_title,'目前暂无公开日志。' if prefix=='/zh/' else 'No entries have been published yet.']
   if path in ('/', '/zh/'):
    assert p.locator('.cover h1').text_content()=='MOLIGHT'
    origin=p.locator('.cover h1 + .name-origin span')
    assert origin.text_content()=='Modeling Light'
    assert origin.locator('b').all_text_contents()==['Mo','Light']
    assert origin.evaluate('''el=>{
     const [mo,light]=el.querySelectorAll('b')
     return getComputedStyle(mo).color===getComputedStyle(light).color &&
            getComputedStyle(mo).color!==getComputedStyle(el).color
    }''')
    assert p.locator('.cover .bio').count()==0
    assert p.locator('main .topic').count()==5
    assert p.locator('main article').count()==0
    assert p.locator('main section').count()==1
    assert p.locator('.cover img').evaluate('img=>img.naturalWidth>0')
    assert p.locator('.areas .glyph').evaluate_all('els=>els.length===5 && els.every(el=>el.getBBox().width>0)')
    assert p.locator('footer a[href="/academic/"],footer a[href="/feed.xml"]').count()==0
    assert p.locator('.areas h3').first.bounding_box()['y'] < 900
   if path in ('/research/','/zh/research/'):
    p.screenshot(path='../outputs/'+('zh-' if path.startswith('/zh/') else '')+f'research{w}.png',full_page=True)
   if path=="/":p.screenshot(path=f"../outputs/cover{w}.png")
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,path)
   if path in ['/','/zh/','/academic/','/publications/']:
    p.screenshot(path='../outputs/'+(path.strip('/') or 'home')+str(w)+'.png',full_page=True)
   if path=='/':
    if w==390:
     p.locator('button[aria-controls="nav"]').click()
     assert p.locator('nav').is_visible()
    p.locator('.lang').click()
    assert p.url==u+'/zh/'
   if path in ['/publications/','/zh/publications/']:
    assert p.locator('article').count()==2
    assert [el.inner_text() for el in p.locator('article small').all()]==['Nature Communications · Published','Acta Materialia · Published']
    p.locator('main a[href="/academic/publications/"]').click()
    p.wait_for_url(u+'/academic/publications/')
    assert p.locator('.paper').count()==8
   if '/publications/paper-' in path:
    ref=path.split('/')[-2]
    record=next(r for r in records if r['id']==ref)
    assert p.locator('main h1').inner_text()==record['title']
    assert record['authors'] in p.locator('main').inner_text()
    assert p.locator('main a[href^="https://doi.org/"]').get_attribute('href')==record['links']['DOI']
    assert not p.locator('main figure,main img,.contribution').count()
   if p.locator('.feature').count():
    assert p.locator('.feature-art img').evaluate('el=>el.naturalWidth>0 && el.alt.length>0')
    assert p.locator('.discussion h2').count()==2
   if path=='/academic/publications/':
    expected={r['links']['DOI'] for r in records if r['section']=='publications' and r['id'] in {'paper-'+str(i) for i in range(1,9)}}
    actual=set(p.locator('.paper a[href^="https://doi.org/"]').evaluate_all('els=>els.map(a=>a.href)'))
    assert len(expected)==8 and expected<=actual
    p.get_by_role('button',name='2025').click()
    assert p.locator('.paper:visible').count()==2
    p.locator('#paper-search').fill('martensitic')
    assert p.locator('.paper:visible').count()==1
   if path=='/academic/':
    assert 'University of Helsinki' in p.inner_text('body')
    p.locator('a[href="/"]').first.click()
    assert p.url==u+'/'
 print(f'PASS shared header and footer on {len(portal)} portal pages at 1440, 653 and 390 px',flush=True)
 for path in ['/','/zh/']:
  p.goto(u+path)
  for width in [320,390,560,561,653,850,851,1080,1081,1152,1280,1440,1920]:
   p.set_viewport_size(dict(width=width,height=900))
   assert p.locator('.name-origin').evaluate('''el=>{
    const box=el.getBoundingClientRect()
    return box.top>=el.previousElementSibling.getBoundingClientRect().bottom &&
           box.bottom<=el.nextElementSibling.getBoundingClientRect().top &&
           el.scrollWidth<=el.clientWidth && box.height<=parseFloat(getComputedStyle(el).lineHeight)+1
   }'''),(width,path)
   sizes=p.locator('.areas .topic').evaluate_all('''cards=>cards.map(c=>{
    const h=c.querySelector('h3'), box=h.getBoundingClientRect()
    return [c.getBoundingClientRect().width,box.width,box.height/parseFloat(getComputedStyle(h).lineHeight),
            c.querySelector('p').getBoundingClientRect().top,h.scrollWidth-h.clientWidth]
   })''')
   assert len(sizes)==5 and all(abs(m[2]-2)<.02 and m[4]<=1 for m in sizes),(path,width,sizes)
   for k in ([0,1,3] if width>1080 else [0,1]):
    assert max(m[k] for m in sizes)-min(m[k] for m in sizes)<1,(path,width,sizes)
   if width in (1081,1440,1920):
    print(path,width,'card width, text width, lines, description y, overflow',sizes[0],flush=True)
   if width==653:p.screenshot(path='../outputs/'+('home' if path=='/' else 'zh')+'653.png',full_page=True)
  p.set_viewport_size(dict(width=653,height=729))
  p.goto(u+path)
  assert p.locator('.areas h3').first.bounding_box()['y'] < 650
  assert p.locator('.cover a,.cover button').count()==0
  for target in (path+'research/', '/academic/'):
   p.locator('button[aria-controls="nav"]').click()
   p.locator(f'nav a[href="{target}"]').click()
   p.wait_for_url(u+target)
   p.goto(u+path)
  zh=path=='/zh/'
  for j,row in enumerate(topics):
   code,label=row[0],row[1+zh]
   tile=p.locator('.areas .topic').nth(j)
   assert tile.locator('h3').get_attribute('aria-label')==label
   assert tile.locator('use').get_attribute('href').endswith('#'+code)
   tile.click()
   p.wait_for_url(u+path+'research/'+code+'/')
   assert p.locator('main h1').inner_text()==label
   assert p.locator('main .intro').inner_text()==features[code]['lead'][zh]!=row[3+zh]
   selected=[r for r in records if r.get('portal') and code in r['topics'] and r['section']=='publications']
   assert p.locator('main article h3 a').all_text_contents()==[r['title'] for r in selected]
   assert not p.locator('main article img').count()
   assert p.locator(f'main a[href="{path}publications/"]').count()==1
   assert p.locator('main section').count()==int(p.locator('main article').count()>0)
   assert p.locator('.lang').get_attribute('href')==('/' if zh else '/zh/')+'research/'+code+'/'
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(path,code)
   p.go_back()
  p.goto(u+path+'research/')
  assert p.locator('main .topic h3').all_text_contents()==[row[1+zh] for row in topics]
  assert p.locator('main .topic').evaluate_all('els=>els.map(a=>a.pathname)')==[path+'research/'+row[0]+'/' for row in topics]
  p.goto(u+path+'research/scales/')
  p.wait_for_url(u+path+'research/methods/',timeout=5000)
 for language in ('/zh/','/'):
  p.goto(u+language+'publications/')
  p.locator('main a[href="/academic/publications/"]').click()
  assert p.locator('.portal-return').get_attribute('href')==language
  p.locator('#profile-name').click()
  assert p.locator('.portal-return').get_attribute('href')==language
  assert p.locator('h3 a[data-portal]').evaluate_all('els=>els.map(el=>el.pathname)')==[language+'research/'+slug+'/' for slug in ('atoms','methods','ai')]
 for key in ['about','activity','research','publications','contact']:
  p.goto(u+'/#'+key)
  p.wait_for_url(u+'/academic/#'+key,timeout=5000)
  assert p.locator('#'+key).count()
 for slug,id in json.loads(Path('content/redirects.json').read_text()).items():
  p.goto(u+'/talks/'+slug)
  p.wait_for_url(u+'/talks/#'+id,timeout=4500)
  assert p.locator('#'+id).count()==1
 assert not errors,errors
 print(f'PASS {len(paths)*3} page checks, 13 home widths, both research lists, 10 direction links and details, language, navigation, selected papers, archive search/year, academic return, 2 multiscale redirects and 7 talk redirects')
 b.close()
