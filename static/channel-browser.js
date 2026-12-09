/* Stable logical channels only; no autoplay or stream probes. */
(function () {
  'use strict';
  const text = value => String(value ?? '').trim();
  const fold = value => text(value).normalize('NFD').replace(/\p{M}/gu,'').toLowerCase();
  const identity = (country,id) => text(country).toUpperCase() + '\u0000' + text(id);
  function grouped(rows,key) {
    const map = new Map();
    for(const row of rows || []) {
      const k=key(row); if(!k) continue;
      if(!map.has(k)) map.set(k,[]);
      map.get(k).push(row);
    }
    return map;
  }
  function safeLogo(value) {
    try {
      const url=new URL(text(value));
      return url.protocol==='https:' && !url.username && !url.password ? url.href : '';
    } catch {return '';}
  }
  function buildRows(report, health, continuity) {
    const channels=Array.isArray(report?.channels)?report.channels:[];
    const valid=channels.filter(row=>row && text(row.key) && text(row.name));
    const keyCounts=grouped(valid,row=>text(row.key));
    const idCounts=grouped(valid,row=>text(row.tvg_id)?identity(row.country_code,row.tvg_id):'');
    const probes=grouped(Array.isArray(health?.streams)?health.streams:[],row=>text(row?.tvg_id)?identity(row.language_code,row.tvg_id):'');
    const schedules=grouped(Array.isArray(continuity?.channels)?continuity.channels:[],row=>text(row?.tvg_id)?identity(row.country,row.tvg_id):'');
    const assessed=Array.isArray(continuity?.channels);
    return valid.filter(row=>keyCounts.get(text(row.key)).length===1).map(row=>{
      const id=text(row.tvg_id), country=text(row.country_code).toUpperCase(), scoped=identity(country,id);
      const unique=id && idCounts.get(scoped)?.length===1;
      const matches=unique?(probes.get(scoped)||[]):[];
      const epg=unique?schedules.get(scoped):null;
      const epgState=!assessed?'unknown':!id?'unavailable':!unique?'unknown':
        epg?.length===1?(['live','retained'].includes(epg[0].status)?epg[0].status:'unavailable'):
        !epg?'unavailable':'unknown';
      const heights=[...new Set(matches.filter(p=>p.success===true).map(p=>p.quality?.height)
        .filter(n=>Number.isSafeInteger(n)&&n>0&&n<=10000))].sort((a,b)=>b-a);
      return {key:text(row.key),name:text(row.name),country,id,category:text(row.group_title)||'Unclassified',
        logo:safeLogo(row.logo),logoPresent:!!text(row.logo),logoQuality:text(row.logo_quality),
        epg:epgState,provider:epg?.length===1?text(epg[0].provider):'',
        health:matches.length?(matches.some(p=>p.success===true)?'Playable probe':
          matches.some(p=>p.actionable_failure===true)?'Review probe':'Unavailable probe'):'Not assessed',
        heights,feeds:Number.isSafeInteger(row.stream_count)?row.stream_count:null,
        languages:Array.isArray(row.language_codes)?row.language_codes.map(text):[],
        sources:Array.isArray(row.sources)?row.sources.map(text):[]};
    });
  }
  function filterRows(rows,opts={}) {
    const q=fold(opts.search);
    return rows.filter(row=>(!q||fold([row.name,row.id,row.country,row.category].join(' ')).includes(q))
      &&(!opts.country||row.country===opts.country)
      &&(!opts.category||row.category===opts.category)
      &&(!opts.epg||row.epg===opts.epg)
      &&(!opts.logo||(opts.logo==='present')===row.logoPresent))
      .sort((a,b)=>(opts.sort==='country'?a.country.localeCompare(b.country):0)||a.name.localeCompare(b.name,undefined,{sensitivity:'base'})||a.key.localeCompare(b.key));
  }
  if(typeof module!=='undefined'&&module.exports) module.exports={buildRows,filterRows,safeLogo};
  if(typeof document==='undefined')return;
  const root=document.getElementById('browser');
  if(!root)return;
  const get=id=>document.getElementById(id);
  const fields={search:'browserSearch',country:'browserCountry',category:'browserCategory',epg:'browserEpg',logo:'browserLogo',sort:'browserSort'};
  const make=(tag,value,cls)=>{const el=document.createElement(tag);if(value!==undefined)el.textContent=value;if(cls)el.className=cls;return el;};
  let rows=[],limit=48,loaded=false;
  const count=get('browserCount'),grid=get('browserGrid'),more=get('browserMore');
  const epgLabels={live:'EPG available',retained:'Retained EPG',unavailable:'No usable EPG',unknown:'EPG not assessed'};
  function card(row){
    const el=make('article',undefined,'browser-card');
    const visual=make('div',undefined,'browser-art');
    const fallback=make('span',row.name.slice(0,2).toUpperCase(),'browser-placeholder');
    visual.append(fallback);
    if(row.logo){
      const img=make('img');img.alt='';img.loading='lazy';img.decoding='async';img.referrerPolicy='no-referrer';
      img.addEventListener('load',()=>{fallback.hidden=true;});
      img.addEventListener('error',()=>{img.remove();fallback.hidden=false;});
      img.src=row.logo;visual.append(img);
    }
    const label=make('div',undefined,'browser-label');
    label.append(make('h3',row.name),make('p',row.country+' · '+row.category,'muted'));
    const facts=make('div',undefined,'browser-facts');
    facts.append(make('span',epgLabels[row.epg],'badge '+(row.epg==='live'?'verified':row.epg==='retained'?'tv':'base')),
      make('span',row.health,'badge '+(row.health==='Playable probe'?'verified':row.health==='Review probe'?'review':'base')));
    const details=make('details');details.append(make('summary','Channel details'));
    const dl=make('dl');
    for(const [key,value] of [
      ['TVG ID',row.id||'Missing'],['EPG provider',row.provider||'Not established'],
      ['Declared HLS height',row.heights.length?row.heights.map(n=>n+'p').join(', '):'Not assessed'],
      ['Stable feeds',row.feeds===null?'Not assessed':String(row.feeds)],
      ['Languages',row.languages.join(', ')||'Not recorded'],
      ['Logo',row.logoPresent?row.logoQuality||'URL present':'Missing'],
      ['Sources',row.sources.join(', ')||'Not recorded']]){
      dl.append(make('dt',key),make('dd',value));
    }
    details.append(dl);el.append(visual,label,facts,details);return el;
  }
  function render(){
    if(!loaded)return;
    const options=Object.fromEntries(Object.entries(fields).map(([k,id])=>[k,get(id).value]));
    const filtered=filterRows(rows,options);
    grid.replaceChildren(...filtered.slice(0,limit).map(card));
    count.textContent='Showing '+Math.min(filtered.length,limit)+' of '+filtered.length+' matching stable channels ('+rows.length+' total).';
    if(!filtered.length)grid.append(make('p','No channels match these filters.','muted'));
    more.hidden=filtered.length<=limit;
  }
  function fill(id,values){
    const select=get(id);
    for(const value of [...new Set(values.filter(Boolean))].sort((a,b)=>a.localeCompare(b))){
      const opt=make('option',value);opt.value=value;select.append(opt);
    }
  }
  for(const [k,id] of Object.entries(fields))get(id).addEventListener(k==='search'?'input':'change',()=>{limit=48;render();});
  more.addEventListener('click',()=>{limit+=48;render();});
  async function load(file){try{const response=await fetch(file,{cache:'no-store'});if(!response.ok)throw Error('HTTP '+response.status);return await response.json();}catch{return null;}}
  async function init(){
    if(loaded||root.dataset.loading==='yes')return;
    root.dataset.loading='yes';
    const [report,health,continuity]=await Promise.all([load('report.json'),load('health.json'),load('epg-continuity.json')]);
    if(!Array.isArray(report?.channels)){count.textContent='Stable inventory unavailable. Use the existing inventory section.';root.dataset.loading='no';return;}
    rows=buildRows(report,health,continuity);
    fill('browserCountry',rows.map(r=>r.country));fill('browserCategory',rows.map(r=>r.category));
    loaded=true;render();
  }
  function onHash(){if(location.hash==='#browser')init();}
  window.addEventListener('hashchange',onHash);onHash();
})();
