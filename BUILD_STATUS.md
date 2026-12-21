# NomBra V5 build status
The release workflow now runs automatically on pushes to main and on version tags. It builds application archives and separate setup programs for Windows x64, Linux x64, macOS Apple Silicon, and macOS Intel on native GitHub-hosted runners.

The Windows application receives the cobra icon. The Windows setup program intentionally does not receive it. Linux and macOS setups are platform-specific executables/app bundles.

The release job uploads workflow artifacts for each target. Publishing an installable public GitHub Release still requires a public binary repository, the repository variable NOMBRA_RELEASES_REPO, the NOMBRA_RELEASES_TOKEN secret, and NOMBRA_RELEASE_SIGNING_KEY_B64. The configured installer refuses to install until a trusted public key and signed release manifest are available.
