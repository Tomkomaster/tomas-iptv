# EPG and logo coverage

`metadata-readiness.json` and `metadata-review.csv` are advisory stable-channel inventories. They distinguish absent TVG IDs, unmapped IDs, mapped-but-empty channels, and channels with programme data. If EPG reports are not available (including the bounded PR build), nonempty IDs are marked not assessed. Historical same-country name matches are research leads only; they do not justify adding an ID or copying programmes automatically. Programme presence is not a guarantee of current or complete coverage.

Reviewed logo overrides may match another video-quality variant of the same country-scoped TVG ID if all reviewed variants agree on the artwork. Canonical and exact-ID selectors retain precedence, and regional/market suffixes are never removed. No unreviewed logos are promoted.

The Makó weekly parser rejects explicitly dated schedules outside the requested date range and stops at the next dated weekday, even if an intermediate day is absent. An unavailable or stale broadcaster schedule must not be filled with fabricated programmes.

## Reviewed-only EPG providers

The `reviewed:port.hu` country site selector reads only explicitly reviewed local rows under `data/epg_site_overrides/port.hu/`. Each row must have a nonempty XMLTV ID and match the pinned provider catalog's site, site ID, language and normalized station name. Unreviewed upstream rows do not participate in ID or name matching for this selector. Existing provider precedence remains unchanged; only the Hungarian country configuration opts in. The first batch covers Kecskeméti Televízió, Gyöngyösi TV and Balaton Televízió. The grab uses a global 1000 ms request delay as recommended by the pinned Port.hu integration README; existing concurrency remains limited. Do not retry around access restrictions or treat a mapping as proof of programme retrieval. Production guide health remains the acceptance criterion. CI verifies the catalog and playlist mappings without grabbing programme schedules.

## Regional schedules (Phase 3H)

Kapos TV (https://kapos.hu/kapostv/tv-musor.html) and Jászsági Térségi TV (https://jasztriotv.hu/musorujsag) are exact-ID local schedule sources. The parser requires a matching year, month, day and weekday heading, rejects ambiguous repeated day sections and conflicting start times, and requires at least five programme entries before overlay. Source layouts reviewed on 2026-12-09; cached pages did not establish current programme availability. The production overlay remains the acceptance test. Szolnok's tabbed listing needs reliable per-day attribution; Debrecen and Baja could not be fully inspected; Makó's November schedule remains stale. No old programmes are shifted to the current date.
