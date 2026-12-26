/* Browser smoke test of generated HTML and assets. Never contact external providers. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {chromium}=require('playwright');

const BASE='http://127.0.0.1:8765';
const current={date:'2026-12-09',status:'healthy',live:2,mapped:2,retained:0,http_errors:{}};
const fixtures={
  'epg-provider-monitor.json':{schema_version:1,checked_at:'2026-12-09T12:00:00Z',providers:{
    'example.test':{current,history:[{...current,date:'2026-12-08',live:0,status:'no_live_data',http_errors:{'403':2}},current],
      consecutive_observed_days_without_live:0,recovered_since_previous_observation:true,recommendation:'continue_normal_schedule'}}},
  'epg-continuity.json':{schema_version:1,channels:[{country:'SK',provider:'example.test',tvg_id:'Example.sk',status:'no_unexpired_programmes'}]},
  'collection-history.json':{schema_version:1,days:[{date:'2026-12-08',stable_channels:340},{date:'2026-12-09',stable_channels:341,logos:{n:273,d:341},countries:{SK:{stable_channels:60}}}]},
  'collection-activity.json':{schema_version:1,baseline_available:true,retention_days:90,events:[{at:'2026-12-09T12:00:00Z',kind:'logo_added',channel:'Óčko',country:'CZ',key:'CZ:id:example'}]}
};
async function run(){
 const browser=await chromium.launch({headless:true});
 try {
  for(const viewport of [{width:1280,height:800},{width:390,height:844}]){
   const context=await browser.newContext({viewport,acceptDownloads:true});
   const page=await context.newPage(),errors=[],requests=new Map();
   page.on('pageerror',error=>errors.push(error.message));
   await page.route('**/*',async route=>{
     const url=new URL(route.request().url());
     if(url.origin!==BASE){await route.abort();return;}
     const name=url.pathname.slice(1);
     if(/\.(json|csv)$/.test(name))requests.set(name,(requests.get(name)||0)+1);
     if(Object.hasOwn(fixtures,name)){await route.fulfill({json:fixtures[name]});return;}
     await route.continue();
   });
   await page.goto(BASE+'/index.html',{waitUntil:'domcontentloaded'});
   await page.locator('#overviewMetrics .metric-number').first().waitFor();
   await page.waitForFunction(()=>document.querySelector('#overviewReportNote').textContent.includes('Latest published')||document.querySelector('#overviewReportNote').textContent.includes('Unavailable reports'));
   assert.equal(await page.locator('.dashboard-view-tabs a[aria-current="page"]').getAttribute('href'),'#overview');
   const overflow=async()=>assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>window.innerWidth+2),false,'Page overflows '+viewport.width+'px viewport');
   await overflow();
   await page.locator('.dashboard-view-tabs a[href="#browser"]').click();
   await page.locator('.browser-card').first().waitFor();
   assert.equal(await page.locator('#countryTabs').isVisible(),false);
   const name=await page.locator('.browser-card h3').first().textContent();
   await page.locator('#browserSearch').fill(name);
   const star=page.locator('.browser-card .personal-star').first();
   await star.click();
   assert.equal(await star.getAttribute('aria-pressed'),'true');
   assert.equal(await page.evaluate(()=>document.activeElement?.dataset.personalAction),'favourite');
   await page.locator('#personalName').fill('QA collection');
   await page.locator('#personalCreate').click();
   const target=await page.locator('#personalTarget').inputValue();
   assert.ok(target);
   await page.locator('.browser-card button[data-personal-action="member"]').first().click();
   await page.locator('#personalView').selectOption('collection:'+target);
   assert.equal(await page.locator('.browser-card').count(),1);
   const backup=page.waitForEvent('download');
   await page.locator('#personalBackup').click();
   const file=await backup;
   assert.equal(file.suggestedFilename(),'tomas-iptv-collections.json');
   const saved=JSON.parse(fs.readFileSync(await file.path(),'utf8'));
   assert.equal(saved.preferences.collections[0].keys.length,1);
   await page.reload({waitUntil:'domcontentloaded'});
   await page.locator('.browser-card').first().waitFor();
   await page.locator('#personalView').selectOption('favourites');
   assert.equal(await page.locator('.browser-card').count(),1);
   await overflow();
   await page.locator('.dashboard-view-tabs a[href="#history"]').click();
   await page.locator('#historyChart svg').waitFor();
   await page.locator('#historyMetric').selectOption('logos');
   assert.match(await page.locator('#historyChart h3').textContent(),/80\.1%/);
   await overflow();
   await page.locator('.dashboard-view-tabs a[href="#activity"]').click();
   await page.locator('.activity-event').first().waitFor();
   await page.locator('#activitySearch').fill('ocko');
   assert.equal(await page.locator('.activity-event').count(),1);
   await overflow();
   await page.locator('.dashboard-view-tabs a[href="#providers"]').click();
   await page.locator('#providerHistoryChart svg').waitFor();
   assert.match(await page.locator('#providerGapNote').textContent(),/1 selected/);
   assert.equal(await page.locator('#providerHealthRows tr').count(),1);
   await overflow();
   await page.locator('.dashboard-view-tabs a[href="#overview"]').click();
   // Hash navigation and its event handler may finish after click() returns.
   // Wait for the actual view and active navigation state, not an arbitrary sleep.
   await page.locator('#overviewPanel').waitFor({state:'visible',timeout:5000});
   await page.locator('.dashboard-view-tabs a[href="#overview"][aria-current="page"]').waitFor({state:'visible',timeout:5000});
   assert.equal(await page.locator('#providers').isVisible(),false);
   assert.equal(await page.locator('#overviewPanel').isVisible(),true);
   assert.deepEqual(errors,[],'Uncaught browser errors');
   // Per-document reuse: initial and reload each need at most one read of shared data.
   for(const name of ['health.json','logo-quality.json','epg-provider-monitor.json'])
     assert.ok((requests.get(name)||0)<=2,name+' fetched repeatedly');
   console.log('Browser smoke passed: '+viewport.width+'x'+viewport.height);
   await context.close();
  }
 }finally{await browser.close();}
}
run().catch(error=>{console.error(error);process.exitCode=1;});
