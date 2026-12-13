const assert=require('node:assert/strict'),A=require('../analytics'),E=require('../engine');
const act=(seat,action,paid=0,street=0,need=0,raiseAllowed=true)=>({seat,action,paid,street,need,raiseAllowed});
const hand=(actions,id='h1')=>({id,key:'t',actions,players:[{privateId:'a',seat:0,fold:false},{privateId:'b',seat:1,fold:false}],frames:[{street:1,players:[{fold:false},{fold:false}]}],showdown:true,awards:{0:100}});
const h=hand([act(1,'raise',40),act(0,'raise',100,0,40),act(1,'call',60,0,60),act(1,'call',0,1),act(0,'raise',30,1),act(1,'fold',0,1,30)]);
const a=A.tableHUD([h],'a'),b=A.tableHUD([h],'b');assert.equal(a.metrics.threeBet.pct,100);assert.equal(b.metrics.threeBet.pct,null);assert.equal(a.metrics.cBet.pct,100);assert.equal(b.metrics.foldCBet.pct,100);assert.equal(a.metrics.vpip.pct,100);assert.equal(a.metrics.wsd.pct,100);
const fold=hand([act(0,'raise',40),act(1,'raise',100,0,40),act(0,'fold',0,0,60)],'h2');assert.equal(A.tableHUD([fold],'a').metrics.foldThreeBet.pct,100);assert.equal(A.tableHUD([fold],'a').metrics.fourBet.pct,0);
const legacy=hand([{seat:1,action:'raise',paid:40,street:0},{seat:0,action:'call',paid:40,street:0}]);assert.equal(A.tableHUD([legacy],'a').metrics.threeBet.pct,null);assert.equal(A.tableHUD([legacy],'a').metrics.vpip.pct,100);
assert.equal(A.tableHUD([],'a').metrics.vpip.pct,null);assert.equal(A.recentTableHUD([h,{...fold,key:'other'}],'t','a').hands,1);console.log('PASS: actual action-based HUD, opportunity counts, missing legacy data, table isolation');
