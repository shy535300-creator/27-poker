const assert=require('node:assert/strict'),E=require('../engine');
const cs=s=>s.split(' ').map(c=>({r:Number(c.slice(0,-1)),s:c.at(-1)}));
assert.equal(E.describeHand(cs('14s 13h'),[]).label,'A 高牌');
assert.equal(E.describeHand(cs('13s 13h'),[]).label,'口袋對 K');
assert.equal(E.describeHand(cs('13s 11h'),cs('9s 7h 3d')).label,'K 高牌');
assert.match(E.describeHand(cs('14s 13h'),cs('9s 7h 3d')).detail,/踢腳牌 K、9、7、3/);
assert.equal(E.describeHand(cs('14s 13h'),cs('14d 7h 3d')).label,'一對 A');
assert.equal(E.describeHand(cs('14s 13h 14d 7c'),[],'omaha').label,'A 高牌（底牌）');
assert.equal(E.describeHand(cs('14s 13h'),cs('14d 13c 13d')).label,'葫蘆 K 帶 A');
function room(variant='holdem',count=2){const t=E.room('pre',false,count,variant);for(let j=0;j<count;j++)t.p[j]=E.player('p'+j,'P'+j,1000);E.start(t,1000);E.tick(t,t.due);return t}
function set(t,j,k,need=Math.max(0,t.current-t.p[j].bet)){return E.setPreaction(t,j,k,t.hand,t.street,need)}
let t=room(),j=t.big;assert(set(t,j,'check'));assert(!set(t,t.actor,'fold'));assert(E.action(t,t.actor,'call',0,2000));E.tick(t,t.due);assert.equal(t.p[j].action,'CHECK');assert.equal(t.phase,'between');assert.equal(t.p[j].preaction,null);E.tick(t,t.due);assert.equal(t.street,1);
t=room();j=t.big;assert(set(t,j,'check'));assert(E.action(t,t.actor,'raise',60,2000));assert.equal(t.p[j].preaction,null);E.tick(t,t.due);assert.equal(t.actor,j);assert.equal(t.phase,'play');
t=room('holdem',3);j=t.sb;const need=t.current-t.p[j].bet;assert(!set(t,j,'call',need+1));assert(set(t,j,'call'));assert(E.action(t,t.actor,'call',0,2000));E.tick(t,t.due);assert.equal(t.p[j].action,'CALL');assert.equal(t.p[j].bet,20);
t=room('holdem',3);j=t.sb;assert(set(t,j,'call'));assert(E.action(t,t.actor,'raise',60,2000));assert.equal(t.p[j].preaction,null);E.tick(t,t.due);assert.equal(t.actor,j);assert.equal(t.p[j].bet,10);
t=room();j=t.big;assert(set(t,j,'checkfold'));assert(E.action(t,t.actor,'raise',60,2000));E.tick(t,t.due);assert(t.p[j].fold);
t=room();j=t.big;assert(set(t,j,'fold'));assert(set(t,j,'none'));assert.equal(t.p[j].preaction,null);assert(!E.setPreaction(t,j,'fold',t.hand-1,t.street,0));
t=room('aof');j=t.big;assert(!set(t,j,'check'));assert(set(t,j,'fold'));assert(E.action(t,t.actor,'all',0,2000));E.tick(t,t.due);assert(t.p[j].fold);
console.log('PASS: high card and kicker details, pairs, Omaha preflop, exact call, changed-price cancellation, check, check/fold, fold, explicit cancellation, stale hand and AoF restrictions');
