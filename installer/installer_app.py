from __future__ import annotations
import base64,hashlib,json,os,platform,shutil,ssl,subprocess,sys,tempfile,threading,urllib.request,zipfile,tarfile
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from pathlib import Path
from installer.archive_utils import safe_extract_zip,sha256_file
from installer.network_security import validate_release_url
from installer.release_manifest import verify_manifest
from installer.trusted_release_key import PUBLIC_KEY_B64
REPO="SUDOAGI/NomBra-soruce"
MANIFEST=f"https://github.com/{REPO}/releases/latest/download/latest.json"
SIGNATURE=f"https://github.com/{REPO}/releases/latest/download/latest.json.sig"
ALLOWED_REDIRECTS={"github.com","release-assets.githubusercontent.com","objects.githubusercontent.com"}
class Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        from urllib.parse import urlsplit
        u=urlsplit(newurl)
        if u.scheme!="https" or u.hostname not in ALLOWED_REDIRECTS:raise ValueError("Rejected non-HTTPS or untrusted download redirect")
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def get(url,limit=2*1024*1024):
    validate_release_url(url)
    opener=urllib.request.build_opener(urllib.request.HTTPSHandler(context=ssl.create_default_context()),Redirect())
    with opener.open(url,timeout=30) as r:
        data=r.read(limit+1)
        if len(data)>limit:raise ValueError("Server response exceeded the permitted size")
        return data
def platform_key():
    m=platform.machine().lower()
    if sys.platform=="win32" and m in ("amd64","x86_64"):return "windows-x64"
    if sys.platform.startswith("linux") and m in ("amd64","x86_64"):return "linux-x64"
    if sys.platform=="darwin" and m in ("arm64","aarch64"):return "macos-arm64"
    if sys.platform=="darwin" and m in ("x86_64","amd64"):return "macos-x64"
    raise RuntimeError("This operating system or CPU architecture does not have a NomBra build yet.")
def install_bundle(bundle,dest):
    dest=Path(dest).expanduser().resolve();dest.mkdir(parents=True,exist_ok=True)
    if bundle.suffix==".zip":
        safe_extract_zip(bundle,dest)
    elif bundle.name.endswith(".tar.gz"):
        with tarfile.open(bundle,"r:gz") as t:
            root=dest.resolve()
            for member in t.getmembers():
                target=(dest/member.name).resolve()
                if root not in target.parents and target!=root:raise ValueError("Unsafe archive path")
            t.extractall(dest,filter="data")
    else:raise ValueError("Unsupported application archive")
    exe=dest/("NomBra.exe" if sys.platform=="win32" else "NomBra")
    if sys.platform=="win32":
        if not exe.is_file():raise ValueError("The archive does not contain NomBra.exe")
    else:
        if not exe.is_file():raise ValueError("The archive does not contain NomBra")
        exe.chmod(0o755)
    return exe
class Installer(tk.Tk):
    def __init__(self):
        super().__init__();self.title("NomBra Infinity Setup");self.geometry("650x430");self.resizable(False,False)
        default=Path(os.environ.get("LOCALAPPDATA",Path.home()))/"Programs"/"NomBra" if os.name=="nt" else Path.home()/"Applications"/"NomBra"
        self.path=tk.StringVar(value=str(default));self.status=tk.StringVar(value="Ready to check the signed release.")
        ttk.Label(self,text="NOMBrA INFINITY",font=("Segoe UI",25,"bold")).pack(pady=(28,5))
        ttk.Label(self,text="Version 5 · Secure application installer",font=("Segoe UI",11)).pack()
        ttk.Label(self,text="Installation folder",font=("Segoe UI",11,"bold")).pack(anchor="w",padx=38,pady=(34,7))
        row=ttk.Frame(self);row.pack(fill="x",padx=38);ttk.Entry(row,textvariable=self.path).pack(side="left",fill="x",expand=True);ttk.Button(row,text="Browse…",command=self.browse).pack(side="left",padx=8)
        ttk.Label(self,text="NomBra Setup downloads the precompiled application, verifies its Ed25519 signature and SHA-256 hash, then installs it. The cobra app icon is not used by this installer.",wraplength=570).pack(padx=38,pady=20)
        self.progress=ttk.Progressbar(self,mode="indeterminate");self.progress.pack(fill="x",padx=38,pady=8)
        ttk.Label(self,textvariable=self.status).pack(padx=38,pady=5)
        row=ttk.Frame(self);row.pack(side="bottom",fill="x",padx=38,pady=25);ttk.Button(row,text="Cancel",command=self.destroy).pack(side="right");self.button=ttk.Button(row,text="Install",command=self.start);self.button.pack(side="right",padx=8)
    def browse(self):
        p=filedialog.askdirectory()
        if p:self.path.set(p)
    def start(self):
        if PUBLIC_KEY_B64.startswith("CONFIGURE_"):
            messagebox.showerror("Publisher configuration required","The release verification public key has not yet been pinned. Setup will not install unsigned or unverified binaries.");return
        self.button.configure(state="disabled");self.progress.start(12);threading.Thread(target=self.worker,daemon=True).start()
    def worker(self):
        try:
            self.set_status("Downloading signed release manifest…")
            raw=get(MANIFEST);sig=get(SIGNATURE,65536).decode().strip();manifest=verify_manifest(raw,sig,PUBLIC_KEY_B64)
            key=platform_key();asset=manifest["platforms"][key];url=validate_release_url(asset["url"])
            self.set_status("Downloading NomBra "+manifest["version"]+"…")
            with tempfile.TemporaryDirectory(prefix="nombra-setup-") as td:
                archive=Path(td)/asset["asset"];data=get(url,2*1024*1024*1024);archive.write_bytes(data)
                if len(data)!=int(asset["size"]) or hashlib.sha256(data).hexdigest()!=asset["sha256"]:raise ValueError("Download size or SHA-256 verification failed")
                self.set_status("Installing verified application…")
                exe=install_bundle(archive,self.path.get())
            self.after(0,lambda:self.finished(exe))
        except Exception as e:self.after(0,lambda: self.failed(str(e)))
    def set_status(self,s):self.after(0,lambda:self.status.set(s))
    def finished(self,exe):
        self.progress.stop();self.button.configure(state="normal");self.status.set("Installation completed successfully.")
        if messagebox.askyesno("NomBra installed","NomBra Infinity is installed. Launch it now?"):
            try:subprocess.Popen([str(exe)],cwd=str(exe.parent))
            except Exception as e:messagebox.showerror("Launch failed",str(e))
        self.destroy()
    def failed(self,e):
        self.progress.stop();self.button.configure(state="normal");self.status.set("Installation failed.");messagebox.showerror("Installation failed",e)
def self_test():
    """Smoke-test the compiled setup program without opening its GUI."""
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        public_key=base64.b64decode(PUBLIC_KEY_B64,validate=True)
        if len(public_key)!=32:
            raise ValueError("Pinned release public key must be exactly 32 bytes")
        Ed25519PublicKey.from_public_bytes(public_key)
        current=platform_key()
        validate_release_url(MANIFEST)
        validate_release_url(SIGNATURE)
        print("NomBra Setup self-test passed for "+current)
        return 0
    except Exception as exc:
        print("NomBra Setup self-test failed: "+str(exc),file=sys.stderr)
        return 2

def main():
    if "--self-test" in sys.argv[1:]:
        return self_test()
    Installer().mainloop()
    return 0

if __name__=="__main__":
    raise SystemExit(main())
