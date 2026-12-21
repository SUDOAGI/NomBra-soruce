from __future__ import annotations
import argparse,hashlib,json,os,shutil,subprocess,sys,tarfile,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument("--platform",required=True,choices=["windows-x64","linux-x64","macos-arm64","macos-x64"]);a=p.parse_args()
    if a.platform.startswith("windows") and os.name!="nt":raise SystemExit("Build Windows executable on a Windows runner.")
    if a.platform.startswith("linux") and not sys.platform.startswith("linux"):raise SystemExit("Build Linux executable on a Linux runner.")
    if a.platform.startswith("macos") and sys.platform!="darwin":raise SystemExit("Build macOS executable on a macOS runner.")
    icon=ROOT/"branding"/"nombra.ico"
    if os.name=="nt" and not icon.is_file():raise SystemExit("Generate branding/nombra.ico from the approved cobra SVG before compiling.")
    native=ROOT/"build"/"native";release=ROOT/"build"/"release";native.mkdir(parents=True,exist_ok=True);release.mkdir(parents=True,exist_ok=True)
    cmd=[sys.executable,"-m","nuitka","--mode=standalone","--assume-yes-for-downloads","--output-dir="+str(native),"--output-filename=NomBra.exe" if os.name=="nt" else "--output-filename=NomBra","--include-data-dir="+str(ROOT/"dashboard"/"static")+"=dashboard/static","--include-package=providers","--include-package=nombra","--include-package=dashboard","--include-package=transport","--include-package=vm_manager","--include-package=asyncssh","--include-package=cryptography"]
    if os.name=="nt":cmd += ["--windows-icon-from-ico="+str(icon),"--windows-console-mode=disable"]
    cmd.append(str(ROOT/"main.py"));subprocess.run(cmd,cwd=ROOT,check=True)
    dist=next((x for x in native.glob("*.dist") if x.is_dir()),None)
    if dist is None:raise SystemExit("Nuitka standalone output directory was not found.")
    if a.platform=="windows-x64":
        target=release/"NomBra-Windows-x64.zip"
        with zipfile.ZipFile(target,"w",zipfile.ZIP_DEFLATED) as z:
            for f in dist.rglob("*"):
                if f.is_file():z.write(f,f.relative_to(dist).as_posix())
    elif a.platform=="linux-x64":
        target=release/"NomBra-Linux-x64.tar.gz"
        with tarfile.open(target,"w:gz") as t:t.add(dist,arcname="NomBra")
    else:
        target=release/("NomBra-macOS-arm64.zip" if a.platform.endswith("arm64") else "NomBra-macOS-x64.zip")
        with zipfile.ZipFile(target,"w",zipfile.ZIP_DEFLATED) as z:
            for f in dist.rglob("*"):
                if f.is_file():z.write(f,f.relative_to(dist).as_posix())
    files=[{"path":p.relative_to(release).as_posix(),"sha256":sha(p),"size":p.stat().st_size} for p in release.iterdir() if p.is_file()]
    (release/"build-info.json").write_text(json.dumps({"platform":a.platform,"files":files},indent=2),encoding="utf-8")
    print("Created",target)
if __name__=="__main__":main()
