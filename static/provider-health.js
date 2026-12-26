/* Read-only provider dashboard, from existing published observations. */
(function(){
  'use strict';
  const labels={healthy:'Healthy',degraded:'Partial coverage',no_live_data:'No live data',grab_data_available:'Grab data available',not_observed:'Not observed'};
  const advice={respect_access_restriction_review_source:'Respect access restrictions; review source',reduce_request_rate_review_retry_after:'Reduce request rate; review Retry-After',review_repeated_empty_results_reduce_optional_probes:'Review repeated empty results; reduce optional probes',investigate_empty_guide:'Investigate empty guide',review_missing_channels:'Review missing mappings',no_current_observation:'No current observation',continue_normal_schedule:'Continue normal schedule'};
  const valid=n=>Number.isSafeInteger(n)&&n>=0;
  const display=n=>valid(n)?String(n):'—';
  const ratio=row=>valid(row?.live)&&valid(row?.mapped)&&row.live<=row.mapped&&row.mapped>0?100*row.live/row.mapped:null;
  const rank={no_live_data:0,degraded:1,not_observed:2,grab_data_available:3,healthy:4};
  function rows(report,search='',status=''){
    const q=String(search).trim().toLowerCase();
    return Object.entries(report?.providers||{}).filter(([name,p])=>p?.current&&(!q||name.toLowerCase().includes(q))&&(!status||p.current.status===status))
      .map(([name,p])=>({name,...p})).sort((a,b)=>(rank[a.current.status]??9)-(rank[b.current.status]??9)||a.name.localeCompare(b.name));
  }
  function history(p){
    return (Array.isArray(p?.history)?p.history:[]).filter(row=>row&&/^\d{4}-\d{2}-\d{2}$/.test(row.date)&&Number.isFinite(Date.parse(row.date))).slice().sort((a,b)=>a.date.localeCompare(b.date));
  }
  function gaps(continuity,name){
    if(!Array.isArray(continuity?.channels))return null;
    return continuity.channels.filter(r=>r?.provider===name&&['no_unexpired_programmes','mapping_changed_or_untrusted'].includes(r.status)).sort((a,b)=>String(a.country).localeCompare(String(b.country))||String(a.tvg_id).localeCompare(String(b.tvg_id)));
  }
  function errorText(row){
    const errors=row?.http_errors;
    if(!errors||typeof errors!=='object'||Array.isArray(errors))return '—';
    const list=Object.entries(errors).filter(([code,n])=>/^\d{3}$/.test(code)&&valid(n)&&n>0);
    return list.length?list.sort(([a],[b])=>a.localeCompare(b)).map(([code,n])=>code+' × '+n).join(', '):'None captured';
  }
  if(typeof module!=='undefined'&&module.exports)module.exports={rows,history,gaps,ratio,errorText};
  if(typeof document==='undefined')return;
  const get=id=>document.getElementById(id);
  if(!get('providers'))return;
  const make=(tag,text,cls)=>{const el=document.createElement(tag);if(text!==undefined)el.textContent=text;if(cls)el.className=cls;return el;};
  const cell=text=>make('td',text);
  const badge=status=>make('span',labels[status]||'Unknown','badge '+(status==='healthy'?'verified':status==='no_live_data'?'rejected':status==='degraded'?'review':'base'));
  const fraction=row=>ratio(row)===null?(valid(row?.live)&&valid(row?.mapped)&&row.mapped===0?'Not mapped':'—'):display(row.live)+' / '+display(row.mapped)+' ('+ratio(row).toFixed(1)+'%)';
  let data=null,continuity=null,loading=false;
  function summary(){
    const all=rows(data);
    const counts=[['Providers',all.length],['Healthy',all.filter(p=>p.current.status==='healthy').length],['Partial coverage',all.filter(p=>p.current.status==='degraded').length],['No live data',all.filter(p=>p.current.status==='no_live_data').length],['Recovered since prior observation',all.filter(p=>p.recovered_since_previous_observation===true).length]];
    get('providerHealthSummary').replaceChildren(...counts.map(([label,n])=>{
      const card=make('div',undefined,'card');card.append(make('div',String(n),'value'),make('div',label,'label'));return card;
    }));
  }
  function render(){
    if(!data)return;
    const filtered=rows(data,get('providerSearch').value,get('providerStatus').value);
    get('providerHealthRows').replaceChildren(...filtered.map(p=>{
      const tr=make('tr'),status=make('td'),name=make('td'),button=make('button',p.name,'provider-select');
      button.type='button';button.addEventListener('click',()=>{get('providerHistorySelect').value=p.name;detail();get('providerHistorySelect').focus();});
      name.append(button);status.append(badge(p.current.status));
      const note=(advice[p.recommendation]||'Review provider')+
        (valid(p.consecutive_observed_days_without_live)&&p.consecutive_observed_days_without_live>0?' · '+p.consecutive_observed_days_without_live+' observed days without live data':'')+
        (p.recovered_since_previous_observation===true?' · Recovered since previous observation':'');
      tr.append(name,status,cell(fraction(p.current)),cell(display(p.current.retained)),cell(errorText(p.current)),cell(note));return tr;
    }));
    get('providerHealthNote').textContent=filtered.length+' of '+rows(data).length+' providers · observed '+String(data.checked_at||'unknown')+'.';
  }
  function chart(points){
    const container=get('providerHistoryChart');container.replaceChildren();
    const observed=points.filter(p=>ratio(p)!==null);
    if(!observed.length){container.append(make('p','No mapped-channel coverage observations.'));return;}
    const latest=observed[observed.length-1];
    container.append(make('h3',ratio(latest).toFixed(1)+'%'),make('p','Latest measured live / mapped coverage · '+latest.date));
    const svg=(tag,attrs)=>{const el=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(attrs))el.setAttribute(k,String(v));return el;};
    const w=780,h=240,left=45,right=20,top=12,bottom=28;
    const graph=svg('svg',{viewBox:'0 0 '+w+' '+h,role:'img','aria-label':'Observed live mapped channel coverage, percent; exact data in the following table.'});
    const first=Date.parse(points[0].date),last=Date.parse(points[points.length-1].date);
    const x=p=>first===last?(left+w-right)/2:left+(Date.parse(p.date)-first)/(last-first)*(w-left-right);
    const y=v=>h-bottom-v/100*(h-top-bottom);
    for(const n of [0,25,50,75,100]){
      graph.append(svg('line',{x1:left,y1:y(n),x2:w-right,y2:y(n),stroke:'currentColor',opacity:.14}));
      const label=svg('text',{x:left-6,y:y(n)+4,'text-anchor':'end',fill:'currentColor','font-size':11});label.textContent=n+'%';graph.append(label);
    }
    for(let i=1;i<points.length;i++){
      const a=points[i-1],b=points[i];
      if(ratio(a)!==null&&ratio(b)!==null&&Date.parse(b.date)-Date.parse(a.date)===86400000)graph.append(svg('line',{x1:x(a),x2:x(b),y1:y(ratio(a)),y2:y(ratio(b)),stroke:'var(--accent)','stroke-width':2.5}));
    }
    for(const p of observed){
      const dot=svg('circle',{cx:x(p),cy:y(ratio(p)),r:3.5,fill:'var(--accent)'});const title=svg('title',{});title.textContent=p.date+': '+fraction(p);dot.append(title);graph.append(dot);
    }
    for(const p of [points[0],...(points.length>1?[points[points.length-1]]:[])]){
      const label=svg('text',{x:x(p),y:h-6,'text-anchor':points.length===1?'middle':p===points[0]?'start':'end',fill:'currentColor','font-size':11});label.textContent=p.date;graph.append(label);
    }
    container.append(graph);
  }
  function detail(){
    const name=get('providerHistorySelect').value,p=data?.providers?.[name];
    const points=history(p);
    chart(points);
    get('providerHistoryRows').replaceChildren(...points.slice().reverse().map(row=>{
      const tr=make('tr'),s=make('td');s.append(badge(row.status));tr.append(cell(row.date),s,cell(fraction(row)),cell(display(row.retained)),cell(errorText(row)));return tr;
    }));
    const missing=gaps(continuity,name);
    get('providerGapNote').textContent=missing===null?'Continuity report unavailable.':missing.length+' selected mappings without usable programmes. Unmapped channels are not attributed to a provider.';
    get('providerGapRows').replaceChildren(...(missing||[]).map(row=>{
      const tr=make('tr');tr.append(cell(row.country||'—'),cell(row.tvg_id||'—'),cell(row.status==='mapping_changed_or_untrusted'?'Mapping changed or untrusted':'No unexpired programmes'));return tr;
    }));
  }
  async function load(file){const r=await window.IPTVReports.fetch(file,{cache:'no-store'});if(!r.ok)throw Error('HTTP '+r.status);return r.json();}
  async function init(){
    if(data||loading)return;loading=true;
    try{
      const [monitor,guide]=await Promise.all([load('epg-provider-monitor.json'),load('epg-continuity.json').catch(()=>null)]);
      if(monitor?.schema_version!==1||!monitor.providers||typeof monitor.providers!=='object')throw Error('Unsupported provider report');
      data=monitor;continuity=guide;
      for(const p of rows(data)){const option=make('option',p.name);option.value=p.name;get('providerHistorySelect').append(option);}
      summary();render();detail();
    }catch(error){get('providerHealthNote').textContent='Provider report unavailable: '+error.message;}
    finally{loading=false;}
  }
  for(const id of ['providerSearch','providerStatus'])get(id).addEventListener(id==='providerSearch'?'input':'change',render);
  get('providerHistorySelect').addEventListener('change',detail);
  function open(){if(location.hash==='#providers')init();}
  window.addEventListener('hashchange',open);open();
})();
