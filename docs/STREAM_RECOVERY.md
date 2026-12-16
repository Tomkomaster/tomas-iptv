# Stream recovery and quality

After the stable health check, `tools.stream_recovery` writes two advisory files:
- `stream-recovery.json`: actionable failures, failure streaks, last successful check, exact-identity current alternatives, and separate Czech Prima Cool identity diagnostics.
- `stream-retests.csv`: exact stable URLs requiring manual retest, ordered by failure streak.

Only current, non-excluded audit candidates with the same normalized TVG ID and research country are considered. No-ID identities are not guessed from names. Verified and TV verified alternatives are distinguished from PC-only/Needs review candidates. The latter are never promoted to stable automatically. Different hostname is only a diversity hint, not proof of independent infrastructure. Existing same-build evidence applies only to previously verified candidates.

HTTP 401/403/429 are reported as possible access/rate restrictions, not a declaration of permanent outage. Do not circumvent access controls. Repeated failures warrant VLC and Samsung testing; event-based and policy-exempt failures are excluded. A new success after a prior actionable failure is marked recovered. No report changes audit.json or the stable selection rules.

Health probes now record selected HLS master variant's declared resolution, frame rate, bandwidth and codecs when present. These attributes are not decoded/verified media measurements and may be absent. Audio language is not inferred. A direct HTML page is no longer treated as playable simply because it returned bytes. Other byte-based checks remain advisory.

Prima Cool's exact-ID and historical name-only audit rows are shown separately; no new stream or manual verification is assumed. The CSV is a retest aid, not a new verification database.

The backup readiness inventory covers all current stable primary URLs, including healthy channels. It reports exact-ID alternatives, separately distinguishes different hostnames (not proof of infrastructure independence), and matches same-build playable evidence by URL, output country and TVG ID. Conflicting audit rows are excluded. The candidate-test CSV lists current PC-only or Needs review candidates for channels with no verified alternative; prioritize failed primaries, manual retests and different hostnames. No candidate is promoted automatically. Missing IDs require identity review rather than name guessing.
## Owner-approved provisional server migration restoration

An explicit `stable_playlist.provisional_restorations.feeds` allowlist can temporarily restore a reviewed, exact replacement URL before its own manual playback retest. This is an owner-approved exception, not an automatic migration or a transfer of verification. The December 16, 2026 list covers 114 same-path candidate feeds across the reviewed server-address migrations (61 in the first batch and 53 in the second). Three conflicting channel IDs were deliberately excluded, and one replacement already verified normally required no exception. Only one feed per logical channel is still published.

The selector requires the specified previous URL, previous TVG ID and source country to have a non-excluded TV-safe historical audit (Samsung works). The replacement must match the specified exact URL, current TVG ID and country, and may enter only while its decision is Needs review and both device tests remain not tested. Hostname changes alone do not automatically approve future feeds. Explicit rejection, exclusion, failed tests and existing blocked hosts/types/flags take precedence; a genuinely verified alternative always outranks a provisional one. A successful current manual retest uses the normal verification path. The historical audit is unchanged, and generated audit/report metadata identifies provisionally restored feeds without relabeling them Verified. Remove the temporary allowlist entries when retesting is complete.
