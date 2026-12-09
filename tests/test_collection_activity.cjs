const test=require('node:test');
const assert=require('node:assert/strict');
const {filterEvents}=require('../static/collection-activity.js');
const events=[{kind:'logo_added',channel:'Óčko',country:'CZ',at:'2026-12-08T12:00:00Z'},{kind:'stream_recovered',channel:'JOJ Šport',country:'SK',at:'2026-12-09T12:00:00Z'},{kind:'unknown',channel:'Bad',country:'SK',at:'2026-12-09T13:00:00Z'}];
test('sorts newest first and excludes unknown event kinds',()=>{assert.equal(filterEvents(events).length,2);assert.equal(filterEvents(events)[0].kind,'stream_recovered');});
test('filters by country, event and accent-insensitive search',()=>{assert.equal(filterEvents(events,{country:'CZ',kind:'logo_added',search:'ocko'}).length,1);assert.equal(filterEvents(events,{country:'SK',kind:'logo_added'}).length,0);});
