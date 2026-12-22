# GitHub release setup

This repository publishes both source code and binary releases. The installer downloads from this same repository, so no second releases repository, publishing token, or repository variable is required.

## One-time signing configuration

1. Download the private-key file `NomBra_RELEASE_SIGNING_KEY_B64.txt` supplied by the maintainer. It contains one Base64-encoded Ed25519 private key on one line.
2. Keep this file private and outside the repository. Never commit it, upload it as a workflow artifact, or post its contents in an issue or chat.
3. In GitHub, open **Settings → Secrets and variables → Actions → New repository secret**.
4. Create the secret named `NOMBRA_RELEASE_SIGNING_KEY_B64` and paste the file's single-line contents as its value.
5. The matching public key is pinned in `installer/trusted_release_key.py`. The release workflow signs each stable manifest with the Actions secret and the compiled installer verifies it using that public key.

## Publishing

- Push ordinary commits to `main` to run tests and create a prerelease build. CI prereleases are not accepted by the installer.
- Once all four native build targets and the compiled-installer smoke tests pass, create and push a semantic version tag such as `v5.0.1`.
- The workflow builds and uploads all eight app/setup assets to a draft release, signs `latest.json`, uploads the manifest and signature, and publishes the release only after those steps succeed.
- The installer fetches `latest.json` and `latest.json.sig` from this repository's latest stable GitHub Release. Make this repository public before distributing the installer to users without repository access.

Protect `main` and release tags. Require CI success for changes to release/build logic. Never put the private signing key or hypervisor credentials into source control.
