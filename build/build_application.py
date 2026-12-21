from __future__ import annotations
import argparse,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def run():
    p=argparse.ArgumentParser();p.add_argument("--platform",default=None);p.parse_args()
    icon=ROOT/"branding"/"nombra.ico"
    if os.name=="nt" and not icon.is_file():
        raise SystemExit("Cobra icon was not generated. Build workflow must create branding/nombra.ico from the approved SVG first.")
    out=ROOT/"build"/"release";out.mkdir(parents=True,exist_ok=True)
    cmd=[sys.executable,"-m","nuitka","--mode=standalone","--assume-yes-for-downloads","--output-dir="+str(out),"--output-filename=NomBra.exe" if os.name=="nt" else "--output-filename=NomBra","--include-data-dir="+str(ROOT/"dashboard"/"static")+"=dashboard/static","--include-package=providers","--include-package=nombra","--include-package=dashboard","--include-package=transport","--include-package=vm_manager","--include-package=asyncssh","--include-package=cryptography"]
    if os.name=="nt":cmd += ["--windows-icon-from-ico="+str(icon),"--windows-console-mode=disable"]
    cmd.append(str(ROOT/"main.py"))
    subprocess.run(cmd,cwd=ROOT,check=True)
    print("Application compiled. Cobra icon is applied to the main executable only.")
if __name__=="__main__":run()
