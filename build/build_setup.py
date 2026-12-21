from __future__ import annotations
import os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def run():
    if os.name!="nt":raise SystemExit("The Windows setup executable must be built on a Windows runner.")
    # The setup binary deliberately receives no NomBra cobra icon.
    subprocess.run([sys.executable,"-m","nuitka","--mode=onefile","--windows-console-mode=disable","--output-dir="+str(ROOT/"build"/"setup"),str(ROOT/"installer"/"installer_app.py")],cwd=ROOT,check=True)
    print("NomBra-Setup.exe built without the cobra application icon.")
if __name__=="__main__":run()
