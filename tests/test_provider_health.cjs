const test=require('node:test');
const assert=require('node:assert/strict');
const {rows,history,gaps,ratio,errorText}=require('../static/provider-health.js');
test('provider priority and filters are deterministic',()=>{
 const report={providers:{'a.test':{current:{status:'healthy'}},'b.test':{current:{status:'no_live_data'}},'c.test':{current:{status:'degraded'}}}};
 assert.deepEqual(rows(report).map(p=>p.name),['b.test','c.test','a.test']);
 assert.deepEqual(rows(report,'A.TEST','healthy').map(p=>p.name),['a.test']);
 assert.equal(rows(report,'a','degraded').length,0);
});
test('retained programmes are not counted as live; no mappings are not zero percent',()=>{
 assert.equal(ratio({live:0,mapped:2,retained:2}),0);
 assert.equal(ratio({live:2,mapped:3}),100*2/3);
 for(const row of [{live:0,mapped:0},{live:4,mapped:2},{live:null,mapped:2},{}])assert.equal(ratio(row),null);
});
test('history orders actual observations without inventing gaps',()=>{
 assert.deepEqual(history({history:[{date:'2026-12-09'},{date:'bad'},{date:'2026-12-07'}]}).map(p=>p.date),['2026-12-07','2026-12-09']);
});
test('gaps exclude live, retained and unrelated provider mappings',()=>{
 const c={channels:[{provider:'a',status:'no_unexpired_programmes',country:'SK',tvg_id:'A'},{provider:'a',status:'retained'},{provider:'a',status:'mapping_changed_or_untrusted',country:'SK',tvg_id:'B'},{provider:'b',status:'no_unexpired_programmes'}]};
 assert.deepEqual(gaps(c,'a').map(p=>p.tvg_id),['A','B']);
 assert.equal(gaps(null,'a'),null);
});
test('HTTP error counts are distinct from unavailable evidence',()=>{
 assert.equal(errorText({http_errors:{'403':26,'429':2,'200':0}}),'403 × 26, 429 × 2');
 assert.equal(errorText({http_errors:{}}),'None captured');
 assert.equal(errorText({}),'—');
});
