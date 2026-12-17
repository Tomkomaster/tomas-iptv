# Recovery research — 2026-12-17, round 2

## Streams

Compared the current upstream IPTV-org lists for HU, SK, CZ, RO, RS and AT against both audit.csv and duplicates.csv in published release 624. Those six lists yielded no additional exact URLs.

Five additional URLs are separate untested candidates, including one genuinely new video-radio identity (not a traditional TV channel). See data/recovery_candidates.json for direct provenance and broadcaster pages. TV Eger and City TV are backup paths on the same host, not independent redundancy. Euronews Romania and Nova TV Brasov are historical/community-listed candidates, not confirmed live. The Timișoara video studio is a direct Smart IPTV link published by the broadcaster. All are test-only until owner TV verification; no existing manual decisions changed.

Sporty TV ceased broadcasting 17 August 2026: https://www.sportytv.cz/zive/ . Prima Sport Czechia is a distinct successor and an existing, not-tested candidate, not a duplicate addition. The Czech Warner TV service is scheduled to cease 1 January 2027 according to the broadcaster spokesperson quoted at https://televizniweb.mediar.cz/2026/12/bezplatna-warner-tv-po-dvou-a-pul-letech-v-cesku-konci-stejne-jako-loni-v-italii/ . No premature removal.

## EPG recovery

- Life TV: official dated Slovak programme page https://www.lifetv.sk/program/ . New date-strict local parser; explicit dates, correct weekdays, unique time slots, minimum daily programme count, stops at first missing day. Never recycles stale dates.
- TV Bratislava and TV Považie: two exact reviewed mappings in pinned m.tv.sms.cz source; preserve provider's original Czech language label and site ID fingerprint. Offline replay adds precisely those two mappings, with 30 existing SK IPTV-org mappings unchanged after webtv.sk removal. Actual live programmes not yet verified.
- Unresolved after these three attempted restorations: Antik Info TV, TV Mistral, TV Nitrička, TV Nové Zámky, TV Panorama, TV 9. No generic hourly loop is invented as a dated programme schedule.

The Life TV parser regression suite passed locally (14 tests); live HTML and actual guide output still require a successful workflow and inspection. 
