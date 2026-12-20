# Psylar87 Homebrew tap

Homebrew formulae for macOS and Linux.

## gotab

[gotab](https://github.com/Psylar87/gotab) is a terminal editor for the
current user's crontab. Homebrew builds it from source with Go. System
cron continues to run installed jobs after you quit or uninstall gotab.

### Install

With [Homebrew](https://brew.sh/) installed and `crontab` on your `PATH`, run:

```sh
brew install psylar87/tap/gotab
gotab --version
gotab
```

If Homebrew asks for trust, review [the formula](Formula/gotab.rb) before
accepting. Homebrew installs Go as needed to build gotab.

### Update

```sh
brew update
brew upgrade gotab
```

### Uninstall

```sh
brew uninstall gotab
```

Uninstalling removes the executable. Your crontab, backups and manual run
logs stay in place.

## Maintaining the formula

**Validate formula** runs on pushes and pull requests to `main` and can be
started manually. It checks the updater, formula style and strict Homebrew
audit on macOS and Linux. Both platforms build gotab from source, test
the installed version and help output, and check that sample backups
and logs survive uninstallation.

### Preview an update

In Actions, run **Update gotab** on `main` with **publish** unchecked.
For a newer stable release, review the proposed diff and both validation
jobs. The updater waits for the release's `checksums.txt` asset and hashes
the tagged source archive separately from GoReleaser's prebuilt binaries.
If the formula is current, the workflow stops after discovery.

Discovery uses the workflow's read-only `GITHUB_TOKEN` for the release API.
Source archives download anonymously. Temporary network and server failures
get up to two retries. If GitHub reports a rate limit, wait for it to reset
and run a fresh preview or let the next scheduled check run. Failed checks
leave the formula unchanged.

### Enable automatic updates

Set the tap repository's Actions variable `AUTO_UPDATE_GOTAB` to `true`
to enable daily updates. To update immediately while automation is enabled,
run **Update gotab** with **publish** checked.

At 08:27 UTC each day, the enabled workflow checks GitHub's latest stable
gotab release. It accepts only newer `vX.Y.Z` versions. Both platforms must
pass before the final job can write `Formula/gotab.rb` directly to `main`
using the tap's `GITHUB_TOKEN`. A concurrent change to `main` can cause the
push to fail; rerun the workflow against the updated branch.

Remove `AUTO_UPDATE_GOTAB` to disable scheduled checks and all automated
writes. Manual previews remain available. Run the updater tests locally
without network access:

```sh
python3 -B -m unittest discover -s scripts
```

## License

[MIT](LICENSE)
