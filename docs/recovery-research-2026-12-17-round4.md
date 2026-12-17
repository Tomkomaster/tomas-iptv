# Recovery research — 2026-12-17, round 4

## Scope and feed candidates

Preserve every manual playback result. The 18 previous recovery candidates are retained. Add 8 candidates (26 total); 3 are distinct additional feed URLs and 5 are existing untested entries already in the test inventory. No automatic approval or stable playlist promotion. The existing public release 624 audit and duplicates export, current extras and recovery manifest were checked for exact URL reuse.

| Country | Channel | Action / provenance |
| --- | --- | --- |
| SK | TV Hronka | broadcaster-published backup; [source](https://www.tvhronka.sk/live/) |
| RS | Novosadska TV | existing candidate; [source](https://broadcastatlas.com/channels/novosadska-tv-70537247) |
| RS | TV Jefimija | existing candidate; [source](https://broadcastatlas.com/channels/tv-jefimija-0f6aa632) |
| RO | Intermedia TV | existing candidate; [source](https://github.com/iptv-org/iptv/issues/54648) |
| RO | Tele7music | existing candidate; [source](https://broadcastatlas.com/channels/tele7music-c8bbcd7b) |
| RO | Impact TV 2 | existing candidate; [source](https://autom3u.com/channels/impact-tv-2-1080p) |
| SK | KTV Kežmarská televízia | replacement; [source](https://www.kukni.sk/index.php?id=kezmarska-televizia&page=player) |
| SK | Ľubovnianska televízia | replacement; [source](https://www.kukni.sk/index.php?id=lubovnianska-televizia&page=player) |

TV Hronka's backup is directly linked by its broadcaster. Both Kukni regional streams were read from the public player page's actual HTML video source element; they differ from the previously rejected legacy URLs. Playback and geographic compatibility remain unverified. Preserve the existing no-ID convention for KTV and Hronka. Ľubovnianska TV retains its existing explicit identity.

Novosadska TV and TV Jefimija are existing candidates corroborated by Broadcast Atlas; Intermedia TV and Tele7music are existing public feed entries; Impact TV 2's broadcaster identifies it as a separate music channel (already in the test inventory). Do not duplicate their entries.

## Guide recovery

- ATV Spirit was renamed ATV Extra on 2025-05-01 ([broadcaster sales portfolio](https://atmedia.hu/portfolio/atv-spirit/145), [operator notice](https://oneapp.telekom.hu/rolunk/static/sw/file/lakossagi-aszf-valtozasok-osszefoglaloja-20250501-rendes.pdf)). Map pinned port.hu row 363 to the current stable `ATVSpirit.hu@SD` ID; preserve its playlist name and owner status. Offline replay increased Hungarian initial mappings from 32 to 33 and changed no other existing mapping.
- Prima Cool SK: [date-specific public programme page](https://tv.sk/tv/prima-cool-sk/2026-12-17) contains a named heading, weekday/full date, timestamped individual programme rows and explicit end clocks. Add a narrowly scoped local fallback extracting these fields. Reject mismatched channel/date, invalid timestamps, duplicate/overlapping programmes and unrelated promotional content; do not fabricate gaps or end times. Initial support is for the current calendar day only, and existing fresh EPG is preserved. Live GitHub runner access and programme yield remain unverified.
- Kapos TV and Ózdi Városi TV: the previous release shows `not_in_playlist` for providers configured using `@SD` aliases. The stable M3U uses `KaposTV.hu` and `OzdiVarosiTV.hu`; correct the exact local-overlay source IDs. The next live grab is needed to validate schedule freshness.
- Hold Prima Krimi SK: TV.sk's exact page explicitly reports its supplier is sending another channel's data. SWEET.TV shows the correct station's schedule but the displayed dates omit the year; no confirmed date-strict mapping implemented yet.
- Hold TV RiK and TV Považie: Noviny.sk has distinct station listings, but date linkage and duplicate/overnight programme handling need verification. Do not substitute an unrelated station's programme.
- The RTV Vojvodina official site advertises player links, but the direct page could not be accessed in the browser; no replacements inferred from the blocked page.
- LocAll, Myjava, Brezová and Skalica sources screened; published listings repeat previously rejected URLs, not reliable replacements.

Local parser and reviewed-mapping test suite: 26 passed. New live workflow will validate the feed preflight and guide separately. No data in the audit/manual verification inventory changed.
