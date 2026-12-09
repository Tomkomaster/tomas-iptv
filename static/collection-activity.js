/* Observed channel changes, independent of personal preferences. */
(function(){
  'use strict';
  const labels={channel_added:'Channel added',channel_removed:'Channel removed',stream_recovered:'Stream check recovered',stream_degraded:'Stream check degraded',epg_available:'EPG became available',epg_lost:'EPG lost',logo_added:'Logo URL added',logo_removed:'Logo URL removed'};
  const fold=x=>String(x??'').normalize('NFD').replace(/\p{M}/gu,'').toLowerCase();
  function filterEvents(events,options={}){
    const q=fold(options.search).trim();
    return events.filter(e=>e&&Object.hasOwn(labels,e.kind)&&
      (!options.country||e.country===options.country)&&(!options.kind||e.kind===options.kind)&&
      (!q||fold(e.channel).includes(q))).sort((a,b)=>String(b.at).localeCompare(String(a.at)));
  }
  if(typeof module!=='undefined'&&module.exports)module.exports={filterEvents,labels};
  if(typeof document==='undefined')return;
  const get=id=>document.getElementById(id);
  if(!get('activity'))return;
  const make=(tag,text,cls)=>{const el=document.createElement(tag);if(text!==undefined)el.textContent=text;if(cls)el.className=cls;return el;};
  let data=null,loading=false,limit=50;
  function render(){
    if(!data)return;
    const filtered=filterEvents(data.events,{country:get('activityCountry').value,kind:get('activityKind').value,search:get('activitySearch').value});
    const list=get('activityList');
    list.replaceChildren(...filtered.slice(0,limit).map(e=>{
      const row=make('article',undefined,'activity-event');
      const body=make('div');body.append(make('strong',e.channel),make('p',e.country+' · '+String(e.at),'muted'));
      const label=make('span',labels[e.kind],'badge '+(['channel_added','stream_recovered','epg_available','logo_added'].includes(e.kind)?'verified':'review'));
      row.append(body,label);return row;
    }));
    if(!filtered.length)list.append(make('p',data.baseline_available?'No matching observed changes.':'Baseline established; changes will be recorded after subsequent successful builds.','muted'));
    get('activityStatus').textContent='Showing '+Math.min(filtered.length,limit)+' of '+filtered.length+' matching events. Retention: up to '+data.retention_days+' days.';
    get('activityMore').hidden=filtered.length<=limit;
  }
  async function init(){
    if(data||loading)return;loading=true;
    try{
      const response=await window.IPTVReports.fetch('collection-activity.json',{cache:'no-store'});
      if(!response.ok)throw Error('HTTP '+response.status);
      const value=await response.json();
      if(value?.schema_version!==1||!Array.isArray(value.events))throw Error('Unsupported activity report');
      data=value;
      for(const country of [...new Set(data.events.map(e=>e.country).filter(Boolean))].sort()){
        const opt=make('option',country);opt.value=country;get('activityCountry').append(opt);
      }
      for(const [kind,label] of Object.entries(labels)){
        const opt=make('option',label);opt.value=kind;get('activityKind').append(opt);
      }
      render();
    }catch(error){get('activityStatus').textContent='Activity unavailable: '+error.message;}
    finally{loading=false;}
  }
  for(const id of ['activityCountry','activityKind','activitySearch'])get(id).addEventListener(id==='activitySearch'?'input':'change',()=>{limit=50;render();});
  get('activityMore').addEventListener('click',()=>{limit+=50;render();});
  function open(){if(location.hash==='#activity')init();}
  window.addEventListener('hashchange',open);open();
})();
