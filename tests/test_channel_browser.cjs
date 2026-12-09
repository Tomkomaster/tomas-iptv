const test = require('node:test');
const assert = require('node:assert/strict');
const {buildRows,filterRows,safeLogo} = require('../static/channel-browser.js');
const report={channels:[
  {key:'SK:canonical:joj',name:'JOJ Šport',country_code:'SK',tvg_id:'JOJSport.sk',group_title:'Sports',logo:'https://example.test/joj.png',stream_count:1},
  {key:'HU:id:m4',name:'M4 Sport',country_code:'HU',tvg_id:'M4Sport.hu',group_title:'Sports',stream_count:1},
  {key:'SK:name:local',name:'Local TV',country_code:'SK',tvg_id:'',group_title:'Local'}
],audit:{channels:[{name:'Rejected TV'}]}};
test('only stable logical inventory is rendered, accent insensitive search',()=>{
  const rows=buildRows(report,null,null);
  assert.equal(rows.length,3);
  assert.equal(filterRows(rows,{search:'joj sport'})[0].name,'JOJ Šport');
  assert.equal(filterRows(rows,{country:'HU',category:'Sports'}).length,1);
  assert.equal(filterRows(rows,{logo:'missing'}).length,2);
  assert.equal(rows.every(r=>r.epg==='unknown'),true);
});
test('health and programme evidence require exact country and ID',()=>{
  const health={streams:[{language_code:'SK',tvg_id:'JOJSport.sk',success:true,quality:{height:1080}},{language_code:'HU',tvg_id:'JOJSport.sk',success:true,quality:{height:2160}}]};
  const epg={channels:[{country:'SK',tvg_id:'JOJSport.sk',status:'retained',provider:'example.test'}]};
  const rows=buildRows(report,health,epg);
  assert.deepEqual(rows[0].heights,[1080]);
  assert.equal(rows[0].epg,'retained');
  assert.equal(rows[1].epg,'unavailable');
  assert.equal(rows[2].health,'Not assessed');
});
test('identity collisions do not inherit ambiguous health or EPG',()=>{
  const duplicate={...report.channels[0],key:'SK:name:other',name:'Other'};
  const rows=buildRows({channels:[report.channels[0],duplicate]}, {streams:[{language_code:'SK',tvg_id:'JOJSport.sk',success:true}]},{channels:[]});
  assert.equal(rows.length,2);
  assert.equal(rows.every(r=>r.health==='Not assessed'&&r.epg==='unknown'),true);
});
test('logo URLs must be HTTPS without credentials',()=>{
  assert.equal(safeLogo('https://example.test/a.png'),'https://example.test/a.png');
  for(const value of ['javascript:alert(1)','http://example.test/a.png','https://user:pass@example.test/a.png','data:image/png;base64,abc','/local.png']) assert.equal(safeLogo(value),'');
});
