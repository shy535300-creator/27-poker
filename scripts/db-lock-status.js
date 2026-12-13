'use strict';
const {postgresOptions,connectionHint}=require('../connections');
const {lockOwners}=require('../db-lock');
(async()=>{let client;try{const {Client}=require('pg');client=new Client({...postgresOptions(process.env.DATABASE_URL),application_name:'27poker-lock-status'});await client.connect();const rows=await lockOwners(client);console.log(JSON.stringify({lock:270027,occupied:rows.length>0,owners:rows},null,2));}catch(e){console.error(connectionHint(e,'PostgreSQL lock status'));process.exitCode=1}finally{if(client)try{await client.end()}catch{}}})();
