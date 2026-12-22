# NomBra Infinity V5 — User Preview

NomBra is an early preview for local infrastructure monitoring and management.

## Installing

Download the installer for your operating system from the latest stable release:

- Windows x64: `NomBra-Setup.exe`
- Linux x64: `NomBra-Setup-Linux-x64`
- macOS Apple Silicon: `NomBra-Setup-macOS-arm64.zip`
- macOS Intel: `NomBra-Setup-macOS-x64.zip`

The setup program retrieves the matching precompiled application bundle from GitHub Releases, verifies the signed release manifest and checksum, then installs it. A stable release and public repository access are required.

## Running a source preview

Use Python 3.12, install `requirements-runtime.txt`, then run `python main.py --demo` for sample data or `python main.py` for a new empty dashboard. The app prints a one-time local session URL. Keep it private because it contains the session token.

Hypervisor integrations require appropriate least-privilege credentials. Review the security notes and provider limitations before connecting real systems.
