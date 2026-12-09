/* Daily chart; no fabricated points or interpolated dates. */
(function(){
  'use strict';
  function series(history,country,metric,period){
    const rows=Array.isArray(history?.days)?history.days:[];
    const valid=rows.filter(x=>x&&/^\d{4}-\d{2}-\d{2}$/.test(x.date)&&Number.isFinite(Date.parse(x.date))).sort((a,b)=>a.date.localeCompare(b.date));
    if(!valid.length)return [];
    const last=Date.parse(valid[valid.length-1].date);
    const cutoff=last-(period-1)*86400000;
    return valid.filter(x=>Date.parse(x.date)>=cutoff).map(row=>{
      const source=country?row.countries?.[country]:row;
      const raw=source?.[metric];
      const isCount=metric==='stable_channels';
      const validCount=x=>Number.isSafeInteger(x)&&x>=0;
      const value=isCount?(validCount(raw)?raw:null):
        (validCount(raw?.n)&&validCount(raw?.d)&&raw.d>0&&raw.n<=raw.d?100*raw.n/raw.d:null);
      return {date:row.date,value,detail:value===null?'—':isCount?String(value):raw.n+'/'+raw.d};
    });
  }
  if(typeof module!=='undefined'&&module.exports)module.exports={series};
  if(typeof document==='undefined')return;
  const get=id=>document.getElementById(id);
  const root=get('history');if(!root)return;
  const make=(tag,text)=>{const el=document.createElement(tag);if(text!==undefined)el.textContent=text;return el;};
  const svg=(tag,attrs)=>{const el=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(attrs))el.setAttribute(k,String(v));return el;};
  let history=null,loading=false;
  function render(){
    if(!history)return;
    const metric=get('historyMetric').value,period=Number(get('historyPeriod').value),country=get('historyCountry').value;
    const points=series(history,country,metric,period);
    const observed=points.filter(p=>p.value!==null);
    const chart=get('historyChart'),table=get('historyRows');
    table.replaceChildren(...points.map(p=>{const tr=make('tr');tr.append(make('td',p.date),make('td',p.value===null?'Not assessed':metric==='stable_channels'?String(p.value):p.value.toFixed(1)+'%'),make('td',p.detail));return tr;}));
    chart.replaceChildren();
    get('historyStatus').textContent=observed.length+' observed values in '+period+'-day window; '+(points.length-observed.length)+' snapshots without this metric. History starts '+(history.days?.[0]?.date||'—')+'.';
    if(!observed.length){chart.append(make('p','No measured data for this selection.'));return;}
    const latest=observed[observed.length-1];
    const heading=make('h3',metric==='stable_channels'?String(latest.value):latest.value.toFixed(1)+'%');
    const desc=make('p','Latest measured value · '+latest.date+' · '+latest.detail);
    chart.append(heading,desc);
    const w=780,h=260,left=52,right=20,top=16,bottom=32;
    const graph=svg('svg',{viewBox:'0 0 '+w+' '+h,role:'img','aria-label':'Daily observed values. See data table for exact figures.'});
    const minDate=Date.parse(points[0].date),maxDate=Date.parse(points[points.length-1].date);
    const maxY=metric==='stable_channels'?Math.max(1,Math.ceil(Math.max(...observed.map(p=>p.value))/10)*10):100;
    const x=p=>maxDate===minDate?(left+w-right)/2:left+(Date.parse(p.date)-minDate)/(maxDate-minDate)*(w-left-right);
    const y=v=>h-bottom-v/maxY*(h-top-bottom);
    for(let i=0;i<=4;i++){
      const v=maxY*i/4,yy=y(v);
      graph.append(svg('line',{x1:left,y1:yy,x2:w-right,y2:yy,stroke:'currentColor',opacity:.14}));
      const label=svg('text',{x:left-8,y:yy+4,'text-anchor':'end',fill:'currentColor','font-size':11});label.textContent=Number(v.toFixed(1));graph.append(label);
    }
    // Link only adjacent observed calendar days, never bridge missing data.
    for(let i=1;i<points.length;i++){
      const a=points[i-1],b=points[i];
      if(a.value!==null&&b.value!==null&&Date.parse(b.date)-Date.parse(a.date)===86400000)
        graph.append(svg('line',{x1:x(a),x2:x(b),y1:y(a.value),y2:y(b.value),stroke:'var(--accent)','stroke-width':2.5}));
    }
    for(const p of observed){
      const dot=svg('circle',{cx:x(p),cy:y(p.value),r:3.5,fill:'var(--accent)'});
      const title=svg('title',{});title.textContent=p.date+': '+p.detail;dot.append(title);graph.append(dot);
    }
    for(const p of [points[0],...(points.length>1?[points[points.length-1]]:[])]){
      const label=svg('text',{x:x(p),y:h-8,'text-anchor':points.length===1?'middle':p===points[0]?'start':'end',fill:'currentColor','font-size':11});label.textContent=p.date;graph.append(label);
    }
    chart.append(graph);
  }
  async function init(){
    if(history||loading)return;loading=true;
    try{
      const response=await window.IPTVReports.fetch('collection-history.json',{cache:'no-store'});
      if(!response.ok)throw Error('HTTP '+response.status);
      const data=await response.json();
      if(data?.schema_version!==1||!Array.isArray(data.days))throw Error('Unsupported history format');
      history=data;
      const countries=[...new Set(data.days.flatMap(row=>Object.keys(row.countries||{})))].sort();
      for(const country of countries){const option=make('option',country);option.value=country;get('historyCountry').append(option);}
      render();
    }catch(error){get('historyStatus').textContent='History unavailable: '+error.message;}
    finally{loading=false;}
  }
  for(const id of ['historyPeriod','historyCountry','historyMetric'])get(id).addEventListener('change',render);
  function open(){if(location.hash==='#history')init();}
  window.addEventListener('hashchange',open);open();
})();
