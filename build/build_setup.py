from __future__ import annotations
import argparse,os,plistlib,shutil,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument("--platform",required=True,choices=["windows-x64","linux-x64","macos-arm64","macos-x64"]);a=p.parse_args()
    if a.platform=="windows-x64" and os.name!="nt":raise SystemExit("Windows setup must be compiled on a Windows runner.")
    if a.platform=="linux-x64" and not sys.platform.startswith("linux"):raise SystemExit("Linux setup must be compiled on a Linux runner.")
    if a.platform.startswith("macos") and sys.platform!="darwin":raise SystemExit("macOS setup must be compiled on a macOS runner.")
    out=ROOT/"build"/"setup";release=ROOT/"build"/"release";out.mkdir(parents=True,exist_ok=True);release.mkdir(parents=True,exist_ok=True)
    filename="NomBra-Setup.exe" if a.platform=="windows-x64" else "NomBra-Setup"
    # Tkinter's Tcl/Tk runtime must be collected into the standalone setup program.
    command=[sys.executable,"-m","nuitka","--mode=onefile","--assume-yes-for-downloads","--enable-plugin=tk-inter","--output-dir="+str(out),"--output-filename="+filename,"--include-package=installer","--include-package=cryptography"]
    if a.platform=="windows-x64":command.append("--windows-console-mode=disable")
    command.append(str(ROOT/"installer"/"installer_app.py"))
    subprocess.run(command,cwd=ROOT,check=True)
    executable=out/filename
    if not executable.is_file():raise SystemExit("Nuitka did not produce "+filename)
    if a.platform=="windows-x64":
        shutil.copy2(executable,release/"NomBra-Setup.exe")
    elif a.platform=="linux-x64":
        dest=release/"NomBra-Setup-Linux-x64";shutil.copy2(executable,dest);dest.chmod(0o755)
    else:
        app=release/("NomBra-Setup-macOS-arm64.app" if a.platform.endswith("arm64") else "NomBra-Setup-macOS-x64.app")
        macos=app/"Contents"/"MacOS";macos.mkdir(parents=True,exist_ok=True)
        target=macos/"NomBra-Setup";shutil.copy2(executable,target);target.chmod(0o755)
        info={"CFBundleName":"NomBra Setup","CFBundleDisplayName":"NomBra Setup","CFBundleIdentifier":"com.nombra.infinity.setup","CFBundleVersion":"5.0.0","CFBundlePackageType":"APPL","LSMinimumSystemVersion":"11.0"}
        (app/"Contents"/"Info.plist").write_bytes(plistlib.dumps(info))
        archive=release/("NomBra-Setup-macOS-arm64.zip" if a.platform.endswith("arm64") else "NomBra-Setup-macOS-x64.zip")
        with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
            for f in app.rglob("*"):
                if f.is_file():z.write(f,f.relative_to(release).as_posix())
        # The app bundle is already inside the ZIP. Remove the directory so
        # the release uploader receives files only.
        shutil.rmtree(app)
    print("Created setup installer for",a.platform)
if __name__=="__main__":main()
