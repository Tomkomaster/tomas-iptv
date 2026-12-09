# EPG and logo coverage

`metadata-readiness.json` and `metadata-review.csv` are advisory stable-channel inventories. They distinguish absent TVG IDs, unmapped IDs, mapped-but-empty channels, and channels with programme data. If EPG reports are not available (including the bounded PR build), nonempty IDs are marked not assessed. Historical same-country name matches are research leads only; they do not justify adding an ID or copying programmes automatically. Programme presence is not a guarantee of current or complete coverage.

Reviewed logo overrides may match another video-quality variant of the same country-scoped TVG ID if all reviewed variants agree on the artwork. Canonical and exact-ID selectors retain precedence, and regional/market suffixes are never removed. No unreviewed logos are promoted.

The Makó weekly parser rejects explicitly dated schedules outside the requested date range and stops at the next dated weekday, even if an intermediate day is absent. An unavailable or stale broadcaster schedule must not be filled with fabricated programmes.
