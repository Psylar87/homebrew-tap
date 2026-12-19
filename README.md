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

### Maintaining the formula

1. Confirm the stable GitHub release is published. Use its source URL
   `https://github.com/Psylar87/gotab/archive/refs/tags/vX.Y.Z.tar.gz`.
2. Download that exact archive and run `shasum -a 256` on it. The checksums
   for precompiled GoReleaser downloads apply to different files.
3. Update `url` and `sha256` together. Remove the explicit preview `version`
   so Homebrew infers the stable version from the tag.
4. Run `brew style Formula/gotab.rb`. With the updated tap installed, run
   `brew audit --strict psylar87/tap/gotab`, install or upgrade, and run
   `brew test psylar87/tap/gotab` on a clean test machine.
5. For the first release, remove the preview notice and verify that a user
   without GitHub credentials can install the published formula.

## License

[MIT](LICENSE)
