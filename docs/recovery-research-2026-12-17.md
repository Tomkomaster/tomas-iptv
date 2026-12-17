# Recovery research — 2026-12-17

The owner manually tested 157 exact URLs on TV: 114 worked and 43 failed. This round adds
five previously unseen public HLS candidates (three replacements, two potential backups)
to country extras, and queues one existing untested alternative. See
[data/recovery_candidates.json](../data/recovery_candidates.json) for the exact identities,
URL provenance and broadcaster pages. All remain unverified; no existing audit decision
or stable feed is changed.

## Source concentration

| Host | TV passed | TV failed |
| --- | ---: | ---: |
| 88.212.7.14 | 63 | 1 |
| 88.212.15.50 | 49 | 2 |
| 88.212.15.19 | 0 | 17 |
| All remaining hosts | 2 | 23 |

This is an observation from the owner batch, not proof of a codec or provider outage.
Prefer distinct documented broadcaster/CDN hosts for backups, rather than relays on the
same infrastructure. The December 16 release had 15 verified alternate identities,
only nine with distinct hostnames; different hostnames alone do not prove infrastructure independence.

## Outstanding priority channels

- Markíza, Doma, Dajto: official [Voyo](https://voyo.markiza.sk/) service; no suitable public replacement established.
- JOJ family: official [JOJ Play](https://play.joj.sk/) offers free and premium services;
  no durable public M3U alternative confirmed for the failed channels.
- Czech Nova family: official [Oneplay](https://www.oneplay.cz/) service; no suitable public replacement confirmed.
- Arena Sport 1/2: unresolved, continue looking for documented broadcaster/provider feeds.
- Kanal D and D2: broadcaster sites offer legitimate web viewing, but the failed exact
  IPTV feeds were not replaced without a verified new endpoint.

New-station research screened Hungarian, Slovak, Czech, Romanian, Austrian and Serbian
public listings. Known duplicates, failed URLs, unstable/dead endpoints and undocumented
commercial relays were not re-imported. Examples of genuinely absent station research
targets include Red TV (listed stream unreachable on December 17) and Blic TV (official
distribution through television providers). No newly absent station was established as
a sufficiently supported direct feed in this round.

## Automated preflight

The build probes only the explicitly researched candidates still in the test inventory and
not manually TV-tested. Results appear separately in `candidate-health.json` with
status, segment availability and HLS quality metadata when declared by the manifest.
No decoded-video or TV compatibility guarantee is implied; a successful segment request
is not a manual verification. The step is bounded and non-blocking. Once a feed is
verified, rejected, excluded, absent, or no longer untested, it is skipped.
