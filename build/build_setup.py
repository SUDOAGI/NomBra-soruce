from __future__ import annotations
import os,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    if os.name!="nt":raise SystemExit("NomBra-Setup.exe must be compiled on a Windows runner.")
    # Deliberately no --windows-icon-from-ico: the setup executable must not use the cobra app icon.
    out=ROOT/"build"/"setup";rel=ROOT/"build"/"release";out.mkdir(parents=True,exist_ok=True);rel.mkdir(parents=True,exist_ok=True)
    subprocess.run([sys.executable,"-m","nuitka","--mode=onefile","--windows-console-mode=disable","--output-dir="+str(out),"--output-filename=NomBra-Setup.exe","--include-package=installer","--include-package=cryptography",str(ROOT/"installer"/"installer_app.py")],cwd=ROOT,check=True)
    exe=out/"NomBra-Setup.exe"
    if not exe.is_file():raise SystemExit("Nuitka did not produce NomBra-Setup.exe")
    shutil.copy2(exe,rel/"NomBra-Setup.exe")
    print("Created NomBra-Setup.exe without cobra icon.")
if __name__=="__main__":main()
