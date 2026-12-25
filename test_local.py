from playwright.sync_api import sync_playwright
from pathlib import Path
import json
u='http://127.0.0.1:8787'
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge')
 p=b.new_page(reduced_motion='reduce')
 errors=[]
 p.on('pageerror',lambda err:errors.append(str(err)))
 p.on('response',lambda r:errors.append(r.url) if r.status>=400 else None)
 for w in [1440,390]:
  p.set_viewport_size(dict(width=w,height=920))
  for path in ['/','/zh/','/academic/','/academic/publications/','/academic/talks/','/research/','/publications/','/reports/','/software/','/insights/','/collaboration/','/zh/publications/']:
   p.goto(u+path)
   if path in ('/', '/zh/'):
    assert p.locator('.cover .bio').count()==0
    assert p.locator('main .topic').count()==5
    assert p.locator('main article').count()==0
    assert p.locator('main section').count()==1
    assert p.locator('.cover img').evaluate('img=>img.naturalWidth>0')
    assert p.locator('.areas .glyph').evaluate_all('els=>els.length===5 && els.every(el=>el.getBBox().width>0)')
    assert p.locator('footer a[href="/academic/"],footer a[href="/feed.xml"]').count()==0
    assert p.locator('.areas h3').first.bounding_box()['y'] < 900
   if path=="/":p.screenshot(path=f"../outputs/cover{w}.png")
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,path)
   if path in ['/','/zh/','/academic/','/publications/']:
    p.screenshot(path='../outputs/'+(path.strip('/') or 'home')+str(w)+'.png',full_page=True)
   if path=='/':
    if w==390:
     p.locator('button').click()
     assert p.locator('nav').is_visible()
    p.locator('.lang').click()
    assert p.url==u+'/zh/'
   if path in ['/publications/','/zh/publications/']:
    assert p.locator('article').count()==2
    assert [el.inner_text() for el in p.locator('article small').all()]==['Nature Communications · Published','Acta Materialia · Published']
    p.locator('main a[href="/academic/publications/"]').click()
    p.wait_for_url(u+'/academic/publications/')
    assert p.locator('.paper').count()==8
   if path=='/academic/publications/':
    expected={r['links']['DOI'] for r in json.loads(Path('content/records.json').read_text(encoding='utf8')) if r['section']=='publications' and r['id'] in {'paper-'+str(i) for i in range(1,9)}}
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
 for path in ['/','/zh/']:
  p.goto(u+path)
  for width in [320,390,560,561,653,850,851,1080,1081,1152,1280,1440,1920]:
   p.set_viewport_size(dict(width=width,height=900))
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
  for j,code in enumerate(['atoms','scales','potentials','methods','experiments']):
   p.locator('.areas .topic').nth(j).click()
   p.wait_for_url(u+path+'research/'+code+'/')
   p.go_back()
 for key in ['about','activity','research','publications','contact']:
  p.goto(u+'/#'+key)
  p.wait_for_url(u+'/academic/#'+key,timeout=5000)
  assert p.locator('#'+key).count()
 for slug,id in json.loads(Path('content/redirects.json').read_text()).items():
  p.goto(u+'/talks/'+slug)
  p.wait_for_url(u+'/talks/#'+id,timeout=4500)
  assert p.locator('#'+id).count()==1
 assert not errors,errors
 print('PASS 24 page checks, three viewports and all ten direction links, language, navigation, selected papers, full archive search/year, academic return and 7 redirects')
 b.close()
