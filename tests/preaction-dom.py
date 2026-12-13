"""Real Chromium rendering, synthetic snapshots and intercepted API; no live network."""
import copy,time,pathlib
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parent.parent
js=(root/'public/app.js').read_text().replace("api('state').then(v=>{update(v);connect()}).catch(login);",'').replace("if('serviceWorker' in navigator&&window.isSecureContext)navigator.serviceWorker.register('/sw.js').catch(()=>{});",'')
css=(root/'public/style.css').read_text();now=int(time.time()*1000)
p=lambda name,cards,bet:dict(name=name,avatar=0,stack=400-bet,bet=bet,total=bet,fold=False,sitout=False,action='BB',cards=cards,revealed=[],best=[],lowBest=[])
a=p('Alpha',[dict(r=14,s='s'),dict(r=13,s='h')],20);b=p('Beta',[None,None],40)
t=dict(key='public-4',id='27 DUEL',kind='cash',variant='holdem',bb=20,minBuy=400,maxBuy=2000,hand=1,phase='play',allInRevealed=False,actor=1,seat=0,deadline=now+20000,span=20,used=0,street=0,board=[],log=[],chat=[],dealer=0,pot=60,winners=[],awards={},result='',current=40,maxRaise=400,minRaise=60,canRaise=False,bank=30,timecards=2,myHand='A 高牌',myHandDetail='底牌 A、K · 翻牌前',preaction=None,players=[a,b],pots=[])
s=dict(epoch='dom-fixture',revision=1,now=now,me=dict(id='a',name='Alpha',wallet=500,settings={}),tables=[t],table=t,rooms=[],tournaments=[],online=2,history=[],ledger=[],friends=[])
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 for width,height in [(1440,900),(390,844)]:
  page=browser.new_page(viewport={'width':width,'height':height});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content('<div id="app"></div><div id="toast"></div>');page.add_style_tag(content=css)
  page.evaluate("Object.defineProperty(window,'localStorage',{value:{}})")
  page.evaluate("(()=>{"+js+"\nwindow.injectSnapshot=s=>{connected=true;update(s)};window.apiLog=[];api=async(route,data)=>{window.apiLog.push({route,data});let s=JSON.parse(JSON.stringify(state));s.revision++;s.now++;let t=s.tables[0];t.preaction=data.kind==='none'?null:{kind:data.kind,hand:data.hand,street:data.street,need:data.need};s.table=t;return s};})()")
  page.evaluate('(s)=>window.injectSnapshot(s)',s)
  assert page.locator('.my-hand strong').inner_text()=='A 高牌'
  call=page.locator('[data-preaction="call"]');assert call.is_visible();assert '20' in call.inner_text();call.click();assert call.get_attribute('aria-checked')=='true'
  assert page.evaluate('apiLog[0].data.tableKey')=='public-4';assert page.evaluate('apiLog[0].data.need')==20
  call.click();assert call.get_attribute('aria-checked')=='false';assert page.evaluate('apiLog[1].data.kind')=='none'
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
  assert page.locator('.preaction-bar').bounding_box()['y']+page.locator('.preaction-bar').bounding_box()['height']<=height+5
  s2=copy.deepcopy(s);s2['revision']=5;s2['now']+=10;s2['tables'][0]['actor']=0;s2['table']=s2['tables'][0];page.evaluate('(s)=>window.injectSnapshot(s)',s2);assert page.locator('.preaction-bar').count()==0
  assert not errors,errors
  print(f'PASS: {width}x{height} high card, preaction check/cancel, request context, no horizontal overflow, in-viewport preaction, active turn controls')
  page.close()
 browser.close()
