# Psylar87 Homebrew tap

Homebrew formulae for macOS and Linux.

## gotab

[gotab](https://github.com/Psylar87/gotab) is a terminal editor for the
current user's crontab. Homebrew builds it from source with Go. System
cron continues to run installed jobs after you quit or uninstall gotab.

**Pre-release:** This tap is under development. The formula pins a private
source snapshot for testing. Public installation will be available after the
first release.

### After publication

```sh
brew install psylar87/tap/gotab
gotab --version
gotab
```

If Homebrew asks for trust, review `Formula/gotab.rb` before trusting the
formula. To update or remove gotab:

```sh
brew update
brew upgrade gotab
brew uninstall gotab
```

Uninstalling removes the executable. Your crontab, backups and manual run
logs stay in place.

## Maintaining the formula

**Validate formula** runs on pushes and pull requests to `main` and can be
started manually. It checks the updater, formula style and strict Homebrew
audit on macOS and Linux. The private preview skips installation. Stable
formulae must also pass `brew install`, `brew test` and `brew uninstall`.

### First public release

1. Wait for gotab's public GitHub release and its `checksums.txt` asset.
   The updater uses public downloads and has no access to private gotab sources.
2. In Actions, run **Update gotab** on `main` with **publish** unchecked.
   Review the proposed diff and both validation jobs. The updater hashes the
   tagged source archive separately from GoReleaser's prebuilt binaries.
   It replaces the preview version with the version inferred from the tag.
3. When ready to allow automated commits, set the tap repository's Actions
   variable `AUTO_UPDATE_GOTAB` to `true`. This also enables daily updates.
   Run **Update gotab** with **publish** checked to update immediately.
4. Remove the preview notice and verify installation without GitHub credentials
   once the tap is public.

### Subsequent releases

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
