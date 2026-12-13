'use strict';
const {setTimeout:sleep}=require('node:timers/promises');
const LOCK_KEY=270027;
// A single bigint advisory lock appears as classid=high 32 bits, objid=low
// 32 bits, objsubid=1. Only inspect locks in this database, never kill a backend.
const OWNER_SQL=`SELECT l.pid, a.application_name, a.backend_start, a.state
 FROM pg_locks l LEFT JOIN pg_stat_activity a ON a.pid=l.pid
 WHERE l.locktype='advisory' AND l.database=(SELECT oid FROM pg_database WHERE datname=current_database())
 AND l.classid=0 AND l.objid=270027 AND l.objsubid=1 AND l.granted`;
async function lockOwners(client){const r=await client.query(OWNER_SQL);return r.rows;}
function waitConfig(raw=process.env.DB_LOCK_WAIT_MS){if(raw===undefined||raw==='')return 90000;const n=Number(raw);if(!Number.isInteger(n)||n<0||n>300000)throw Error('DB_LOCK_WAIT_MS must be an integer between 0 and 300000');return n;}
async function acquire(client,{waitMs=waitConfig(),intervalMs=2000,now=Date.now,pause=sleep,log=console.warn}={}){
 const start=now();let announced=false;
 while(true){
  const result=await client.query('SELECT pg_try_advisory_lock(270027) AS ok');
  if(result.rows[0]?.ok===true){if(announced)log('PostgreSQL writer lock acquired; loading latest committed state');return;}
  const remaining=waitMs-(now()-start);
  if(!announced||remaining<=0){let owners=[];try{owners=await lockOwners(client)}catch(e){log('Writer lock owner lookup unavailable: '+(e.code||'query failed'))}
   log('PostgreSQL writer lock occupied: '+JSON.stringify(owners.map(o=>({pid:o.pid,application_name:o.application_name,backend_start:o.backend_start,state:o.state}))));
   if(!announced)log(`Waiting up to ${waitMs} ms for existing server to release lock. Stop the other poker Web Service; do not delete database.`);
   announced=true;
  }
  if(remaining<=0)throw Error('Another poker game server owns database lock; stop the existing writer before retrying (npm run db:lock-status)');
  await pause(Math.min(intervalMs,remaining));
 }
}
module.exports={LOCK_KEY,OWNER_SQL,lockOwners,waitConfig,acquire};
