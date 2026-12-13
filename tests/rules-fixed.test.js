const assert=require('node:assert/strict'),E=require('../engine');
const card=(r,s)=>({r,s});
const hand=(...cards)=>E.evalHand(cards.map(x=>card(Number(x.slice(0,-1)),x.at(-1)))).rank;
assert.deepEqual(hand('14s','2s','3s','4s','5s','13d','12c'),[8,5]);
assert.deepEqual(hand('14s','14d','14c','13s','13d','13c','2h'),[6,14,13]);
assert.deepEqual(hand('14s','14d','14c','14h','13d','12c','2h'),[7,14,13]);
assert.deepEqual(hand('14s','14d','13c','13h','12d','12c','2h'),[2,14,13,12]);
function scenario(stacks){const t=E.room('fixed',false,stacks.length);stacks.forEach((s,i)=>t.p[i]=E.player('p'+i,'p'+i,s));E.start(t,1000);E.tick(t,t.due);return t}
function act(t,a,v){assert(E.action(t,t.actor,a,v,t.due-1));E.tick(t,t.due)}
function settle(t){for(let i=0;i<30&&t.phase!=='end';i++){if(t.phase==='play')act(t,'call');else E.tick(t,t.due)}assert.equal(t.phase,'end')}
// Heads-up: small blind wins after unmatched raise, only matched chips count as pot.
let t=scenario([1000,1000]);assert.equal(t.dealer,t.sb);assert.equal(t.actor,t.sb);act(t,'raise',200);act(t,'fold');settle(t);assert.equal(t.p[0].stack,1020);assert.equal(t.p[1].stack,980);assert.equal(t.finalpot,40);assert.equal(t.refunds[0],180);assert.equal(t.awards[0],40);
// 3-way unequal all-ins: main pool 300, side pool 200, unmatched 200 returned.
t=scenario([400,100,200]);act(t,'all');act(t,'call');act(t,'call');settle(t);assert.deepEqual(t.pots.map(p=>p.amount),[300,200]);assert.equal(t.finalpot,500);assert.equal(t.refunds[0],200);assert.equal(t.p.reduce((s,p)=>s+p.stack,0),700);
// Non-full raise does not reopen betting to previous full raiser.
t=scenario([1000,1000,65]);act(t,'raise',60);act(t,'call');act(t,'all');assert.equal(t.current,65);assert.equal(E.canRaise(t,t.p[t.actor]),false);assert.equal(E.action(t,t.actor,'raise',120),false);act(t,'call');act(t,'call');settle(t);assert.equal(t.p.reduce((s,p)=>s+p.stack,0),2065);
console.log('PASS: fixed wheel, full house, four of a kind, kicker, heads-up order, uncalled return, layered side pots, short all-in reopening');
