const assert=require('node:assert/strict'),T=require('../tournament');
const levels='200,20,1\n400,40,1\n800,80,1';
assert.throws(()=>T.config({levels:'200,20,1\n100,0,2'},200,6));
assert.throws(()=>T.config({payouts:'60,50'},200,6));
assert.throws(()=>T.config({payouts:'50,30,20'},200,6));
assert.equal(T.config({mode:'sng'},200,6).min,6);
let users=Object.fromEntries(['a','b','c','d'].map(id=>[id,{id,name:id,wallet:0}])),db={users,rooms:[]};
let t={id:'config',name:'test',players:Object.keys(users),seats:6,fee:101,pool:404,stack:20000,bb:200,levelMinutes:1,...T.config({levels,min:3,payouts:'50,30,20',breakEvery:1,breakMinutes:1,bank:12,timecards:1,actionSeconds:15,variant:'omaha'},200,6)};
let n=100000,ledger=(u,d)=>u.wallet+=d;
T.start(db,t,ledger,()=>false,n);let r=db.rooms[0];assert.equal(r.ante,20);assert.equal(r.variant,'omaha');assert.equal(r.actionSeconds,15);assert.equal(r.p[0].bank,12);assert.equal(r.p[0].timecards,1);
// a wins c and d's stacks; c,d tie by starting stack and split third+fourth prizes.
r.p[0].stack+=r.p[2].stack+r.p[3].stack;r.p[2].startingStack=r.p[3].startingStack=20000;r.p[2].stack=r.p[3].stack=0;r.phase='barrier';
n+=61000;assert(T.between(db,t,ledger,n));assert.equal(t.bb,400);assert.equal(r.ante,40);assert.equal(r.phase,'break');assert.equal(t.results.length,2);assert.equal(t.results[0].place,3);assert(!T.between(db,t,ledger,n+100));
n+=60000;assert(T.between(db,t,ledger,n));assert.equal(r.phase,'waiting');assert.equal(t.pausedAt,null);assert.equal(t.nextLevel,280000); // initial 160000 -> 220000 -> 280000
r.p[0].stack+=r.p[1].stack;r.p[1].stack=0;r.phase='barrier';assert(T.between(db,t,ledger,n+1));assert.equal(t.status,'finished');assert.equal(t.results.length,4);assert.equal(Object.values(users).reduce((sum,u)=>sum+u.wallet,0),404);assert.equal(users.a.wallet,203);assert.equal(users.b.wallet,121);assert.equal(users.c.wallet,40);assert.equal(users.d.wallet,40);
console.log('PASS: custom tournament blinds/ante, variants, time settings, breaks, min players, SNG configuration, tied placement and virtual award conservation');
