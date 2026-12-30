# Release verification

## Verify a download

Download [nein.pyz](https://github.com/Kuroina/NEIN/releases/latest/download/nein.pyz) and [SHA256SUMS.txt](https://github.com/Kuroina/NEIN/releases/latest/download/SHA256SUMS.txt) from the **same release**. The [Core dashboard](https://github.com/Kuroina/NEIN/releases/latest/download/benchmarks.html) is optional. In that folder, run the command for your platform.

| Platform | Command |
| --- | --- |
| Windows PowerShell | `Get-FileHash .\nein.pyz -Algorithm SHA256` |
| Linux | `sha256sum nein.pyz` |
| macOS | `shasum -a 256 nein.pyz` |

Compare the complete hash with the line ending in `nein.pyz`, ignoring letter case. Stop if it differs. Repeat with `benchmarks.html` if downloaded. A matching checksum detects a changed download. It cannot authenticate a publisher if both files have been replaced.

Run `python -I nein.pyz --doctor` and check the version, guide count and readiness. For a previous version, download all files from its [release page](https://github.com/Kuroina/NEIN/releases).

## Rebuild from a tag

Start with a fresh checkout at the tag you want to inspect. Use Python 3.10+ and a new destination. The following example uses the 0.10.0 tag.

```sh
git clone --branch v0.10.0 --depth 1 https://github.com/Kuroina/NEIN.git
cd NEIN
git rev-parse HEAD
python -I -B verify.py --dist dist
```

Compare the commit with the release tag, then compare both generated hashes in `dist/SHA256SUMS.txt` with the published file. The builder uses explicit archive members, fixed timestamps and normalized newlines. It omits model weights, local profiles and runtime installations.

## Maintainer checklist

1. Update the CLI version, citation, changelog and [roadmap](ROADMAP.md). Check new files against the explicit allowlist. Use only reviewed synthetic screenshots.
2. Run `python -I -B verify.py --dist dist` in a clean checkout. Inspect the package with `python -m zipfile -l dist/nein.pyz`. Check documentation, notices and the source diff for sensitive information.
3. Verify [CI](https://github.com/Kuroina/NEIN/actions/workflows/check.yml) on the exact main commit. Check both integration jobs and the six Core jobs. Record any separate model or platform limitations.
4. Create a draft against that commit. Attach only `nein.pyz`, `benchmarks.html` and `SHA256SUMS.txt`. Check each asset and confirm main has not moved before publishing.
5. Verify the public tag, repeat the download checks and examine the tag workflow. If a released asset is incorrect, document the issue and issue a new patch. Preserve prior tags.

## Compatibility before 1.0

Prefer the CLI and its JSON output over importing internal modules. Patch releases aim to preserve existing workflows. A change to routing behavior should include a regression fixture and a changelog entry. Pin the tag for a reproducible application. An updated guide or a different local registry can change the selected plan.
