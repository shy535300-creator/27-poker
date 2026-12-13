"""Browser UI with explicit synthetic data. No claim of live server data."""
from pathlib import Path
import time,base64,mimetypes,re
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent.parent
js=(root/'public/app.js').read_text().replace("api('state').then(v=>{update(v);connect()}).catch(login);",'').replace("if('serviceWorker' in navigator&&window.isSecureContext)navigator.serviceWorker.register('/sw.js').catch(()=>{});",'')
css=(root/'public/style.css').read_text()
css=re.sub(r'/assets/(?:tables|signature)/[a-z-]+\.webp',lambda m:'data:image/webp;base64,'+base64.b64encode((root/'public'/m.group(0).lstrip('/')).read_bytes()).decode(),css)
now=int(time.time()*1000)
rooms=[dict(key=f'public-{i}',id=name,variant=v,bb=bb,seats=n,capacity=cap,phase='waiting' if n<2 else 'play',private=False) for i,(name,v,bb,n,cap) in enumerate([('27 PRIME','holdem',20,2,6),('27 TITANIUM','holdem',100,4,9),('27 OMAHA','omaha',40,3,6),('27 SHORT DECK','shortdeck',20,0,6),('27 ALL-IN','aof',10,1,6),('27 PLO 5','omaha5',40,2,6)])]
s=dict(epoch='visual-fixture',revision=1,now=now,me=dict(id='a',name='RiverAce',wallet=500,settings={}),tables=[],table=None,rooms=rooms,tournaments=[],online=5,history=[],ledger=[],friends=[])
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(375,667)]:
  p=b.new_page(viewport={'width':w,'height':h},device_scale_factor=1);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><div id="app"></div><div id="toast"></div>');p.add_style_tag(content=css);p.evaluate("Object.defineProperty(window,'localStorage',{value:{}})");p.evaluate('(()=>{'+js+'\nwindow.injectSnapshot=s=>{connected=true;update(s)};window.showLogin=login;})()')
  def assets():
   for el in p.query_selector_all('img'):
    src=el.get_attribute('src')
    if src and src.startswith('/'):
     f=root/'public'/src.lstrip('/');el.evaluate('(e,v)=>e.src=v','data:'+ (mimetypes.guess_type(str(f))[0] or 'application/octet-stream')+';base64,'+base64.b64encode(f.read_bytes()).decode())
  p.evaluate('window.showLogin()');assets();p.wait_for_timeout(200);assert p.locator('#login').is_visible();assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');p.screenshot(path=f'/mnt/data/27-polished-login-{w}x{h}.png')
  p.evaluate('(s)=>window.injectSnapshot(s)',s);assets();p.wait_for_timeout(200);assert p.locator('.room-tile').count()==6;assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');p.screenshot(path=f'/mnt/data/27-polished-lobby-{w}x{h}.png',full_page=True)
  p.locator('[data-mode-filter=omaha]').click();assert p.locator('.room-tile').count()==2
  p.locator('[data-mode-filter=all]').click();p.locator('#tablefilter').fill('SHORT');assert p.locator('.room-tile').count()==1
  p.locator('#tablefilter').fill('');p.locator('.room-tile [data-join]').first.click();assert p.locator('#modal').is_visible();p.locator('[data-close]').click()
  p.locator('.nav [data-page=tournament]').click();assets();assert p.locator('.series-hero').is_visible();assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');p.screenshot(path=f'/mnt/data/27-polished-series-{w}x{h}.png',full_page=True)
  p.locator('.nav [data-page=settings]').click();assets();assert p.locator('.studio-hero').is_visible();assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors
  print('PASS',w,h,'login, lobby, mode filter, search, join dialog, tournament and settings, no JS errors/overflow',flush=True);p.close()
 b.close()
