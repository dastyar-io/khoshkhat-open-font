# Releasing a version

The newest heading in `CHANGELOG.md` is the version. Nothing else is edited by hand.

1. Set it and describe the changes in the new changelog entry. That entry becomes the release notes.

   ```bash
   python scripts/version.py set 1.100
   ```

2. Rebuild and test.

   ```bash
   sh scripts/build.sh
   python scripts/test_fonts.py
   python scripts/make_assets.py
   python scripts/version.py check
   ```

   If letter shapes changed, also run `python scripts/render.py` and `sh showcase/render.sh` (both need Google Chrome).

3. Merge to `main`, then tag that commit.

   ```bash
   git tag v1.100
   git push origin v1.100
   ```

The [release workflow](../.github/workflows/release.yml) builds the fonts from `sources/`, checks that the tag, sources and fonts have the same version, runs every font test, and publishes `KhoshKhat.zip`, `KhoshKhat-Web.zip` and `SHA256SUMS.txt`.

To rehearse, run the workflow by hand from the Actions tab. It does everything except publish, and leaves the zips as a workflow artifact.

## Learned from Dastkhat

| In Dastkhat | Here |
|---|---|
| Zips were committed, and the repository passed 130 MB | Zips exist only on GitHub Releases |
| The version was edited in many files | One place, checked by CI |
| Images were older than the font | `make_assets.py` and `render.py` draw them from the built font |
| A preload URL without `?v=` downloaded the font twice | No query strings on font URLs |
| [Users asked for all dot styles in one file](https://github.com/dastyar-io/dastkhat-font/issues/7) | `ss01` to `ss05` |
