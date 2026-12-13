"""Chromium visual verification using real game frontend/assets and explicitly synthetic UI state."""
import copy,time,pathlib, mimetypes, base64,re
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parent.parent
js=(root/'public/app.js').read_text().replace("api('state').then(v=>{update(v);connect()}).catch(login);",'').replace("if('serviceWorker' in navigator&&window.isSecureContext)navigator.serviceWorker.register('/sw.js').catch(()=>{});",'')
css=(root/'public/style.css').read_text();css=re.sub(r"/assets/(?:tables|signature)/[a-z-]+\.webp",lambda m:'data:image/webp;base64,'+base64.b64encode((root/'public'/m.group(0).lstrip('/')).read_bytes()).decode(),css);now=int(time.time()*1000)
def p(name,cards,bet,avatar,action,stack):return dict(name=name,avatar=avatar,stack=stack,bet=bet,total=bet,fold=False,sitout=False,action=action,cards=cards,revealed=[],best=[],lowBest=[])
a=p('RiverAce',[dict(r=14,s='s'),dict(r=13,s='h')],60,28,'CALL',1840)
players=[a,p('NightFox',[None,None],120,26,'RAISE',1880),p('Skyline',[None,None],0,24,'CHECK',2170),p('Nova',[None,None],60,25,'CALL',1570),p('Cedar',[None,None],0,27,'CHECK',1620),p('Orbit',[None,None],0,29,'CHECK',2240)]
t=dict(key='public-1',id='27 PRIME',kind='cash',variant='holdem',bb=20,minBuy=400,maxBuy=2000,hand=12,phase='play',allInRevealed=False,actor=0,seat=0,deadline=now+20000,span=20,used=0,street=1,board=[dict(r=14,s='d'),dict(r=10,s='c'),dict(r=7,s='s')],log=[],chat=[],dealer=3,pot=240,winners=[],awards={},result='',current=120,maxRaise=1900,minRaise=180,canRaise=True,bank=30,timecards=2,myHand='一對 A',myHandDetail='A、A、K、10、7',preaction=None,players=players,pots=[])
s=dict(epoch='dom-fixture',revision=1,now=now,me=dict(id='a',name='RiverAce',wallet=500,settings={}),tables=[t],table=t,rooms=[],tournaments=[],online=6,history=[],ledger=[],friends=[])
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(375,667),(844,390),(1280,720)]:
  page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=1);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><div id="app"></div><div id="toast"></div>');page.add_style_tag(content=css);page.evaluate("Object.defineProperty(window,'localStorage',{value:{}})");page.evaluate("(()=>{"+js+"\nwindow.injectSnapshot=s=>{connected=true;update(s)};})()")
  def inline_assets():
   for el in page.query_selector_all('img'):
    src=el.get_attribute('src')
    if src.startswith('/'):
     f=root/'public'/src.lstrip('/');el.evaluate('(e,v)=>e.src=v','data:'+ (mimetypes.guess_type(str(f))[0] or 'application/octet-stream')+';base64,'+base64.b64encode(f.read_bytes()).decode())
  snap=copy.deepcopy(s);snap['now']=int(time.time()*1000);snap['tables'][0]['deadline']=snap['now']+20000;snap['table']=snap['tables'][0];page.evaluate('(s)=>window.injectSnapshot(s)',snap);inline_assets();page.wait_for_timeout(650)
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,h,'overflow')
  assert page.locator('.actions').bounding_box()['y']+page.locator('.actions').bounding_box()['height']<=h+5,(w,h,'action out of viewport')
  assert page.locator('.own-wager').is_visible()
  assert page.evaluate("[...document.querySelectorAll('.stage img')].every(x=>x.complete&&x.naturalWidth>0)"),(w,h,'image load')
  assert page.locator('.unified-time').count()==1 and page.locator('.player-avatar #clock').count()==1
  assert page.evaluate("[...document.querySelectorAll('.chip-stacks')].every(el=>[...el.querySelectorAll('.chip-pile')].reduce((a,p)=>a+Number(p.dataset.denom)*Number(p.dataset.count),0)===Number(el.dataset.chipTotal))")
  assert page.locator('.own-wager .chip-stacks').get_attribute('data-chip-total')=='60'
  assert page.locator('.own-wager .chip-pile').first.bounding_box()['width']>=30
  assert page.locator('.own-wager .chip-pile svg').first.bounding_box()['height']>=12
  wager=page.locator('.own-wager').bounding_box();hole=page.locator('.seat.me .holes').bounding_box();assert abs(wager['x']+wager['width']/2-hole['x']-hole['width']/2)<2 and wager['y']+wager['height']<=hole['y']+2,(w,h,wager,hole)
  assert page.locator('.center .chips .chip-stacks').count()==0
  assert page.locator('.pot').get_attribute('data-pot-total')=='240'
  assert page.locator('.pot').inner_text().endswith('240')
  assert page.locator('.hero-time-control').is_visible()
  hero=page.locator('.seat.me .holes').bounding_box();timebox=page.locator('.hero-time-control').bounding_box()
  assert hero['x']+hero['width']<=timebox['x'] or timebox['x']+timebox['width']<=hero['x'] or hero['y']+hero['height']<=timebox['y'] or timebox['y']+timebox['height']<=hero['y'],(w,h,'time overlays cards',hero,timebox)
  page.evaluate("() => {window.sentActions=[];window.fetch=async(url,opts)=>{window.sentActions.push([url,JSON.parse(opts.body)]);return {ok:true,json:async()=>({ok:true})}}}")
  page.locator('[data-maxbet]').click();assert page.locator('#amount').input_value()=='1900' and page.locator('#slider').input_value()=='1900' and page.locator('#raiseamt').inner_text()=='1,900' and page.locator('#raiselabel').inner_text()=='全下'
  page.locator('[data-preset="0.5"]').click();assert page.locator('#amount').input_value()=='270' and page.locator('#slider').input_value()=='270' and page.locator('#raiseamt').inner_text()=='270'
  page.locator('#amount').fill('640');assert page.locator('#slider').input_value()=='640' and page.locator('#raiseamt').inner_text()=='640'
  page.locator('#slider').fill('720');assert page.locator('#amount').input_value()=='720' and page.locator('#raiseamt').inner_text()=='720'
  page.locator('[data-betstep="1"]').click();assert page.locator('#amount').input_value()=='740' and page.locator('#slider').input_value()=='740'
  page.locator('#amount').fill('');assert page.locator('[data-action=raise]').is_disabled()
  page.locator('#amount').fill('360');assert page.locator('#slider').input_value()=='360' and page.locator('[data-action=raise]').is_enabled()
  snap['revision']+=1;snap['tables'][0]['bank']=29;page.evaluate('(s)=>window.injectSnapshot(s)',snap);assert page.locator('#amount').input_value()=='360' and page.locator('#slider').input_value()=='360'
  hero=page.locator('.seat.me').bounding_box();stage=page.locator('.stage').bounding_box();assert hero['y']+hero['height']/2>=stage['y']+stage['height']*.85
  assert page.locator('.seat.me .holes').bounding_box()['y']+page.locator('.seat.me .holes').bounding_box()['height']<=h
  if h<=500:assert page.locator('.stage').bounding_box()['width']>=w-2
  page.locator('#amount').fill('180');page.locator('#amount').dispatch_event('input');page.locator('#amount').blur()
  assert page.evaluate('window.sentActions.length')==0
  inline_assets();page.wait_for_timeout(200)
  assert page.evaluate("[...document.querySelectorAll('.arena-game img')].every(x=>x.complete&&x.naturalWidth>0)")
  page.screenshot(path=f'/mnt/data/27-v021-{w}x{h}.png')
  page.locator('[data-action=raise]').click();page.wait_for_timeout(100);assert page.evaluate("window.sentActions.length===1 && window.sentActions[0][0]==='/api/action' && window.sentActions[0][1].amount===180")
  if w>800 and h>500:
   result=page.locator('.result').bounding_box();slider=page.locator('#slider').bounding_box();assert result['y']+result['height']<=slider['y']+1,(w,h,result,slider)
  snap['revision']+=1;snap['tables'][0]['pot']=480;snap['table']=snap['tables'][0];page.evaluate('(s)=>window.injectSnapshot(s)',snap)
  assert page.locator('.center .chips .chip-stacks').get_attribute('data-chip-total')=='240'
  assert page.locator('.pot').get_attribute('data-pot-total')=='480'
  # Street transition: collected pool now contains all prior wagers. No duplicate hero label.
  settled=copy.deepcopy(snap);settled['revision']+=1;settled['tables'][0]['street']=2
  for player in settled['tables'][0]['players']: player['bet']=0
  settled['table']=settled['tables'][0];page.evaluate('(s)=>window.injectSnapshot(s)',settled)
  assert page.locator('.table-wager').count()==0
  assert page.locator('.pot').get_attribute('data-pot-total')=='480'
  assert page.locator('.center .chips .chip-stacks').get_attribute('data-chip-total')=='480'
  snap['revision']=settled['revision']+1;page.evaluate('(s)=>window.injectSnapshot(s)',snap)
  snap['revision']+=1;snap['tables'][0]['canRaise']=False;snap['table']=snap['tables'][0];page.evaluate('(s)=>window.injectSnapshot(s)',snap)
  assert page.locator('.dock-sizing').is_hidden() and page.locator('[data-action=raise]').count()==0
  snap['revision']+=1;snap['tables'][0]['canRaise']=True;snap['tables'][0]['pot']=240;snap['table']=snap['tables'][0];page.evaluate('(s)=>window.injectSnapshot(s)',snap)

  if w<=800 or h<=500:
   assert page.locator('.tabletabs').is_hidden() and page.locator('.shell>.sectionhead').is_hidden()
   box=page.locator('.arena-game').bounding_box();assert abs(box['x'])<1 and abs(box['y'])<1 and abs(box['width']-w)<2 and abs(box['height']-h)<2,(w,h,box)
   page.locator('.mobile-table-menu').click();assert page.locator('.arena-menu').is_visible()
   assert page.locator('.arena-menu [data-unit=bb]').is_visible()
   assert page.locator('.arena-menu [data-leave]').is_visible()
   if w==390:page.screenshot(path='/mnt/data/27-v021-mobile-menu.png')
   page.locator('.arena-pref-details summary').click();assert page.locator('#table-prefs').is_visible()
   assert page.locator('#table-prefs [name=presets]').input_value()=='33,50,75,100,150'
   page.locator('#table-prefs [name=presets]').fill('25,50,100');page.locator('#table-prefs [name=wheel]').select_option('on')
   page.locator('#table-prefs [name=hotkeys]').select_option('on');page.locator('#table-prefs [name=autoTopup]').fill('0')
   page.evaluate("window.fetch=async()=>({ok:true,json:async()=>({ok:true})})")
   page.locator('#table-prefs button[type=submit]').click();page.wait_for_timeout(100)
   assert page.locator('[data-preset=\"0.25\"]').count()==1
   page.locator('.arena-menu [data-table-menu]').click();assert page.locator('.arena-menu').count()==0
   page.locator('.arena-tools [data-chat-toggle]').click();assert page.locator('.arena-chat').is_visible()
   page.locator('.arena-chat [data-chat-toggle]').click();assert page.locator('.arena-chat').count()==0
  # Synthetic API response for layout only; HTTP authorization tested separately.
  page.evaluate("window.fetch=async()=>({ok:true,json:async()=>({name:'NightFox',avatar:8,seat:1,table:'public-1',stack:1880,self:false,user:'nightfox',note:'',hands:24,metrics:Object.fromEntries(['vpip','pfr','threeBet','ats'].map((k,i)=>[k,{hits:i,opportunities:24,pct:Math.round(i/24*1000)/10}]))})})")
  page.locator('[data-hud-seat="1"]').click()
  page.locator('.hud-metrics').wait_for();inline_assets();assert page.locator('.hud-stat').count()==4
  box=page.locator('.hud-card').bounding_box();assert box['x']>=0 and box['y']>=0 and box['x']+box['width']<=w+1 and box['y']+box['height']<=h+1,(w,h,box)
  page.locator('#hud-note-input').fill('private draft');snap['revision']+=1;snap['tables'][0]['pot']+=20;snap['table']=snap['tables'][0];page.evaluate('(s)=>window.injectSnapshot(s)',snap);assert page.locator('#hud-note-input').input_value()=='private draft'
  inline_assets();page.wait_for_timeout(350)
  if w in (390,1440):page.screenshot(path=f'/mnt/data/27-v021-hud-{w}x{h}.png')
  page.locator('.hud-top [data-hud-close]').click();assert page.locator('.hud-card').count()==0
  assert not errors,errors
  page.close();print(f'PASS {w}x{h}: tap avatar, 4 HUD metrics, bounded panel, preserved note draft, close')
 browser.close()
