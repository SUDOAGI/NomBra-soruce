# GitHub release setup
1. Keep this repository private.
2. Create a separate public binary-only repository named `SUDOAGI/NomBra-Releases`.
3. Generate the release signing key locally: `python scripts/generate_release_keys.py`.
4. Commit the generated public key file `installer/trusted_release_key.py` to this private repository.
5. Add the private key contents as Actions secret `NOMBRA_RELEASE_SIGNING_KEY_B64`.
6. Create a narrowly scoped GitHub token or GitHub App token with contents:write only for the release repository; store it as `NOMBRA_RELEASES_TOKEN`.
7. Set Actions repository variable `NOMBRA_RELEASES_REPO=SUDOAGI/NomBra-Releases`.
8. Protect `main` and release tags. Require CI success before release.
9. Create a version tag only after native builds and install tests pass.
Never put the private signing key or publishing token in the repository or installer.
