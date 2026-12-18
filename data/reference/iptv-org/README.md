# IPTV-org database reference snapshot

Imported from the owner-provided `database-master.zip` (IPTV-org database repository), 2026-12-18.
Archive SHA-256: `417d6e097cd0be1cd91a735aaac0d2661b0d37108b88b0d8ea158f998ea135a1`.

Source: https://github.com/iptv-org/database — the archive contains no direct stream URLs or programme schedules. The source data license is reproduced in LICENSE; logo artwork is referenced by URL, not redistributed, and may have separate trademark/copyright rights.

- channels.csv: 1320 catalog channel records, six geographic countries plus explicit relevant foreign-country broadcast/language feeds.
- feeds.csv: 1774 declared feed records (language, area, time zone and format; not stream availability).
- logos.csv: 1406 in-use HTTPS logo references. URL reachability and TV rendering not established by this snapshot.
- research_queue.csv: 107 research-only targets. Exact TVG ID or unique normalized country/name comparison against manual audit, custom sources and raw upstream country playlists. Other upstream language playlists may already contain a channel. The queue is not a list of guaranteed missing channels or free streams.
- identifier_changes.csv and logo_fallback_changes.csv: exact manually TV-tested source URL changes made in this metadata pass; no test outcomes changed.

Exclude closed, replaced, NSFW and blocklisted records from the snapshot. Country and spoken-language metadata remain distinct; the reference never changes playlist routing automatically. Only reviewed exact evidence may be used for live identifiers or logos. A catalog entry is not proof of a current station, free access, authorized playback or an EPG schedule. Record source and exact URL before adding an actual test candidate. Never promote untested feeds to stable from this reference.

Refresh this snapshot on a deliberate future research pass; do not make publication depend on a live database download.
