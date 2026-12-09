const test=require('node:test');
const assert=require('node:assert/strict');
const {series}=require('../static/collection-history.js');
const data={days:[
 {date:'2026-11-01',stable_channels:340},
 {date:'2026-12-07',stable_channels:341,logos:{n:273,d:341},countries:{HU:{logos:{n:40,d:50}}}},
 {date:'2026-12-09',stable_channels:342,logos:{n:0,d:342},countries:{HU:{logos:{n:41,d:50}}}}
]};
test('calendar windows and count metrics preserve missing days',()=>{
 assert.deepEqual(series(data,'','stable_channels',7).map(p=>p.date),['2026-12-07','2026-12-09']);
 assert.equal(series(data,'','stable_channels',365).length,3);
});
test('country percentages use their own denominator',()=>{
 assert.deepEqual(series(data,'HU','logos',7).map(p=>p.value),[80,82]);
});
test('zero numerator is valid, unknown and zero denominator are not',()=>{
 assert.equal(series(data,'','logos',7)[1].value,0);
 assert.equal(series(data,'SK','logos',7)[0].value,null);
 assert.equal(series({days:[{date:'2026-12-09',logos:{n:0,d:0}}]},'','logos',7)[0].value,null);
});
