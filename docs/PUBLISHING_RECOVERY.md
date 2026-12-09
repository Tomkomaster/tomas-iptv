# Publishing recovery and safety

The production workflow checks the main, six country, and six spoken-language stable playlists against the versions currently served by GitHub Pages. Each must be a syntactically complete, nonempty M3U with at least 80% of its previous entry count (rounded up). An unavailable previous playlist, invalid header, missing stream URI, missing output, or excessive count loss blocks the new deployment. The existing Pages site is not replaced when the build fails.

The threshold is a conservative operational default, not a playback guarantee. It measures entry counts, not channel identities or the authorization or reachability of each stream. A deliberate large cleanup, new output, or discontinued output requires a reviewed change to the guard/baseline policy. Do not remove the guard just to make a run green. The single-channel Prima Cool and research/test playlists are not subject to the 80% stable-count rule.

## Diagnostics

- Inspect the failed workflow's first failed step and the job summary. The guard lists previous/current/minimum counts and any validation errors.
- On successful guard execution, the published `publish-guard.json` contains the checked time, commit, run ID, counts, and SHA-256 digest for each protected playlist.
- The report reflects guard execution, not independently verified playback or deployment success. The deployment job conclusion is the source of truth for publication.
- Review unresolved channel identity warnings without weakening the manual TV-safe verification policy.

## Recovery

Once all build, stream-health and EPG validation steps finish, the workflow uploads the complete `public/` directory as an immutable Actions artifact named `validated-release-<run_id>-<run_attempt>`, requesting 90-day retention (subject to repository policy). Each artifact is a validated candidate, not automatically a successful deployment. Choose an artifact only from a run whose **Deploy to GitHub Pages** step succeeded. Prior successful snapshots remain independently downloadable while retained.

If a build fails, normally no rollback is necessary: Pages continues serving the last successful deployment. Diagnose and correct the problem, then rerun the production workflow. For an already deployed regression, download the chosen successful snapshot from its Actions run, preserve the archive, and verify the playlist digests in `publish-guard.json`. Restore via a separately reviewed GitHub Pages deployment using that exact snapshot, or revert the faulty source commit and run the normal workflow. An archived EPG can be stale; regenerate it when rebuilding. Do not deploy failed-run artifacts. Automatic rollback or restoring an artifact directly from the UI is not implemented.

The first retained snapshot will be created by the first successful build with this workflow. Older deployments that predate this change have no new 90-day snapshot.
