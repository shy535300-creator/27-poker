'use strict';
const assert=require('node:assert/strict');const L=require('../db-lock');
function mock(results){return{queries:[],async query(sql){this.queries.push(sql);if(sql.includes('pg_try_advisory_lock'))return{rows:[{ok:results.shift()??false}]};return{rows:[{pid:123,application_name:'old-server',state:'idle'}]}}}}
(async()=>{let elapsed=0,logs=[];const opts={waitMs:30,intervalMs:10,now:()=>elapsed,pause:async ms=>{elapsed+=ms},log:s=>logs.push(s)};
 let c=mock([false,false,true]);await L.acquire(c,opts);assert.equal(elapsed,20);assert.equal(c.queries.filter(q=>q.includes('pg_try_advisory_lock')).length,3);assert(logs.some(l=>l.includes('old-server')));assert(logs.some(l=>l.includes('acquired')));
 elapsed=0;c=mock([false,false,false,false]);await assert.rejects(L.acquire(c,opts),/Another poker game server owns database lock/);assert.equal(elapsed,30);assert(!c.queries.some(q=>/terminate|cancel_backend|advisory_unlock/i.test(q)));
 elapsed=0;c=mock([true]);await L.acquire(c,opts);assert.equal(elapsed,0);assert.equal(c.queries.length,1);assert.equal(L.waitConfig('0'),0);assert.equal(L.waitConfig('90000'),90000);assert.throws(()=>L.waitConfig('-1'));assert.throws(()=>L.waitConfig('bad'));
 console.log('PASS: writer lock immediate acquisition, bounded retries, owner diagnostics, timeout and no forced unlock');
})().catch(e=>{console.error(e);process.exitCode=1});
