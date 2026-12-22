# Third-party software notices

Direct dependencies are pinned in `requirements-runtime.txt`, `requirements-build.txt`, `requirements-test.txt` and `requirements-release.txt`. They remain subject to their respective upstream licences; consult each upstream project before redistributing modified versions.

The binary release process currently packages the application and setup executables. A generated SBOM and a consolidated copy of every dependency licence text are not yet included in releases. Maintainers should add these compliance materials before treating the binary distribution as an enterprise or regulated-software release.

The Windows application icon is generated from the repository's branding asset. The current setup UI is a Python/Tkinter program compiled with Nuitka; Inno Setup is not used by the current pipeline.
