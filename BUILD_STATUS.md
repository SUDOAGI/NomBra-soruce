# NomBra V5 build and release status

## Build targets

The release workflow compiles native binaries on four hosted runners:

- Windows x64: `NomBra-Windows-x64.zip` and `NomBra-Setup.exe`
- Linux x64: `NomBra-Linux-x64.tar.gz` and `NomBra-Setup-Linux-x64`
- macOS Apple Silicon: `NomBra-macOS-arm64.zip` and `NomBra-Setup-macOS-arm64.zip`
- macOS Intel: `NomBra-macOS-x64.zip` and `NomBra-Setup-macOS-x64.zip`

The cobra icon is applied to the Windows application only, not to the Windows setup program. The macOS setup app bundle is zipped as a single release asset; the unzipped .app directory is removed before upload.

## Release process

Pushes to `main` create prerelease builds for CI. Version tags matching `v*.*.*` create stable releases. All eight platform files must upload before a release is published. Version-tag releases also include `latest.json` and `latest.json.sig`, signed with the Ed25519 private key held in the GitHub Actions secret `NOMBRA_RELEASE_SIGNING_KEY_B64`.

The installer downloads the latest stable manifest from this same repository, verifies the pinned public key signature and the selected platform archive's size and SHA-256 checksum, then installs the app. The source repository must be public for unauthenticated end-user downloads.

## Known limitations

This is an early preview. Dashboard remote access, persistent encrypted credential storage, full vCenter performance metrics, graphical console streaming, backup orchestration, and complete enterprise role-based access controls are not implemented. Review the security documentation before connecting production systems.

## Maintainer release prerequisite

The pinned public verification key is in `installer/trusted_release_key.py`. Add the contents of the locally held matching private-key file as the `NOMBRA_RELEASE_SIGNING_KEY_B64` Actions secret before pushing a version tag. Never commit or share that private key.
