# NomBra Infinity V5.0.0 — Infinity Forge

This repository is the private source repository for NomBra Infinity V5.

The V5 source package includes a Nuitka-based native build pipeline, a separate Windows setup application, signed release-manifest verification, platform packaging workflows, and the red cobra application icon. The cobra icon is assigned to the compiled **NomBra application executable only**; it is intentionally not assigned to `NomBra-Setup.exe`.

## Build locally

Python 3.12 is recommended. Install the pinned dependencies from `requirements-runtime.txt` and `requirements-build.txt`, then run `python build/build_application.py`. On Windows, run `python build/build_setup.py` to build the separate installer.

## Releases

Builds are intended to run on native GitHub Actions runners for each target OS. The setup program downloads a compiled platform package and verifies its signed manifest and SHA-256 digest before installing it. It does not compile Python on the end user's machine.

## Security

Never commit release-signing private keys, GitHub tokens, credentials, or production secrets. See `SECURITY.md` and `docs/SECURITY.md` before configuring release automation.

**Upload status:** This repository is being populated through the connected GitHub integration. The complete source archive remains available as a downloadable ZIP from the accompanying ChatGPT conversation until all source files and binary branding assets are committed.