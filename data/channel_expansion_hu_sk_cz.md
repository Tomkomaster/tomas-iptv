# New-channel expansion — HU, SK, CZ (2026-12-21)

Owner requested new **channel identities**, not more alternative URLs for existing stations. A directory listing is evidence of a name, not a working stream or permission to redistribute. This queue is separate from the playable playlists and existing exact-feed audit; no playback result changes.

## Source inventory

- SK: https://sk.wikipedia.org/wiki/Zoznam_telev%C3%ADznych_stan%C3%ADc_na_Slovensku
- CZ: https://cs.wikipedia.org/wiki/Seznam_televizn%C3%ADch_stanic_v_%C4%8Cesku
- HU: owner-provided Fandom directory inaccessible in research tool (robots.txt); use current Hungarian local-TV association https://localtv.hu/tagteleviziok/ and NMHH market report https://nmhh.hu/kiadvany/55/Mediapiaci_Jelentes_2026/5/Linearis_televizios_mediakinalat instead.
- Audit comparison: exact names, accent-insensitive names, obvious aliases, and tvg IDs in main audit.json (1288 rows at review). Absence from the audit is not proof of absence from every upstream source or wanted list. Check upstream registry and channel identity before integrating.

## Fresh expansion leads (18, not yet playable)

| Country | Channel | Evidence | Current disposition |
|---|---|---|---|
| HU | Dabas Televízió | https://localtv.hu/tagteleviziok/ ; https://mavise.obs.coe.int/f/ondemand/advanced?countryofju-=&targetedcountries=90 | Registered local broadcaster; no portable public live feed found. |
| HU | Csongrád TV | https://localtv.hu/tagteleviziok/csongrad-tv | Limited original programming; no continuous public feed found. |
| HU | Salgótarjáni Városi Televízió | https://salgoremek.hu/intezmenyek/salgotarjani-varosi-televizio | Active local station; terrestrial/cable and archived reports; no direct live feed found. |
| HU | Zemplén Televízió | https://www.youtube.com/channel/UCZsebJUpdb-cQ8RLwmDAVcg | Active regional output; no current portable continuous stream identified. |
| HU | Szentes Televízió | https://www.szentes.hu/kozerdeku-informaciok/media/televizio/ | Active local media; no direct live feed identified. |
| HU | Halas TV | https://www.youtube.com/channel/UCrpY8pciUpcJme7te7Y1Xng | Active local videos; no current portable live feed found. |
| SK | DVTV Extra SK | https://rpms.sk/sites/default/files/2026-11/Autorizacie_TV.pdf ; https://zive.aktuality.sk/clanok/cLUGleK/antik-uz-siri-slovensku-verziu-stanice-dvtv-extra-ponuka-ju-aj-najvacsi-operator/ | Separate market version of already audited Czech DVTV Extra; require verified SK variant and authorized stream, not duplicate Czech feed. |
| SK | DOK TV | https://rpms.sk/sites/default/files/2026-01/AV_TV.pdf | Registered channel; distinct from TV Doktor, no portable public feed found. |
| SK | Body in Balance SK/CZ | https://zive.aktuality.sk/clanok/149728/televizia-body-in-balance-ziskala-vysielaciu-licenciu-bude-vo-verzii-pre-sr-a-cr/ | Verify current operation and variant, no public direct feed. |
| SK | MsTV Komárno | https://www.satelitnatv.sk/vysielace/dvb-t/sk/regionalne/multiplex/komarno-k432101/ | Regional DVB-T listing, SK/HU language identity to verify; no portable feed. |
| SK | eM TV Malacky | https://malacky.sk/mesto/mestske-media/emtv/ | Municipal cable service; check whether current online presentation is continuous video or only text/archive. |
| SK | TV Púchov / TV Považie | https://rpms.sk/sites/default/files/2026-10/Autorizacie_vysielania-TV.pdf | Verify exact broadcaster identity and current operation; no public direct feed. |
| SK | TV WYWAR Holíč | https://lotos.plus/trnavsky-kraj/ | Historical directory link currently HTTP 404; confirm active service/alternative public source. |
| CZ | i-Vysočina.CZ | https://i-vysocina.cz/live | Official live page checked 2026-12-21: online live service still being prepared. Recheck later. |
| CZ | TV Fonka | https://rrtv.gov.cz/en/static/broadcasters/list-of-service-providers.htm | Terrestrial licence and current video reports; no portable public stream. |
| CZ | TraLaLa TV | https://www2.mediaguru.cz/detska-tralala-tv-byla-po-roce-odpojena-z-celoplosneho-dvb-t2 | Left terrestrial multiplex in 2026; verify remaining current distribution before hunting feeds. |
| CZ | Mňam TV | https://spbroadcasting.cz/ | Existing thematic channel; no authorized public standalone feed identified. |
| CZ | Ballcasterz | https://mavise.obs.coe.int/advanced-search?provider=20388 ; https://www.parabola.cz/clanky/8222/antik-tv-pridava-dalsi-fotbalovy-kanal-ballcasterz/ | New football-discussion channel launched in 2026; confirmed operator distribution, no confirmed authorized free standalone feed. |

## Already present in the reference research queue; not new leads
- SK TV Rimava, Hlohovská televízia, Kysucká televízia.
- CZ FILMpro (official live page is YouTube), LTV Plus.
- SK TV Oravia: official https://tvoravia.sk/ states live broadcasting ended; do not hunt replacement.
- CZ TVML: https://rrtv.gov.cz/cz/files/memo/z%C3%A1pis_07_26.pdf states transmitter authorization ended 21 April 2026; confirm any remaining distribution before treating as active.
- HU ES TV is Esztergom; TV2040 is Budaörs; don't count aliases as new channels.

## Integration rule
Only add a genuinely distinct identity with a sourced portable feed to the owner-approved main TV Testing group after duplicate and historic audit checks. Keep manual PC and TV status not_tested until owner reports. No automatic promotion of the 18 leads above.
