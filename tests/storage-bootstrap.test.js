'use strict';
// Exercise the actual storage.open SQL path with a strict in-process client.
// This is a SQL contract regression, not an actual PostgreSQL integration test.
const assert=require('node:assert/strict'),Module=require('node:module'),E=require('../engine');
let snapshot=null,rows=new Map(),transaction=null,failCommit=false,tableInserts=0;
class Client {
 async connect(){} on(){} async end(){}
 async query(sql,p=[]){
  if(sql.startsWith('SELECT pg_try_advisory_lock'))return {rows:[{ok:true}]};
  if(sql.startsWith('SELECT payload'))return {rows:snapshot?[{payload:structuredClone(snapshot)}]:[]};
  if(sql==='BEGIN'){transaction={rows:new Map(rows),snapshot};return {rows:[]}}
  if(sql==='ROLLBACK'){transaction=null;return {rows:[]}}
  if(sql==='COMMIT'){if(failCommit){failCommit=false;throw Error('simulated commit failure')}rows=transaction.rows;snapshot=transaction.snapshot;transaction=null;return {rows:[]}}
  if(sql.startsWith('INSERT INTO poker_tables')){assert(p.slice(0,5).every(v=>v!==null&&v!==undefined),'poker_tables NOT NULL');assert.equal(JSON.parse(p[4]).key,p[0]);assert.equal(JSON.parse(p[4]).kind,p[2]);transaction.rows.set(p[0],JSON.parse(p[4]));tableInserts++;}
  if(sql.startsWith('INSERT INTO poker_state'))transaction.snapshot=JSON.parse(p[0]);
  return {rows:[]};
 }
}
const original=Module._load;Module._load=function(id,...args){return id==='pg'?{Client}:original.call(this,id,...args)};
const storage=require('../storage');process.env.NODE_ENV='production';process.env.DATABASE_URL='postgresql://test:test@localhost/test';
const initial=()=>({rooms:[E.room('27 PRIME'),E.room('27 REDLINE'),E.room('27 CARBON',false,9),E.room('27 DUEL',false,2)],users:{},ledger:[],tournaments:[],history:[],issued:0});
(async()=>{
 const fresh=await storage.open(initial());assert.deepEqual([...rows.keys()],['public-1','public-2','public-3','public-4']);assert([...rows.values()].every(t=>t.kind==='cash'));assert.equal(snapshot.rooms[0].key,'public-1');
 fresh.data.rooms[0].id='Updated';failCommit=true;await assert.rejects(fresh.save(fresh.data),/simulated commit failure/);assert.equal(rows.get('public-1').id,'27 PRIME');let before=tableInserts;await fresh.save(fresh.data);assert.equal(tableInserts,before+1);assert.equal(rows.get('public-1').id,'Updated');await fresh.close();
 const restarted=await storage.open(initial());assert.equal(restarted.data.rooms[0].id,'Updated');assert.equal(rows.size,4);await restarted.close();
 snapshot=initial();snapshot.rooms[1].key='existing-room';snapshot.rooms[1].kind='cash';rows.clear();const legacy=await storage.open(initial());assert.equal(legacy.data.rooms[1].key,'existing-room');assert(rows.has('public-1'));assert(rows.has('existing-room'));await legacy.close();
 const bad=initial();bad.rooms[1].key='public-1';assert.throws(()=>storage.prepareState(bad),/collision/);bad.rooms[0].key='public-1';assert.throws(()=>storage.prepareState(bad),/duplicate/);
 console.log('PASS: fresh PostgreSQL SQL contract, legacy state normalization, restart identity, rollback cache retry, duplicate key protection');
})().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>{Module._load=original});
