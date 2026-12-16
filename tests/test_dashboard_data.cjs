const test=require('node:test');
const assert=require('node:assert/strict');
const {createReportReader}=require('../static/dashboard-data.js');
test('concurrent consumers share one request and independently read cloned responses',async()=>{
 let calls=0;
 const read=createReportReader(async()=>{calls++;return new Response(JSON.stringify({ok:true}));});
 const [a,b]=await Promise.all([read('health.json'),read('health.json')]);
 assert.deepEqual(await a.json(),{ok:true});
 assert.deepEqual(await b.json(),{ok:true});
 assert.equal(calls,1);
});
test('failed response is not cached',async()=>{
 let calls=0;
 const read=createReportReader(async()=>new Response('data',{status:++calls===1?503:200}));
 assert.equal((await read('health.json')).status,503);
 assert.equal((await read('health.json')).status,200);
 assert.equal(calls,2);
});
test('rejects external or arbitrary filenames',async()=>{
 const read=createReportReader(async()=>{throw Error('must not fetch');});
 for(const name of ['https://example.test/health.json','../health.json','index.html'])await assert.rejects(read(name),/Invalid report name/);
});
