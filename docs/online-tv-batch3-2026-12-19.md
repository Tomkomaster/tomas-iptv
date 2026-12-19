# Online TV batch 3 — 2026-12-19

Owner-approved combined batch for simultaneous PC VLC and Hisense VIDAA testing in the existing main playlist `TV Testing` group. 39 newly selected feeds and one exact-feed retest; no new manual device-verified results. The main stable inventory remains separate. Only `tv.m3u` includes the explicit temporary allowlist.

## Screening

92 candidate URLs (90 new or replacement candidates, two prior problem feeds) were screened. 43 failed to produce a usable sample. 49 produced live HLS H.264/AAC samples; nine are not published in the batch after visual/quality review. FFmpeg decoded approximately six seconds of audio and three sampled video frames spaced two seconds apart; sampled pictures were visually inspected in a contact sheet. No encryption workaround, platform extractor, proxy, geo bypass or expiring player-token extraction. This is a point-in-time network sample, not a guarantee of programming, long-term uptime, actual language, or availability on the owner's devices in Slovakia. HTTP Hegyvidék TV is the broadcaster's published endpoint; it is unencrypted transport. Some operators run intermittent creator programming, and no 24/7 guarantee is inferred.

Regional replacement research yielded only three qualifying local URLs (two Czech, one Hungarian; no new Slovak channel in this round). Prior tested feeds were not duplicated. Instead of padding category quotas with failing streams, the other selections include a large cluster of distinct 30A Media channels from its publicly published player at https://30a-tv.com/m3u8-channels/, first-party broadcaster sites/CDNs and opt-in Owncast creator streams. Discovery records are recorded in audit.json; source-domain matches are evidence leads, not blanket licensing declarations. Known TVG IDs/logos are retained where found; no synthetic EPG match is invented. Actual programming and guide availability need further owner checks.

## Test list

| Channel | Country | Observed video | Type | Source |
|---|---|---|---|---|
| OIK TV | CZ | 1920x1080 | Local | https://www.oiktv.cz/zive-vysilani/ |
| RT Ústecko | CZ | 1920x1080 | Local | https://www.litomericko24.cz/zive/ |
| Hegyvidék TV | HU | 1280x720 | Local | https://hegyvidektv.hu/ |
| 30ATV | US | 1280x720 | General | https://30a-tv.com/m3u8-channels/ |
| Sidewalks TV | US | 1280x720 | Entertainment | https://30a-tv.com/m3u8-channels/ |
| Golf Kingdom | US | 1280x720 | Sports | https://30a-tv.com/m3u8-channels/ |
| 30ATV Retro Movies | US | 1280x720 | Movies | https://30a-tv.com/m3u8-channels/ |
| 30ATV Movies Channel 2 | US | 1280x720 | Movies | https://30a-tv.com/m3u8-channels/ |
| Luxury Yacht Channel | US | 1280x720 | Lifestyle | https://30a-tv.com/m3u8-channels/ |
| 30ATV Music Videos | US | 1280x720 | Music | https://30a-tv.com/m3u8-channels/ |
| Nothing Scripted | US | 1280x720 | Entertainment | https://30a-tv.com/m3u8-channels/ |
| Florida Channel | US | 1280x720 | Travel | https://30a-tv.com/m3u8-channels/ |
| 30ATV Funny Videos | US | 1280x720 | Entertainment | https://30a-tv.com/m3u8-channels/ |
| Sci-Fi Classics | US | 1280x720 | Movies | https://30a-tv.com/m3u8-channels/ |
| AI Creator TV | US | 1280x720 | Technology | https://30a-tv.com/m3u8-channels/ |
| Cartoon Classics | US | 1280x720 | Classic | https://30a-tv.com/m3u8-channels/ |
| Comedy Classics | US | 1280x720 | Classic | https://30a-tv.com/m3u8-channels/ |
| Travel & Food TV | US | 1280x720 | Travel | https://30a-tv.com/m3u8-channels/ |
| SciFi Horror Classics | US | 1280x720 | Movies | https://30a-tv.com/m3u8-channels/ |
| TV UFOP | BR | 1920x1080 | Education | https://www.tvufop.com.br/ |
| TVE RS | BR | 1920x1080 | Culture | https://www.tve.com.br/ |
| France 24 English | FR | 1920x1080 | News | https://www.france24.com/en/live |
| France 24 Français | FR | 1920x1080 | News | https://www.france24.com/fr/direct |
| GZT | TR | 1920x1080 | Documentary | https://www.gzt.com/canli-yayin |
| Classic Arts Showcase | US | 1280x720 | Culture | https://www.classicartsshowcase.org/watch-classic-arts-showcase/ |
| Savoir media | CA | 640x360 | Education | https://savoir.media/ |
| OK Kiel | DE | 1280x720 | Local | https://www.oksh.de/ki/ |
| TVOMIX | ES | 1280x720 | Music | https://tvomix.com |
| Air Connect TV | FR | 1280x720 | Music | https://airconnectradio.com/tv |
| Peer TV South Tyrol (English) | IT | 1920x1080 | Travel | https://www.peer.tv/en |
| Peer TV Südtirol (German) | IT | 1920x1080 | Travel | https://www.peer.tv/ |
| EBC Lifelong Learning | KH | 1280x720 | Education | https://ebc.edu.kh/ |
| EBS 1TV | KR | 720x400 | Education | https://www.ebs.co.kr/tv/home |
| OUN | KR | 1920x1080 | Education | http://oun.knou.ac.kr/ |
| Palm Beaches TV | US | 1280x720 | Travel | https://www.thepalmbeaches.tv/ |
| JungleTV | NL | 1280x720 | Music | https://live.junglekitten.nl/ |
| World of DJs Channel | ZZ | 854x480 | Music | https://radio.worldofdjschannel.com.br/ |
| Owncast TV | ZZ | 1280x720 | Technology | https://watch.owncast.online/ |
| NOTORIEX LEGACY Streaming | ZZ | 1280x720 | Gaming | https://streamlive.ntrx.top/ |
| 88x31 TV (retest) | ZZ | 1280x720 | General | https://live.88x31.app/ |

## Visual review and prior problems

- 88x31 TV: previous owner test on both devices heard narration without visible picture. A later exact-source sample had visible, changing dark scene footage and decoded audio. Reopen this exact feed as pending owner retest; prior result is preserved in audit notes. Not confirmed as a radio-only service, nor guaranteed fixed.
- Media Zoetermeer TV: decoded video still showed the same upstream Internal Server Error (500) graphic; exclude from this batch, retaining earlier owner evidence.
- Georgia Hollywood TV: only a static article graphic across the brief sample; We Love Cars: advertising/unclear program sample; NRWision: unusually low sampled resolution; TV Bozsike Hamburg HD: radio-style visualizer; A1 TV, BEATTV and Streekstad Central: text/news slides; bawnet.io // The Arena: specialist terminal/telemetry screen. Do not infer failed services from these quality exclusions.
- Failed regional examples: TV Beskyd timed out during decode; Szécsény TV TLS error; Rábaközi Televízió 403/503; TV Naša timeout; Šlágr Muzika 401. No insecure TLS override or access bypass.

## Platforms

Revisited YouTube Live, Plex Live TV, Pluto TV and Rakuten TV. No supported publicly published direct, reusable external-IPTV endpoint was established for these platform services in this batch. Direct broadcaster-owned feeds and explicit operator-published external streams are preferred. No claim of platform integration. Owncast provides opt-in IPTV directory https://owncast.directory/api/iptv and external player instructions https://owncast.online/docs/watching-streams/.

After owner playback review, remove the trial allowlist and promote only exact feeds confirmed working on the owner's devices. All untested streams remain pending, independent of automatic observations.

## Owner acceptance — 2026-12-19

Owner confirmed all 40 exact test feeds work in both PC VLC and Hisense VIDAA TV. In particular, 88x31 TV now has both sound and visible video, resolving its earlier audio-only review result. Its previous failure remains documented in the audit history. All 40 are now manually verified and eligible for normal stable publication. The temporary TV Testing allowlist is cleared. Media Zoetermeer TV remains needs_review and excluded from the stable playlist; no new result was supplied for it. No language or EPG result is inferred from playback acceptance.
