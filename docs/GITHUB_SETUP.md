# GitHub release setup

This repository publishes both source code and binary releases. The installer downloads from this same repository, so no second releases repository, publishing token, or repository variable is required.

## One-time signing configuration

1. The public Ed25519 verification key is pinned in `installer/trusted_release_key.py`.
2. Keep the matching private key outside the repository. For this release-key setup, use the private-key file supplied to the repository owner; do not commit it, upload it as a workflow artifact, or put it in an issue.
3. In GitHub, open **Settings → Secrets and variables → Actions → New repository secret**.
4. Create the secret named `NOMBRA_RELEASE_SIGNING_KEY_B64` and paste the single-line Base64 contents of the private-key file as its value.
5. Confirm that the public key in `installer/trusted_release_key.py` and the private key secret are a matching pair. The release workflow signs the stable release manifest using the secret.

## Publishing

- Push ordinary commits to `main` to run tests and create a prerelease build. CI prereleases are not accepted by the installer.
- Once all four native build targets and the compiled-installer smoke tests pass, create and push a semantic version tag such as `v5.0.1`.
- The workflow builds and uploads all eight app/setup assets to a draft release, signs `latest.json`, uploads the manifest and signature, then publishes the release only after those steps succeed.
- The installer fetches `latest.json` and `latest.json.sig` from this repository's latest stable GitHub Release. Make this repository public before distributing the installer to users without repository access.

Protect `main` and release tags. Require CI success for changes to release/build logic. Never put the private signing key or hypervisor credentials into source control.
