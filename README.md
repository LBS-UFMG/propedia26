# propedia26
Propedia database version 26 (PHP 8.5)

## Deployment

Pushes to `main` and pull requests targeting it run the PHP 8.5 checks in GitHub Actions. Rubisco polls once per minute and deploys the current tip of `main` after its push workflow passes. Several quick pushes may be combined into one deployment. Active external search processes postpone the restart.

Rubisco briefly stops the Propedia Compose service, switches its clean checkout to the tested commit, starts the service, and checks the homepage, Explore API, example entry, dataset health and CSV download through the public URL. A failed deployment restores the previous commit. Rubisco retries after 30 minutes or after a fresh successful workflow attempt.

The checkout is at `/home/deploy/deployments/lbs-rna-propedia/code/propedia26`. The `deploy` user's crontab starts the release worker. From `/home/deploy/deployments/lbs-rna-propedia`, inspect `runtime/propedia-cd/deployed.json` for the live revision and its CI run, and `journalctl -t propedia-cd` for deployment logs.
