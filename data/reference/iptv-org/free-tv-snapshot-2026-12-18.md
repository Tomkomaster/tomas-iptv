# Free-TV/IPTV snapshot review — 2026-12-18

Source: owner-uploaded `IPTV-master (1).zip`, identified by its README as [Free-TV/IPTV](https://github.com/Free-TV/IPTV). This is an offline snapshot, not an independent playback test. No complete third-party playlist or private credentials imported.

## Inventory
- 2,190 entries in combined playlist; 152 distinct stream URLs across HU, SK, CZ, RO, RS and AT.
- 25,727 checker records across the six country lists; 189 unique list/URL pairs in their history. Most recent check: 2026-12-18 06:05:49 UTC.
- 81 current target URLs matched the project's release #636 audit, current main-branch audit/extras/candidate registry, or uploaded IPTV-org country streams, after normalizing default ports and equivalent URL-encoded query values.
- 71 novel relative to those checked inventories: 23 externally reported alive, 33 unreachable, 8 dead, 3 flaky, 4 unchecked. This is not independent stream verification or a count of missing channels.

| Country | Current entries | New URLs |
|---|---:|---:|
| HU | 84 | 45 |
| SK | 8 | 3 |
| CZ | 27 | 15 |
| RO | 15 | 1 |
| RS | 9 | 5 |
| AT | 9 | 2 |

## Test-only additions
| Country | Channel | Canonical feed ID | Snapshot checker | Purpose |
|---|---|---|---|---|
| SK | STVR :24 | 24.sk@SD | alive | backup |
| SK | STVR Šport | Sport.sk@SD | alive | backup |
| CZ | ČT :D | CTDecko.cz@SD | alive | backup |
| CZ | Prima Krimi | PrimaKrimi.cz@SD | flaky | replacement |
| RS | Blic TV | BlicTV.rs@SD | alive | new regional candidate |

Older verified feeds and TV results remain unchanged. Third-party relay links have not been confirmed to be broadcaster-operated; check actual channel identity and playback before any promotion. Prima Krimi was flaky (1/3 successful checks). 

## Held or excluded
- Markíza, TV Nova, Nova Action, Nova Fun, Nova Gold (renamed Nova Krimi), Nova Lady, and Nova Cinema: IPTV-org database blocklist identifies DMCA for these exact channels, [reference](https://github.com/iptv-org/iptv/issues/28801). Do not import these third-party links; seek authorized sources. The broadcaster confirms Nova Gold's [rebrand](https://tn.nova.cz/zpravodajstvi/clanek/632991-zname-detektivky-i-nove-logo-stanice-nova-gold-se-meni-na-nova-krimi).
- Eleven new Hungarian audio/radio links; excluded from TV project. Dance TV's Hungarian-language identity not established.
- IDJ TV contains credential-like query fields; do not import. Other unchecked/failed direct stream links are not recommended.
- STVR :O and STVR Live alternate URL encoding resolve to equivalent existing URLs; not new streams.
- History-only RTS 3 label points to a historically named RTS SAT endpoint; do not add without identity confirmation.

## Logo and EPG evidence
- 139/152 entries include a logo URL, 115 distinct country/TVG ID combinations. Correct Hungarian ATV logo now added to the exact ATV.hu@SD mapping after verifying the original broadcaster-attributed Wikimedia PNG.
- Duna World and Gyöngyösi TV logo links merit further review; uploaded image URLs could not be independently opened.
- Seven relevant EPGshare01 feeds (HU1, SK1, CZ1, RO1, RO2, RS1, AT1) already configured. Four exact existing unmapped identifiers are supported as leads by this archive: R9.at, RTV.at, DTV.hu, OroszlanyiVarosiTelevizio.hu. The archive does not contain verified programme schedules for those channels, so no EPG mappings were forced.
