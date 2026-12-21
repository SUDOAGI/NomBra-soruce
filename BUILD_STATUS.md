# NomBra V5 upload/build status
Source, dashboard, providers, installer modules, tests, documentation and GitHub Actions workflows are committed in this private repository.
- CI and native compilation workflows are configured but must be run and inspected before release.
- Windows CI generates the cobra ICO from `branding/nombra-logo.svg` and passes it only to the main application Nuitka build.
- The setup executable is built without a custom application icon.
- Release signing remains unconfigured until the publisher generates a signing key and adds the private key as an Actions secret.
- Binary publication requires a separate public release repository and a scoped GitHub publishing secret.
- Live hypervisor tests, graphical console streaming, backup orchestration, multi-user management and full vCenter performance counters remain incomplete.
