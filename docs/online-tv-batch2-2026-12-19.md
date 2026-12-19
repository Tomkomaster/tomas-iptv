# Online TV mixed source batch — 2026-12-19

Owner approved one simultaneous PC VLC / Hisense VIDAA TV batch in the main playlist. No source is considered device-verified. Existing stable selection (including 24hr KPOP-TV) and country/language output rules are unchanged. Trial labels end in [TV TEST] and appear only in the main playlist's TV Testing group; pending streams are not part of its verified inventory.

## Preflight

Each selected HTTPS endpoint returned a live HLS manifest, ffprobe identified H.264 video and AAC audio, and FFmpeg decoded three seconds of video and audio without failing. These are execution-environment checks, not owner device tests or proof of long-term reliability or availability in Slovakia. Country ZZ means international or unspecified country, not a country assertion. No EPG identity is invented.

Owncast operators opt into public discovery: https://owncast.directory/api/iptv; external playback documented at https://owncast.online/docs/watching-streams/. A number of stations have intermittent/local programming, including regional news/text TV, original creator video, or event coverage; not all are confirmed 24/7. The public direct stream is used, not a relay or a capture.

| Channel | Country | Observed video | Official / operator source |
| --- | --- | --- | --- |
| TV Poprad | SK | 1920×1080 | https://www.tvpoprad.sk/live/ |
| Sleutelstad TV | NL | 1280×720 | https://tv.sleutelstad.nl/ |
| IJmond 360 | NL | 1920×1080 | https://ijmond360.nl/frequenties/ |
| XON | NL | 1280×720 | https://xon.nu/programmering-xon/ |
| Sheridan Media TV | US | 1280×720 | https://sheridanmedia.tv/ |
| RetroStrange TV | ZZ | 1280×720 | https://retrostrange.com/channels/ |
| The Indie Beat Television | ZZ | 1280×720 | https://tv.theindiebeat.fm/ |
| RTV OpenSalerno | IT | 1280×720 | https://www.opensalerno.it/index.php/diretta-tv |
| G-EYE TV | ZZ | 1920×1080 | https://online.geyetv.com/ |
| 88x31 TV | ZZ | 1280×720 | https://owncast.directory/ |
| Media Zoetermeer TV | NL | 1920×1080 | https://media-zoetermeer.nl/ |
| Leighton Media Live | US | 1920×1080 | https://owncast.directory/ |
| TheUpperLeft | US | 1664×936 | https://theupperleft.thesprawl.online/ |
| Unusual Art | ZZ | 1280×720 | https://stream.unusualart.net/ |
| TV WEB | BR | 1280×720 | https://toninhos.tv.br/ |

## Platform research and exclusions

YouTube Live, Plex Live TV, Pluto TV and Rakuten TV were considered together. No supported publicly published external IPTV endpoint for those platform services was established during this batch. Their official players remain the supported route; none of these candidates is represented as a YouTube/Plex/Pluto/Rakuten integration. No third-party extractor, signed URL, proxy restream, DRM workaround, or geo-restriction bypass is used. See https://www.youtube.com/t/terms, https://www.plex.tv/about/privacy-legal/plex-terms-of-service/, https://support.pluto.tv/, and https://support.rakuten.tv/.

Other attempts not promoted:
- ZAK TV: VOD manifest with ENDLIST, not linear live TV.
- TV Naša: No usable live HLS manifest.
- Dave's TV8: No usable live HLS manifest.
- News Central TV: No successful full audio/video decode in preflight.
- NHK World Japan: No usable live HLS manifest.
- Al Jazeera English: No usable live HLS manifest.
- TV5Monde Europe: No usable live HLS manifest.
- Sky News: No usable live HLS manifest.
- TRT World: No successful full audio/video decode in preflight.
- CGTN Documentary: No successful full audio/video decode in preflight.
- Bollenstreek Omroep: No successful full audio/video decode in preflight.
- Rucphen RTV: No successful full audio/video decode in preflight.
- Owncast TV: No successful full audio/video decode in preflight.

Recheck results on both devices, then accept only exact feeds confirmed working; do not infer availability or spoken language from the source location.
