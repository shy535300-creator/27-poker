import os, subprocess, tempfile, time, urllib.request, json
from playwright.sync_api import sync_playwright
folder=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out=os.path.join(folder,'docs','screenshots');os.makedirs(out,exist_ok=True)
with tempfile.TemporaryDirectory() as d:
 env={**os.environ,'NODE_ENV':'development','PORT':'18732','POKER_DATA':d+'/state.json','ADMIN_PASSWORD':'local-test-admin-password','ADMIN_USERNAME':'admin','WELCOME_CREDITS':'5000'}
 for key in ['DATABASE_URL','REDIS_URL','SECURE_COOKIE']: env.pop(key,None)
 s=subprocess.Popen(['node','server.js'],cwd=folder,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 try:
  for _ in range(40):
   try: urllib.request.urlopen('http://127.0.0.1:18732/healthz',timeout=1);break
   except: time.sleep(.1)
  with sync_playwright() as pw:
   br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or ('/usr/bin/chromium' if os.path.exists('/usr/bin/chromium') else None),args=['--no-sandbox','--disable-dev-shm-usage']);errors=[]
   pc=br.new_context(viewport={'width':1440,'height':900});phone=br.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1);admin=br.new_context(viewport={'width':1440,'height':900})
   a=pc.new_page();b=phone.new_page();c=admin.new_page()
   for p in [a,b,c]:p.on('pageerror',lambda e:errors.append(str(e)))
   for p,name in [(a,'RiverAce'),(b,'FlopNova')]:
    p.goto('http://127.0.0.1:18732');p.locator('[name=name]').fill(name);p.locator('[name=password]').fill('localtest123');p.locator('[value=register]').click();p.locator('.hero').wait_for(timeout=5000)
   a.screenshot(path=out+'/desktop-lobby.png');b.screenshot(path=out+'/mobile-lobby.png')
   for p in [a,b]:
    p.locator('[data-join="public-1"]').click();p.locator('#modal [name=amount]').fill('1000');p.locator('#modal [type=submit]').click();p.locator('.stage').wait_for()
   a.locator('.actions').wait_for(timeout=10000);b.locator('.actions').wait_for(timeout=10000);a.wait_for_timeout(500);a.screenshot(path=out+'/desktop-table.png');b.screenshot(path=out+'/mobile-table.png',full_page=True)
   assert a.locator('.seat.me .holes img').count()==2
   assert b.locator('.seat.me .holes img').count()==2
   assert a.evaluate('document.documentElement.scrollWidth <= innerWidth');assert b.evaluate('document.documentElement.scrollWidth <= innerWidth')
   # one real browser player folds and server automatically deals again
   act=a if a.locator('[data-action=fold]').is_enabled() else b
   act.locator('[data-action=fold]').click();a.locator('.result.win').wait_for(timeout=9000);a.screenshot(path=out+'/desktop-settlement.png');b.screenshot(path=out+'/mobile-settlement.png',full_page=True)
   a.wait_for_timeout(9000);assert '#2' in a.locator('.gametop').inner_text()
   c.goto('http://127.0.0.1:18732/admin');c.locator('[name=username]').fill('admin');c.locator('[name=password]').fill('local-test-admin-password');c.locator('#login button').click();c.locator('#credit').wait_for();c.screenshot(path=out+'/admin.png',full_page=True)
   c.locator('#credit [name=delta]').fill('5');c.locator('#credit [name=reason]').fill('Browser integration');c.locator('#credit button').click();c.locator('#toast').wait_for();assert '完成' in c.locator('#toast').inner_text()
   assert not errors,errors
   br.close();print('PASS: Chromium desktop + mobile emulation, 2 browser sessions, automatic deal and next hand, card assets, admin login and credit, no horizontal overflow on tested layout, no JS page errors')
 finally:
  s.terminate();s.wait(timeout=10)
