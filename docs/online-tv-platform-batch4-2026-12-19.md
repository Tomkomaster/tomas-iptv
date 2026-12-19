# Online television platform-associated batch 4 — 2026-12-19

Owner-approved single test batch originally appended to the main playlist as the `TV Testing` group. On 2026-12-19, the owner confirmed all 51 channels worked after the requested PC VLC and Hisense VIDAA test. All 51 exact audit entries are now marked working on both devices and the temporary trial allowlist is removed. Expected stable inventory: 556 streams (505 previous + 51 newly verified). No separate language/EPG or long-term uptime verification was performed.

## Scope and method

Investigated broadcasters and channels associated with YouTube Live, Plex, Rakuten TV, The Roku Channel and Pluto TV. Platform guides are discovery sources, not media sources. A broadcaster may operate several language or regional services; the association sometimes applies to the broadcaster brand rather than the precise feed. The channel list does not assert availability on every named platform in Slovakia. No platform stream URL extraction, authentication or DRM bypass, location evasion, proxying, or restreaming was performed. No platform client integration is claimed.

Screened 70 distinct candidate URLs, including alternatives for CBS local feeds. Direct HLS candidates were collected from public live-player markup, broadcaster-hosted media feeds and independently indexed broadcaster-specific/CDN feeds associated with public broadcaster programming. Index evidence is a discovery lead, not a blanket licensing guarantee. A short H.264/AAC sample was decoded and three spaced video frames visually reviewed. Where direct network player decoding timed out, current unencrypted HLS media samples were fetched and decoded offline. Resolutions below describe sampled variants, not maximum available quality. The sample does not establish full-time uptime, audio audibility, language, EPG coverage, or the user's regional/device compatibility.

51 selected; 19 excluded, including stale, inaccessible, visually unhelpful or insufficiently substantiated streams. Trace variants returned 403; old CBS URLs often returned errors, but current publicly published CBS local player sources worked. Baltimore and Sacramento showed filler/loading imagery, so were not selected. Newsmax 2 was not selected due to insufficient source evidence. Sky News uses the public web player's unchanged ad configuration. CBS News 24/7 showed a CBS promotional transition. Some Euronews services were showing the same programme with different localized text, consistent with regional variants rather than distinct programme schedules. No quotas were filled with unrelated channels.

## Test list

| Channel | Country | Observed video | Type | Platform research association | Independent broadcaster site |
|---|---|---|---|---|---|
| Al Arabiya | AE | 640x360 | News | YouTube | https://www.alarabiya.net/live-stream |
| Al Hadath | AE | 640x360 | News | YouTube | https://www.alhadath.net/live-stream |
| Sky News Arabia | AE | 960x540 | News | YouTube | https://www.skynewsarabia.com/live |
| ABC News (Australia) | AU | 1024x576 | News | YouTube | https://www.abc.net.au/news/newschannel |
| CGTN Documentary | CN | 640x360 | Documentary | Rakuten/broadcaster brand | https://www.cgtn.com/channel/documentary |
| CGTN French | CN | 1920x1080 | News | YouTube/broadcaster brand | https://francais.cgtn.com/ |
| CGTN Spanish | CN | 1920x1080 | News | YouTube/broadcaster brand | https://espanol.cgtn.com/ |
| TV5MONDE Info | FR | 960x540 | News | YouTube/broadcaster brand | http://www.tv5monde.com/ |
| Aaj Tak | IN | 718x404 | News | YouTube | https://www.aajtak.in/livetv |
| Euronews Polski | PL | 854x480 | News | YouTube/broadcaster brand | https://pl.euronews.com/ |
| Bloomberg Originals | US | 640x360 | Documentary | Roku/broadcaster brand | https://www.bloomberg.com/originals/live |
| Fox Weather | US | 768x432 | Weather | Roku/Pluto | https://www.foxweather.com/ |
| CGTN | CN | 640x360 | News | Rakuten/YouTube | https://www.cgtn.com/tv |
| DW English | DE | 960x540 | News | Rakuten/YouTube | https://www.dw.com/en/live-tv/channel-english |
| DW Español | DE | 960x540 | News | YouTube/broadcaster brand | https://www.dw.com/es/live-tv/channel-spanish |
| DW Arabic | DE | 960x540 | News | YouTube/broadcaster brand | https://www.dw.com/ar/live-tv/channel-arabic |
| Euronews English | FR | 854x480 | News | Plex/Rakuten/Roku/YouTube | https://www.euronews.com/live |
| Euronews Français | FR | 854x480 | News | Plex/Rakuten | https://fr.euronews.com/live |
| Euronews Deutsch | FR | 854x480 | News | Plex | https://de.euronews.com/live |
| Euronews Español | FR | 854x480 | News | Plex | https://es.euronews.com/live |
| Euronews Italiano | FR | 854x480 | News | Plex | https://it.euronews.com/live |
| Euronews Português | FR | 854x480 | News | Plex | https://pt.euronews.com/live |
| Euronews Ελληνικά | FR | 854x480 | News | YouTube/broadcaster brand | https://gr.euronews.com/live |
| Africanews English | FR | 854x480 | News | Rakuten/broadcaster brand | https://www.africanews.com/live/ |
| Africanews Français | FR | 854x480 | News | Rakuten | https://fr.africanews.com/live/ |
| NDTV 24x7 | IN | 854x480 | News | YouTube | https://www.ndtv.com/video/live/channel/ndtv24x7 |
| India Today | IN | 718x404 | News | YouTube | https://www.indiatoday.in/livetv |
| NHK World-Japan | JP | 640x360 | News | YouTube | https://www3.nhk.or.jp/nhkworld/en/live/ |
| Arirang TV | KR | 960x540 | General | YouTube | https://www.arirang.com/ |
| Al Jazeera English | QA | 854x480 | News | YouTube | https://www.aljazeera.com/live |
| Al Jazeera Arabic | QA | 960x540 | News | YouTube | https://www.aljazeera.net/live |
| Al Jazeera Mubasher | QA | 854x480 | News | YouTube | https://mubasher.aljazeera.net/live |
| TRT World | TR | 854x480 | News | YouTube | https://www.trtworld.com/live |
| Bloomberg Television | US | 960x540 | Business | Plex/Roku/Pluto/Rakuten | https://www.bloomberg.com/live |
| AfroLandTV | US | 854x480 | Entertainment | Plex | https://www.afrolandtv.com/ |
| Cheddar News | US | 854x480 | News | Roku/Pluto | https://cheddar.com/ |
| CNA | SG | 960x540 | News | YouTube | https://www.channelnewsasia.com/ |
| Sky News | GB | 768x432 | News | Roku/Pluto/YouTube | https://news.sky.com/watch-live |
| CBS News 24/7 | US | 768x432 | News | Pluto/YouTube | https://www.cbsnews.com/live/ |
| Bloomberg TV Europe | US | 960x540 | Business | Plex/Roku/Pluto/Rakuten | https://www.bloomberg.com/live/europe |
| CBS News Detroit | US | 768x432 | News | Pluto | https://www.cbsnews.com/detroit/live/ |
| CBS News Bay Area | US | 768x432 | News | Pluto | https://www.cbsnews.com/sanfrancisco/live/ |
| CBS News Boston | US | 768x432 | News | Pluto | https://www.cbsnews.com/boston/live/ |
| CBS News Chicago | US | 768x432 | News | Pluto | https://www.cbsnews.com/chicago/live/ |
| CBS News Colorado | US | 768x432 | News | Pluto | https://www.cbsnews.com/colorado/live/ |
| CBS News Los Angeles | US | 768x432 | News | Pluto | https://www.cbsnews.com/losangeles/live/ |
| CBS News Minnesota | US | 768x432 | News | Pluto | https://www.cbsnews.com/minnesota/live/ |
| CBS News New York | US | 768x432 | News | Pluto | https://www.cbsnews.com/newyork/live/ |
| CBS News Philly | US | 768x432 | News | Pluto | https://www.cbsnews.com/philadelphia/live/ |
| CBS News Pittsburgh | US | 768x432 | News | Pluto | https://www.cbsnews.com/pittsburgh/live/ |
| Documentary+ | US | 1024x576 | Documentary | Plex | https://docplus.com/live-channels |


## Research links

- Plex public directory: https://watch.plex.tv/live-tv
- Roku live channel guide: https://www.roku.com/blog/live-tv-channel-guide
- Pluto channel listing reference: https://www.tvchannellists.com/w/List_of_channels_on_Pluto_TV_(United_States)
- YouTube broadcaster discovery reference: https://getskywall.app/guides/world-news-live/
- Documentary+ public live channels: https://docplus.com/live-channels
- Direct-source technical evidence and links per exact URL are recorded in audit.json; membership is not verified for each service/region at test time.
