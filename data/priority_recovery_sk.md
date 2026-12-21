# Slovak priority channel recovery — 2026-12-21

Owner priority: restore Markíza, TV JOJ, JOJ Plus, JOJ Krimi, Doma and Dajto before broad regional expansion. Follow-up: Jojko, JOJ Svet and Markíza TN Live. Preserve all prior exact-URL device audits.

## Findings

| Channel | Previously recorded state | Current official viewing route | Recovery decision |
| --- | --- | --- | --- |
| Markíza | Earlier PC pass; TV failed 2026-12-16 | Voyo subscription | Seek documented authorized portable feed; no new candidate confirmed |
| TV JOJ | Earlier PC pass on an alternative; TV failed 2026-12-16 | JOJ play FREE, registration | Seek current authorized portable source; older direct broadcaster and relay alternatives failed |
| JOJ Plus | Earlier PC pass on an alternative; TV failed 2026-12-16 | JOJ play FREE, registration | Seek current authorized portable source; historical 540p endpoint has subsequent dead-link report |
| JOJ Krimi (formerly WAU) | Earlier PC pass on an alternative; TV failed 2026-12-16 | JOJ play FREE, registration | Retain JOJWAU.sk existing EPG identity; do not relabel distinct channels or recycle rejected URLs |
| Doma | Earlier PC pass; TV failed 2026-12-16 | Voyo subscription | No new authorized M3U candidate confirmed |
| Dajto | Earlier PC pass; TV failed 2026-12-16 | Voyo subscription | No new authorized M3U candidate confirmed |
| Jojko / JOJ Svet | Earlier PC pass; TV failed 2026-12-16 | JOJ play offers broader premium channel selection; exact entitlement needs confirmation | No new authorized M3U candidate confirmed |
| Markíza TN Live | Earlier PC pass; TV failed 2026-12-16 | TNLIVE.sk free news stream (scheduled weekday service) | Prior third-party lead also listed unreachable on 2026-12-21; seek official portable source |

Earlier PC results are historical, not new playback confirmations. Official web player/app availability is not equivalent to a portable M3U stream. Do not claim a channel works in the playlist without device testing; avoid token/session extraction, DRM circumvention or guessed provider URLs.

## Research evidence
- JOJ Group describes the current FREE lineup including JOJ, JOJ Plus, JOJ Krimi and JOJ 24: https://www.jojgroup.sk/jg-brand-types/tv/
- Broadcaster confirms WAU successor JOJ Krimi: https://www.joj.sk/clanok/1177059-joj-krimi-rozsiruje-krimi-svet-jojky-moderatori-hovoria-o-este-vaecsej-davke-napaetia
- JOJ play registration / FREE details: https://www.joj.sk/clanok/1042979-joj-play-oslavuje-narodeniny-a-dakuje-viac-nez-600-000-pouzivatelom
- Official live page sends viewers to JOJ play: https://www.joj.sk/live/1-joj
- Voyo channel availability: https://voyo.markiza.sk/voyo-original
- TN Live official launch and free access: https://www.markiza.sk/clanok/972110-nova-era-spravodajstva-sa-zacina-tv-markiza-spustila-prelomovy-digitalny-projekt-tn-live
- Historical JOJ Plus endpoint directory: https://database.freetuxtv.net/WebStream/10908 (2025 report says does not work; do not promote as fresh)
- Historical JOJ CDN issue: https://github.com/iptv-org/iptv/issues/16742 (already tested)
- External channel signal report: https://free-tv.github.io/IPTV/ (TN Live old relay unreachable; not a new independent device test)

## Next candidate gate

Confirm provider authorization and stable, plain HLS/MPEG-TS availability; compare exact URL against audit history; inspect codec/container if accessible; queue only new or explicitly approved retests in TV Testing. If the owner has a compatible subscription or authorized local TV tuner, investigate documented integration instead of copying protected provider URLs. No new URLs were promoted in this review.

## Follow-up — 2026-12-21

- Current iptv-org Slovakia raw playlist lists a distinct `MarkizaTNLive.sk@SD` HbbTV CDN URL absent from the manual audit and recovery-candidate history. Queued **only** for PC and TV tests, not approved for stable publication. The URL is sourced from the configured upstream rather than duplicated in extras. Official broadcaster site: https://tnlive.sk/ ; discovery: https://github.com/iptv-org/iptv/blob/master/streams/sk.m3u . Confirm actual programme and country identity, not merely a playable slate. Prior relay failure remains unchanged.
- JOJ Group and the terrestrial operator confirm free-to-air JOJ, Plus, WAU and JOJ 24 distribution ended on 2026-01-01. JOJ play remains the free official online route; antenna reception of these commercial services is not a free substitute. https://www.jojgroup.sk/joj-group-ukonci-vysielanie-v-ramci-volneho-sirenia-nadalej-zostava-pristupna-vsetkym-divakom/ ; https://plustelka.sk/aktuality-detail/58
- The current Slovakia upstream Arena Sport 1/2 endpoints were already tested unsuccessfully on TV; no retest queued. No verified current direct primary Markíza, TV JOJ, JOJ Plus, JOJ Krimi, Doma or Dajto replacement identified.

## SK / HU / CZ follow-up batch — 2026-12-21

Owner requested a larger combined batch, without testing individual additions immediately. Retain the pending Markíza TN Live trial and append six exact new candidates (two HU, one SK, three CZ); all remain pending PC and TV. Four are current configured IPTV-org raw-source URLs (Duna World HD, TA3, Prima Krimi, Prima MAX); Putnok and Óčko Star are separately sourced public leads. Direct-source rights, stream contents, reachability and device compatibility have not been independently confirmed. Do not circumvent registration, DRM, regional restrictions or provider access controls. Prior audits remain unchanged.

### Lower-priority or held leads

- Markíza: Free-TV's Panaccess lead was also discussed in https://github.com/iptv-org/iptv/issues/16741, with a subsequent April 2026 failure report. Do not queue this weak, unverified commercial distribution lead; official entitlement still needs confirmation. No newly established portable TV JOJ, JOJ Plus, JOJ Krimi, Doma or Dajto feed.
- Sporty TV (CZ): ordinary broadcasting ended 17 August 2026; its successor Prima Sport is already represented by a separate verified feed. https://www.parabola.cz/zpravicky/41605/sporty-tv-ukoncila-vysilani/
- Fashion TV Czech & Slovak: local linear service discontinued in April 2026. Do not treat international Fashion TV as the same localized channel. https://www.mediaguru.cz/fashion-tv-oficialne-potvrdila-konec-cesko-slovenske-mutace
- TV Natura (CZ): broadcaster confirms ending its web linear broadcast in June 2024. https://www.tvnatura.cz/
- Warner TV (CZ): reports announce normal broadcasting ends on 1 January 2027; as of 21 December 2026 the service is not yet recorded as closed. Deprioritize short-lived replacement hunting; retain previous device tests. https://televizniweb.mediar.cz/2026/12/bezplatna-warner-tv-po-dvou-a-pul-letech-v-cesku-konci-stejne-jako-loni-v-italii/
- PAX TV, Heti TV, Neshama TV (HU) and TV Gimi (CZ): official sites exist, but no new independently confirmed public portable continuous source found. Do not promote old failed URLs, webpage links or video-on-demand as linear feeds.
