# NomBra Infinity V5.0.0 — Infinity Forge

NomBra Infinity is an early-preview infrastructure dashboard and management tool with provider adapters for Proxmox VE, VMware vCenter and Linux-over-SSH hosts.

## Current status

This is a public source-code preview, not a claim of production readiness. Provider capabilities and operational safeguards vary. Review [provider support](docs/PROVIDERS.md), [security design](docs/SECURITY.md), and [known limitations](BUILD_STATUS.md) before connecting real infrastructure. Do not expose the dashboard to an untrusted network.

## Releases and installation

The GitHub Actions release workflow builds native binaries for Windows x64, Linux x64, macOS Apple Silicon and macOS Intel. Each platform has a separate application archive and setup program.

On Windows, run `NomBra-Setup.exe`. It downloads the latest stable Windows application from this repository's GitHub Releases, verifies the signed Ed25519 manifest and SHA-256 checksum, and installs it. Linux and macOS setup packages follow the same signed-release manifest. CI prereleases are for testing; the installer only accepts stable version releases.

Before creating the first version tag, configure the Actions secret `NOMBRA_RELEASE_SIGNING_KEY_B64` as described in [GitHub release setup](docs/GITHUB_SETUP.md). The setup program embeds the matching public key; the private key must never be committed.

## Development

- Python 3.12
- Install runtime dependencies: `python -m pip install -r requirements-runtime.txt`
- Run tests: `python -m unittest discover -s tests -v`
- Run demo: `python main.py --demo`
- Run normally: `python main.py`
- Build on the matching native OS with `python build/build_application.py --platform <target>`
- Build its setup with `python build/build_setup.py --platform <target>`

## Security notes

- HTTPS certificate verification is mandatory.
- SSH host keys are checked against a known_hosts file.
- The dashboard binds to loopback by default and requires a random session token.
- Hypervisor credentials remain in memory in this preview; persistent encrypted credential-vault support is not implemented.
- External Python plugins are disabled pending signed plugin installation and sandboxing.
- Destructive VM/process actions require confirmation and are audited.

See [SECURITY.md](SECURITY.md) for vulnerability reporting guidance.
