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
   if path=='/publications/':
    p.locator('[data-filter=year]').select_option('2025')
    assert p.locator('article:visible').count()==2
    p.locator('input').fill('martensitic')
    assert p.locator('article:visible').count()==1
    p.locator('[data-filter=area]').select_option('methods')
    assert p.locator('article:visible').count()==0
   if path=='/academic/':
    assert 'University of Helsinki' in p.inner_text('body')
    p.locator('a[href="/"]').first.click()
    assert p.url==u+'/'
 for path in ['/','/zh/']:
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
 print('PASS 24 page checks, three viewports and all ten direction links, language, navigation, search/year/area, academic return and 7 redirects')
 b.close()
