"""Chromium DOM regression without network: use real frontend + CSS and synthetic public snapshots.
This does not replace real browser/network/device integration testing.
"""
import json, time, copy, pathlib
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parent.parent
js=(root/'public/app.js').read_text().replace("api('state').then(v=>{update(v);connect()}).catch(login);",'').replace("if('serviceWorker' in navigator&&window.isSecureContext)navigator.serviceWorker.register('/sw.js').catch(()=>{});",'')
css=(root/'public/style.css').read_text()
now=int(time.time()*1000)
p=lambda name, cards, bet: dict(name=name,avatar=0,stack=400-bet,bet=bet,total=bet,fold=False,sitout=False,action='CALL',cards=cards,revealed=[],best=[],lowBest=[])
a=p('Alpha',[dict(r=14,s='s'),dict(r=13,s='h')],20);b=p('Beta',[None,None],20)
t=dict(key='public-4',id='27 DUEL',kind='cash',variant='holdem',bb=20,minBuy=400,maxBuy=2000,hand=1,phase='play',allInRevealed=False,actor=0,seat=0,deadline=now+20000,span=20,used=0,street=0,board=[],log=[],chat=[],dealer=0,pot=40,winners=[],awards={},result='',current=20,maxRaise=400,minRaise=40,canRaise=True,bank=30,timecards=2,myHand='High Card',players=[a,b],pots=[])
s=dict(epoch='dom-fixture',revision=1,now=now,me=dict(id='a',name='Alpha',wallet=500,settings={}),tables=[t],table=t,rooms=[],tournaments=[],online=2,history=[],ledger=[],friends=[])
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 for size in [(1440,900),(390,844)]:
  page=browser.new_page(viewport={'width':size[0],'height':size[1]});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content('<div id="app"></div><div id="toast"></div>');page.add_style_tag(content=css)
  page.evaluate("Object.defineProperty(window,'localStorage',{value:{}})");page.evaluate("(()=>{"+js+"\nwindow.injectSnapshot=s=>{connected=true;update(s)};})()")
  page.evaluate('(s)=>window.injectSnapshot(s)',s)
  assert page.locator('.arena-canvas .controls').count()==1
  assert page.locator('.own-wager').is_visible()
  assert page.locator('.own-wager strong').inner_text()=='20'
  assert page.locator('.stage').bounding_box()['width']>size[0]*.85
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
  page.locator('[data-chat-toggle]').click();page.locator('#chat input').fill('draft preserved')
  page.evaluate("window.saved={stage:document.querySelector('.stage'),slider:document.querySelector('#slider'),card:document.querySelector('.seat.me .holes img'),chat:document.querySelector('#chat input')};")
  s2=copy.deepcopy(s);s2['revision']=2;s2['now']+=20;s2['tables'][0]['chat']=[dict(name='Beta',text='hello')];s2['table']=s2['tables'][0]
  page.evaluate('(s)=>window.injectSnapshot(s)',s2)
  assert page.evaluate("saved.stage===document.querySelector('.stage') && saved.slider===document.querySelector('#slider') && saved.card===document.querySelector('.seat.me .holes img') && saved.chat===document.querySelector('#chat input')")
  assert page.locator('#chat input').input_value()=='draft preserved';assert page.locator('.chat-messages').inner_text()=='Beta：hello'
  s3=copy.deepcopy(s2);s3['revision']=3;s3['now']+=20;st=s3['tables'][0];st['phase']='street';st['actor']=-1;st['street']=1;st['board']=[dict(r=2,s='s'),dict(r=3,s='h'),dict(r=4,s='d')];st['players'][0]['bet']=0;st['players'][1]['bet']=0;s3['table']=st
  page.evaluate('(s)=>window.injectSnapshot(s)',s3)
  assert page.locator('.own-wager').inner_text().find('本手已投入')>=0
  assert page.locator('.center .cards img').count()==3
  page.evaluate('(s)=>window.injectSnapshot(s)',s2) # stale API response must not roll back board
  assert page.locator('.center .cards img').count()==3
  assert page.evaluate("saved.stage===document.querySelector('.stage') && saved.card===document.querySelector('.seat.me .holes img')")
  assert not errors,errors
  page.close();print('PASS: %sx%s actual DOM, stable stage/cards/slider/chat, draft, visible wager, board update, stale rejection' %size)
 browser.close()
