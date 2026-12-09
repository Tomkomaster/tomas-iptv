const test = require('node:test');
const assert = require('node:assert/strict');
const {ratio, metrics, markets, providerRows} = require('../static/dashboard-overview.js');

test('ratios validate denominators and preserve genuine zero', () => {
  assert.equal(ratio(0, 10).text, '0.0%');
  for (const pair of [[0,0],[11,10],[-1,10],[null,10],['1',10],[1,undefined]]) {
    assert.equal(ratio(...pair), null);
  }
});
test('headline metrics use actual separate published denominators', () => {
  const result = metrics({
    logo:{summary:{stable_logical_channels:341,with_logo:273}},
    health:{summary:{total:341,playable:296}},
    epg:{playlist_tvg_ids:293,channels_with_programmes:160}
  });
  assert.equal(result.stable,341);
  assert.equal(result.programmes.text,'54.6%');
  assert.equal(result.logos.text,'80.1%');
  assert.equal(result.streams.text,'86.8%');
});
test('missing report does not affect other headline or market metrics', () => {
  const data = {logo:{summary:{stable_logical_channels:2,with_logo:1},
    countries:{HU:{stable_logical_channels:2,with_logo:1}}}};
  assert.equal(metrics(data).programmes,null);
  assert.equal(metrics(data).logos.text,'50.0%');
  const rows = markets(data,['HU','SK']);
  assert.equal(rows[0].epg,null);
  assert.equal(rows[0].logo.text,'50.0%');
  assert.equal(rows[1].logo,null);
});
test('provider watch prioritizes unavailable and partial results, retains counts', () => {
  const result = providerRows({providers:{
    'healthy.test':{current:{status:'healthy',live:3,mapped:3}},
    'missing.test':{current:{status:'no_live_data',live:0,mapped:2,retained:2}},
    'partial.test':{current:{status:'degraded',live:1,mapped:2}}
  }});
  assert.deepEqual(result.map(r=>r.name),['missing.test','partial.test','healthy.test']);
  assert.equal(result[0].retained,2);
  assert.deepEqual(providerRows(null),[]);
});
