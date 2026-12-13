'use strict';
function postgresOptions(raw){
 if(!raw)throw Error('DATABASE_URL required');
 let u;try{u=new URL(raw)}catch{throw Error('DATABASE_URL format invalid')}
 if(!['postgres:','postgresql:'].includes(u.protocol))throw Error('DATABASE_URL must use postgres:// or postgresql://');
 if(/(^|\.)[^.]+-postgres\.render\.com$/i.test(u.hostname)){
  if(['disable','allow','prefer','no-verify'].includes(u.searchParams.get('sslmode')))throw Error('Render external DATABASE_URL requires verified TLS; use sslmode=verify-full');
  u.searchParams.set('sslmode','verify-full');u.searchParams.delete('ssl');u.searchParams.delete('uselibpqcompat');
 }
 return {connectionString:u.toString(),connectionTimeoutMillis:10000};
}
function redisOptions(raw){
 let u;try{u=new URL(raw)}catch{throw Error('REDIS_URL format invalid')}
 if(!['redis:','rediss:'].includes(u.protocol))throw Error('REDIS_URL must use redis:// or rediss://');
 if(/(^|\.)[^.]+-(redis|kv|keyvalue)\.render\.com$/i.test(u.hostname)&&u.protocol==='redis:')u.protocol='rediss:';
 return {url:u.toString(),socket:{connectTimeout:5000,reconnectStrategy:retries=>retries>=5?new Error('Redis reconnect limit reached'):Math.min(250*2**retries,2000)}};
}
function connectionHint(e,kind){
 const m=String(e?.message||e).replace(/(?:postgres(?:ql)?|rediss?):\/\/[^\s]+/gi,'[redacted URL]'),code=e?.code;
 if(code==='ENOTFOUND'||code==='EAI_AGAIN')return `${kind}: hostname resolution failed; verify URL, region and workspace`;
 if(/SSL|TLS|certificate|self.signed/i.test(m))return `${kind}: TLS connection failed; check internal/external URL and certificate settings (${m})`;
 return `${kind}: ${m}`;
}
module.exports={postgresOptions,redisOptions,connectionHint};
