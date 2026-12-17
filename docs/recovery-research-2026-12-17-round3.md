# Recovery research — 2026-12-17, round 3

## Published round 2 result

Build [#628](https://github.com/Tomkomaster/tomas-iptv/actions/runs/49993454740) completed build and deployment. Recovery preflight passed 8 of 12 candidates; automated probes are not owner TV verification. Actual guide coverage was 239/370 (64.6%). The three existing reviewed port.hu mappings returned programmes. The two m.tv.sms.cz reviewed channels returned zero programmes on both sampled dates; webtv.sk remained disabled. Keep previous owner decisions unchanged.

## Recovery queue

Five additional distinct feed URLs were compared with the existing extras, audit and recovery manifest; one pre-existing untested Banat TV URL is queued without duplication. None is promoted to owner-confirmed working.

| Country | Channel | Action |
| --- | --- | --- |
| AT | [Melodie TV](https://www.melodie.tv/livestream.html) | new linear channel; [feed source](https://github.com/jnk22/kodinerds-iptv/blob/master/iptv/kodi/kodi_tv_atch.m3u) |
| AT | [krone.tv](https://www.krone.at/2146640) | replacement; [feed source](https://github.com/iptv-org/iptv/issues/20460) |
| RO | [Kanal D](https://www.kanald.ro/live.html) | lower-quality replacement; [feed source](https://github.com/hmlendea/iptv-playlist/blob/master/ro.m3u) |
| RO | [Kanal D2](https://kanald2.ro/live/) | lower-quality replacement; [feed source](https://github.com/DanyAlma/romania-tv/blob/main/romania.m3u) |
| RS | [Kurir TV](https://www.kurir.rs/tv) | replacement; [feed source](https://database.freetuxtv.net/WebStream/10047) |
| RO | [Banat TV](https://www.btv.ro/) | existing candidate; [feed source](https://database.freetuxtv.net/webStream/index?WebStreamSearchForm%5BLanguage%5D=ro&WebStreamSearchForm%5BStatus%5D=2) |

Kanal D and D2 are lower-quality alternatives on the same broadcaster hosts; prior exact URLs failed the owner's TV test, and regional compatibility is unknown. Melodie TV is a new linear-channel identity; independent community feed provenance requires preflight and owner validation. No paid or access-controlled feeds were added. The prior candidate list is retained, for a total of 18.

## EPG

- Four exact Hungarian IDs, previously missing programme data, selected from pinned port.hu provider rows: National Geographic (14), Disney Channel (35), National Geographic Wild (141), Nick Jr. (236). Their Hungarian identities were checked against programme listings, and only reviewed rows are enabled.
- Disable reviewed:m.tv.sms.cz in Slovakia after the live zero-programme results. Retain its two reviewed rows for possible future recovery; do not enable speculative new Czech/Slovak mappings (TV Central, TV DK, TV Liptov, Polar TV, TV Noe+).
- Life TV's official [programme listing](https://www.lifetv.sk/program/) uses repeated Elementor desktop/mobile date headings. Accept one populated date section alongside heading-only labels; continue rejecting two populated sections, wrong weekdays, unrelated footer entries, and conflicting start times. Add regression using the observed markup structure and synthetic programme titles. The next live grab must confirm this fix.

All existing manual TV playback decisions are preserved; the candidate queue is only for test/preflight. 
