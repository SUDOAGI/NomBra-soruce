# Installation

## Windows

1. Open this repository's **Releases** page and download `NomBra-Setup.exe`.
2. Run the setup program and choose an installation directory.
3. Setup downloads the latest stable Windows application bundle, checks the signed release manifest and SHA-256 checksum, then installs it.
4. The installer needs internet access and public read access to this repository's GitHub Releases. Draft releases and CI prereleases are not used.

## Linux and macOS

Use the matching platform setup asset from the latest stable release:

- Linux x64: `NomBra-Setup-Linux-x64`
- macOS Apple Silicon: `NomBra-Setup-macOS-arm64.zip`
- macOS Intel: `NomBra-Setup-macOS-x64.zip`

The setup program downloads and verifies the matching application archive before installing it.

## Source preview

For development, use Python 3.12, install `requirements-runtime.txt`, and run `python main.py --demo`. Real provider connections require correctly configured least-privilege credentials and verified SSH known_hosts entries.
