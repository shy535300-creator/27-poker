const assert=require('node:assert/strict'),E=require('../engine');
const cs=s=>s.split(' ').map(x=>({r:+x.slice(0,-1),s:x.at(-1)}));
// Board-only royal flush is valid for hold'em but invalid for Omaha without two matching hole cards.
const board=cs('14s 13s 12s 11s 10s'),hole=cs('2h 3d 4c 5h');
assert.deepEqual(E.evalVariant(hole.slice(0,2),board,'holdem').rank,[8,14]);
assert.equal(E.evalVariant(hole,board,'omaha').rank[0],0);
assert.deepEqual(E.evalVariant(cs('14h 13h 2c 3c'),cs('12h 11h 10h 8d 9c'),'omaha').rank,[8,14]);
assert.deepEqual(E.evalVariant(cs('14s 6d'),cs('7h 8s 9c'),'shortdeck').rank,[4,9]);
assert.equal(E.label(E.evalVariant(cs('14h 13h'),cs('12h 9h 7h'),'shortdeck').rank,'shortdeck'),'同花 A 高');
assert.equal(E.evalVariant(cs('14h 13h'),cs('12h 9h 7h'),'shortdeck').rank[0],6);
assert.equal(E.evalVariant(cs('14h 14d'),cs('14c 13h 13s'),'shortdeck').rank[0],5);
let t=E.room('PLO',false,2,'omaha');t.p[0]=E.player('0','0',1000);t.p[1]=E.player('1','1',1000);E.start(t,1000);E.tick(t,t.due);assert.equal(E.maxRaise(t,t.p[t.actor]),60);assert.equal(E.action(t,t.actor,'raise',61),false);assert.equal(E.action(t,t.actor,'all',0),false);assert(E.action(t,t.actor,'raise',60));
let count=0;
for(let mode of ['omaha','shortdeck'])for(let k=0;k<600;k++){
 let seats=[2,6,9][k%3],t=E.room('test',false,seats,mode),sum=0;for(let j=0;j<seats;j++){let stack=40+j*75+(k%5)*13;t.p[j]=E.player('p'+j,'p'+j,stack);sum+=stack}
 assert(E.start(t,1));let dealt=t.p.flatMap(p=>p.cards).concat(t.deck);assert.equal(dealt.length,mode==='shortdeck'?36:52);assert.equal(new Set(dealt.map(c=>c.r+c.s)).size,dealt.length);assert(t.p.every(p=>p.cards.length===(mode==='omaha'?4:2)));if(mode==='shortdeck')assert(dealt.every(c=>c.r>=6));
 for(let steps=0;steps<400&&t.phase!=='end';steps++){
  const n=t.due;
  if(t.phase==='play'){const j=t.actor,p=t.p[j],max=E.maxRaise(t,p),need=t.current-p.bet;let a=need>0&&Math.random()<.15?'fold':E.canRaise(t,p)&&Math.random()<.28?'raise':'call';assert(E.action(t,j,a,max,n));}else E.tick(t,n);
  assert.equal(t.p.reduce((a,p)=>a+p.stack+p.total,0),sum);
 }assert.equal(t.phase,'end');assert.equal(t.p.reduce((a,p)=>a+p.stack,0),sum);count++;
}
console.log('PASS: Omaha exactly 2+3, pot limit, Short Deck wheel/flush rankings, '+count+' random variant hands and chip conservation');
