# NomBra Infinity V5.1.0 — Reliability & Monitoring

NomBra Infinity is an infrastructure dashboard and management tool with provider adapters for Proxmox VE, VMware vCenter and Linux-over-SSH hosts.

## V5.1.0 highlights

- Optional local credential vault using Scrypt key derivation and authenticated Fernet encryption.
- Vault passphrases are never stored. The vault starts locked after each application restart.
- Encrypted credentials are persisted only while the vault is unlocked; users can initialise, unlock and lock it from Settings.
- Repeated active threshold alerts are updated instead of duplicated on every monitoring sample.
- Existing provider support, loopback-only dashboard defaults and session-token protection are retained.

## Current status

V5.1.0 is an early-preview release, not a claim of production readiness. Provider capabilities and operational safeguards vary. Review [provider support](docs/PROVIDERS.md), [security design](docs/SECURITY.md), [V5.1 release notes](docs/V5.1_DEVELOPMENT.md), and [known limitations](BUILD_STATUS.md) before connecting real infrastructure. Do not expose the dashboard to an untrusted network.

## Releases and installation

The GitHub Actions release workflow builds native binaries for Windows x64, Linux x64, macOS Apple Silicon and macOS Intel. Each platform has a separate application archive and setup program.

On Windows, run `NomBra-Setup.exe`. Setup downloads the latest stable Windows application from this repository's GitHub Releases, verifies the signed Ed25519 manifest and SHA-256 checksum, then installs it. Linux and macOS setup packages follow the same signed-release manifest. CI prereleases are for testing; the installer only accepts stable version releases.

Stable releases require the Actions secret `NOMBRA_RELEASE_SIGNING_KEY_B64` to match the public key embedded in [installer/trusted_release_key.py](installer/trusted_release_key.py). Never commit or share the private key.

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
- SSH host keys are checked against a verified known_hosts file.
- The dashboard binds to loopback by default and requires a random session token.
- The optional credential vault encrypts supported connection credentials at rest. Losing the vault passphrase means those saved credentials cannot be recovered.
- Persistent encrypted credential storage does not make the entire application production-hardened; review the security notes and provider limitations.
- External Python plugins remain disabled pending signed plugin installation and sandboxing.
- Destructive VM/process actions require confirmation and are audited.

See [SECURITY.md](SECURITY.md) for vulnerability reporting guidance.
