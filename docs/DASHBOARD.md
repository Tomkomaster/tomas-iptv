# Dashboard

## Phase 4B — Stable channel browser

The browser reads stable logical channels from `report.json`, never candidate or rejected audit rows. Category is the published group title. Health and continuity reports join only on exact country + TVG ID with a unique logical channel identity; missing or ambiguous identities remain unassessed. HLS heights are manifest-declared for successful network probes, not decoded video quality or physical TV compatibility. Artwork loads only HTTPS URLs without embedded credentials, with lazy loading and a placeholder on failure. A logo URL can be present without an image successfully loading. Search is accent-insensitive; country, category, EPG and logo filters combine. Results render in batches of 48. The browser does not autoplay or probe streams, and does not change playlist membership. Browser country filtering is independent of the legacy country tabs. Favourites and personalized export are future work. Browser visual testing remains necessary.

## Phase 4C — Personal collections

Preferences use versioned browser-local storage and exact stable logical keys, not channel names or stream URLs. Favourites and named collections are independent; a channel may appear in multiple collections. Create, rename, delete (confirmation required), and toggle membership. The collection view combines with browser filters. Missing saved keys are retained and counted, never silently remapped or deleted. Failed storage writes are reported; malformed or unsupported saved data is not overwritten. Other tabs refresh after storage events; simultaneous writes are not transactionally locked. Preferences do not synchronize across browsers/devices and may be lost when site data is cleared. Personalized M3U export remains deferred. Collection backup/import is implemented as described below. No shared playlist or verification changes.

## Phase 4D — Portable collection backups

Export versioned JSON containing only favourites, collection names and logical channel keys. Import validates the complete document before offering a confirmation to replace personal preferences; malformed, unsupported and oversized files are rejected. No shared playlists or stream verification records are modified. A successful replacement also permits explicit recovery from corrupt local preferences. Backups allow manual transfer between browsers and devices, not automatic synchronization. Browser acceptance testing remains pending.
