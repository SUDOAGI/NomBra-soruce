# NomBra Infinity V5.0.0 — Infinity Forge

Private source repository for NomBra Infinity V5.

## Build and distribution
NomBra is compiled on native GitHub Actions runners. End users receive only signed binary release assets, never this source repository. The Windows installer is a separate executable named `NomBra-Setup.exe`; it downloads the already-compiled Windows application, verifies its signature and checksum, asks for an installation directory, and installs it. The cobra icon is assigned only to the main application executable (`NomBra.exe`), never to the setup executable.

## Development
- Python 3.12
- Install the pinned build dependencies in `requirements-build.txt`
- Run `python -m unittest discover -s tests -v`
- Build the application with `python build/build_application.py`
- Build the Windows setup with `python build/build_setup.py` on Windows

## GitHub release configuration
See `docs/GITHUB_SETUP.md`. Keep the Ed25519 signing private key and GitHub publishing token in Actions secrets only. The public verification key is pinned in `installer/trusted_release_key.py`.

## Security
- HTTPS certificate verification is mandatory.
- Redirects are restricted to the original HTTPS host.
- SSH uses AsyncSSH with strict known_hosts verification.
- Dashboard binds to loopback by default and requires a session token.
- Credentials are held in memory only in this preview.
- Dangerous VM/process actions require exact-ID confirmation and are audited.
- External Python plugins are disabled until signed plugin installation and sandboxing exist.

## Scope notice
Provider features vary by hypervisor and version. In this build, Proxmox API inventory/selected lifecycle operations and Linux-over-SSH monitoring are implemented; vCenter host performance metrics, graphical console streaming, Docker/Kubernetes administration, backup orchestration, and multi-user remote access remain planned/incomplete. Do not expose this development dashboard to an untrusted network.
