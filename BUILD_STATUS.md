# NomBra V5 upload/build status

This private repository contains the V5 source tree and GitHub Actions build definitions.

Current state:
- Source application: development preview.
- GitHub CI: configured; must run and pass after upload.
- Native compilation: runs on native hosted runners.
- Setup executable: separate build target; cobra application icon is not assigned to the setup executable.
- Cobra application icon: source vector is stored under branding; the binary ICO asset must be generated/validated by the Windows build pipeline before the app build can be considered complete.
- Release signing: not configured until the publisher creates the Ed25519 key and stores the private key as an Actions secret.
- Public binary releases: require a separate release repository and scoped publishing secret.
- Live hypervisor integration and cross-platform release testing remain outstanding.

Do not describe an untested build as a production-ready installer.
