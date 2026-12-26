/* Independent overview: no report may block another report. */
(function () {
  'use strict';
  const validCount = n => Number.isSafeInteger(n) && n >= 0;
  function ratio(n, d) {
    return validCount(n) && validCount(d) && d > 0 && n <= d
      ? { n, d, percent: 100 * n / d, text: (100 * n / d).toFixed(1) + '%' }
      : null;
  }
  function metrics(data) {
    const logo = data.logo?.summary;
    const health = data.health?.summary;
    const epg = data.epg;
    return {
      stable: validCount(logo?.stable_logical_channels) ? logo.stable_logical_channels : null,
      streams: ratio(health?.playable, health?.total),
      programmes: ratio(epg?.channels_with_programmes, epg?.playlist_tvg_ids),
      logos: ratio(logo?.with_logo, logo?.stable_logical_channels)
    };
  }
  function markets(data, codes) {
    return codes.map(code => {
      const e = data.epg?.countries?.[code];
      const l = data.logo?.countries?.[code];
      return {code, epg: ratio(e?.channels_with_programmes, e?.playlist_tvg_ids),
        logo: ratio(l?.with_logo, l?.stable_logical_channels)};
    });
  }
  function providerRows(monitor) {
    const providers = monitor?.providers;
    if (!providers || typeof providers !== 'object') return [];
    const priority = {no_live_data: 0, degraded: 1, not_observed: 2, grab_data_available: 3, healthy: 4};
    return Object.entries(providers).filter(([, row]) => row && row.current)
      .map(([name, row]) => ({ name, status: row.current.status,
        live: row.current.live, mapped: row.current.mapped, retained: row.current.retained,
        streak: row.consecutive_observed_days_without_live,
        advice: row.recommendation }))
      .sort((a,b) => (priority[a.status] ?? 9) - (priority[b.status] ?? 9) || a.name.localeCompare(b.name));
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = {ratio, metrics, markets, providerRows};
  if (typeof document === 'undefined') return;

  const root = document.getElementById('overviewPanel');
  if (!root) return;
  const data = {};
  const failures = new Set();
  const names = {HU:'Hungary', SK:'Slovakia', CZ:'Czechia', RO:'Romania', AT:'Austria', RS:'Serbia'};
  const codes = [...document.querySelectorAll('[data-country-tab]')].map(e => e.dataset.countryTab)
    .filter(code => /^[A-Z]{2,3}$/.test(code) && code !== 'ALL');
  const reports = { logo:'logo-quality.json', health:'health.json', epg:'epg-health.json', monitor:'epg-provider-monitor.json' };
  const make = (tag, text, cls) => {
    const el = document.createElement(tag);
    if (text !== undefined) el.textContent = text;
    if (cls) el.className = cls;
    return el;
  };
  function renderMetrics() {
    const container = document.getElementById('overviewMetrics');
    const m = metrics(data);
    const cards = [
      ['Stable channels', m.stable === null ? '—' : String(m.stable), m.stable === null ? 'Inventory report unavailable' : 'Stable logical channels', '#inventory'],
      ['Stream availability', m.streams?.text ?? '—', m.streams ? m.streams.n + '/' + m.streams.d + ' tested stream URLs playable' : 'Health report unavailable', '#health'],
      ['Programme guides', m.programmes?.text ?? '—', m.programmes ? m.programmes.n + '/' + m.programmes.d + ' TVG IDs with programmes' : 'EPG report unavailable', '#epg'],
      ['Channel logos', m.logos?.text ?? '—', m.logos ? m.logos.n + '/' + m.logos.d + ' stable channels with logo URLs' : 'Logo report unavailable', '#logos']
    ];
    container.replaceChildren(...cards.map(([label, value, desc, href]) => {
      const card = make('article', undefined, 'overview-metric');
      const link = make('a', 'View details'); link.href = href;
      card.append(make('h3',label), make('div',value,'metric-number'), make('p',desc,'muted'),link);
      return card;
    }));
  }
  function bar(label, value, css) {
    const wrap = make('div');
    const heading = make('div',undefined,'metric-bar-label');
    heading.append(make('span',label),make('strong',value ? value.n + '/' + value.d + ' · ' + value.text : '—'));
    wrap.append(heading);
    if (value) {
      const p = make('progress',undefined,'metric-bar '+css);
      p.max = 100; p.value = value.percent; p.setAttribute('aria-label',label);
      wrap.append(p);
    }
    return wrap;
  }
  function renderMarkets() {
    const rows = markets(data,codes);
    document.getElementById('overviewMarkets').replaceChildren(...rows.map(row => {
      const el=make('div',undefined,'market-row');
      const title=make('strong',row.code); title.title=names[row.code] || row.code;
      el.append(title,bar('EPG',row.epg,''),bar('Logos',row.logo,'logo-bar'));
      return el;
    }));
  }
  const statusNames = {no_live_data:'No live data',degraded:'Partial coverage',not_observed:'Not observed',grab_data_available:'Grab data available',healthy:'Healthy'};
  const adviceNames = {respect_access_restriction_review_source:'Review access restrictions',reduce_request_rate_review_retry_after:'Review rate limiting',review_repeated_empty_results_reduce_optional_probes:'Review repeated empty results',investigate_empty_guide:'Investigate empty guide',review_missing_channels:'Review missing channels',no_current_observation:'No current observation',continue_normal_schedule:'Normal schedule'};
  function renderProviders() {
    const container = document.getElementById('overviewProviders');
    const rows = providerRows(data.monitor);
    if (!rows.length) { container.textContent='Provider history unavailable.'; return; }
    container.replaceChildren(...rows.slice(0,6).map(row => {
      const el=make('div',undefined,'provider-row');
      const details=make('div');
      details.append(make('strong',row.name),make('small', (validCount(row.live) && validCount(row.mapped) ? row.live+'/'+row.mapped+' live mapped channels · ' : '') + (adviceNames[row.advice] || 'Review provider')));
      const status=make('span',statusNames[row.status] || 'Unknown','badge '+(row.status==='healthy'?'verified':row.status==='no_live_data'?'rejected':row.status==='degraded'?'review':'base'));
      el.append(details,status);
      return el;
    }));
    if(rows.length>6) container.append(make('p','Showing 6 of '+rows.length+' providers, highest-priority first.','muted'));
  }
  function nav() {
    const hash=location.hash || '#overview';
    const target=document.getElementById(hash.slice(1));
    document.body.classList.toggle('detail-view',!!target?.classList.contains('dashboard-section'));
    document.body.classList.toggle('independent-view',['#browser','#history','#activity','#providers'].includes(hash));
    for (const link of document.querySelectorAll('.dashboard-view-tabs a')) {
      if(link.getAttribute('href')===hash) link.setAttribute('aria-current','page');
      else link.removeAttribute('aria-current');
    }
  }
  window.addEventListener('hashchange',nav); nav();
  Promise.all(Object.entries(reports).map(async ([key,file]) => {
    try {
      const response=await window.IPTVReports.fetch(file,{cache:'no-store'});
      if(!response.ok) throw new Error('HTTP '+response.status);
      const value=await response.json();
      if(!value || typeof value!=='object' || Array.isArray(value)) throw new Error('Invalid report');
      data[key]=value;
    } catch { failures.add(file); }
  })).then(() => {
    renderMetrics(); renderMarkets(); renderProviders();
    document.getElementById('overviewReportNote').textContent=failures.size
      ? 'Unavailable reports: '+[...failures].join(', ')+'. Missing values are shown as —.'
      : 'Latest published snapshots. Stream availability is advisory; a logo URL does not guarantee image loading.';
  });
})();
