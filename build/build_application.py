from __future__ import annotations
import argparse,os,subprocess,sys,tarfile,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument("--platform",required=True,choices=["windows-x64","linux-x64","macos-arm64","macos-x64"]);a=p.parse_args()
    if a.platform=="windows-x64" and os.name!="nt":raise SystemExit("Build Windows on a Windows runner.")
    if a.platform=="linux-x64" and not sys.platform.startswith("linux"):raise SystemExit("Build Linux on a Linux runner.")
    if a.platform.startswith("macos") and sys.platform!="darwin":raise SystemExit("Build macOS on a macOS runner.")
    icon=ROOT/"branding"/"nombra.ico"
    if a.platform=="windows-x64" and not icon.is_file():raise SystemExit("The Windows runner must generate branding/nombra.ico before compiling.")
    native=ROOT/"build"/"native";release=ROOT/"build"/"release";native.mkdir(parents=True,exist_ok=True);release.mkdir(parents=True,exist_ok=True)
    command=[sys.executable,"-m","nuitka","--mode=standalone","--assume-yes-for-downloads","--output-dir="+str(native),"--output-filename=NomBra.exe" if os.name=="nt" else "--output-filename=NomBra","--include-data-dir="+str(ROOT/"dashboard"/"static")+"=dashboard/static","--include-package=providers","--include-package=nombra","--include-package=dashboard","--include-package=transport","--include-package=vm_manager","--include-package=asyncssh","--include-package=cryptography"]
    if os.name=="nt":command += ["--windows-icon-from-ico="+str(icon),"--windows-console-mode=disable"]
    command.append(str(ROOT/"main.py"));subprocess.run(command,cwd=ROOT,check=True)
    dist=next((x for x in native.glob("*.dist") if x.is_dir()),None)
    if dist is None:raise SystemExit("Nuitka standalone output directory was not found.")
    if a.platform=="windows-x64":target=release/"NomBra-Windows-x64.zip"
    elif a.platform=="linux-x64":target=release/"NomBra-Linux-x64.tar.gz"
    elif a.platform=="macos-arm64":target=release/"NomBra-macOS-arm64.zip"
    else:target=release/"NomBra-macOS-x64.zip"
    if target.suffix==".zip":
        with zipfile.ZipFile(target,"w",zipfile.ZIP_DEFLATED) as z:
            for f in dist.rglob("*"):
                if f.is_file():z.write(f,f.relative_to(dist).as_posix())
    else:
        with tarfile.open(target,"w:gz") as t:
            for f in dist.iterdir():t.add(f,arcname=f.name)
    print("Created",target)
if __name__=="__main__":main()
