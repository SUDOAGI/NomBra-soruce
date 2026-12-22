# NomBra V5.1.0 build and release status

## V5.1.0 changes

- Added an optional local credential vault. Scrypt derives a key from a user passphrase; Fernet provides authenticated encryption. The passphrase is not persisted and the vault starts locked after restart.
- Added dashboard controls to initialise, unlock and lock the vault.
- Connected provider operations to vault-backed credential retrieval.
- Deduplicated active threshold alerts so repeated samples update an existing alert; acknowledging an alert permits a new alert later.

## Build targets

The release workflow compiles native binaries on four hosted runners:

- Windows x64: `NomBra-Windows-x64.zip` and `NomBra-Setup.exe`
- Linux x64: `NomBra-Linux-x64.tar.gz` and `NomBra-Setup-Linux-x64`
- macOS Apple Silicon: `NomBra-macOS-arm64.zip` and `NomBra-Setup-macOS-arm64.zip`
- macOS Intel: `NomBra-macOS-x64.zip` and `NomBra-Setup-macOS-x64.zip`

The cobra icon is applied to the Windows application only, not to the Windows setup program. The macOS setup app bundle is zipped as a single release asset before upload.

## Release process

Pushes to `main` create CI prerelease builds. Version tags matching `v*.*.*` create stable releases. All eight platform files must upload before publication. Version-tag releases also include `latest.json` and `latest.json.sig`, signed with the Ed25519 private key held in the GitHub Actions secret `NOMBRA_RELEASE_SIGNING_KEY_B64`.

The installer downloads the latest stable manifest from this same repository, verifies the pinned public key signature and the selected platform archive's size and SHA-256 checksum, then installs the app. The source repository must be public for unauthenticated end-user downloads.

## Known limitations

This remains an early preview. Dashboard remote access, complete provider metric coverage, graphical console streaming, backup orchestration, signed third-party plugins, and complete enterprise role-based access controls are not implemented. Credential vault encryption protects saved credentials at rest, but does not protect against malware or an attacker who can access an unlocked application session. Losing the vault passphrase makes saved credentials unrecoverable.

## Maintainer release prerequisite

The pinned public verification key is in `installer/trusted_release_key.py`. Add the matching private key as the `NOMBRA_RELEASE_SIGNING_KEY_B64` Actions secret before pushing a version tag. Never commit or share that private key.
