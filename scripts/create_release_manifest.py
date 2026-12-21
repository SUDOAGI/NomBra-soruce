from __future__ import annotations
import argparse,base64,hashlib,json,os,re
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
def digest(p):
    h=hashlib.sha256()
    with Path(p).open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument("--release-dir",type=Path,default=Path("build/release"));parser.add_argument("--version",required=True);parser.add_argument("--repository",default=os.getenv("NOMBRA_RELEASES_REPO","SUDOAGI/NomBra-Releases"));args=parser.parse_args()
    match=re.fullmatch(r"v?(\d+\.\d+\.\d+)",args.version)
    if not match:raise SystemExit("Version must be MAJOR.MINOR.PATCH")
    encoded=os.environ.get("NOMBRA_RELEASE_SIGNING_KEY_B64","")
    if not encoded:raise SystemExit("Missing GitHub Actions secret NOMBRA_RELEASE_SIGNING_KEY_B64")
    private=Ed25519PrivateKey.from_private_bytes(base64.b64decode(encoded,validate=True));tag="v"+match.group(1)
    archives={"windows-x64":"NomBra-Windows-x64.zip","linux-x64":"NomBra-Linux-x64.tar.gz","macos-arm64":"NomBra-macOS-arm64.zip","macos-x64":"NomBra-macOS-x64.zip"}
    setups={"windows-x64":"NomBra-Setup.exe","linux-x64":"NomBra-Setup-Linux-x64","macos-arm64":"NomBra-Setup-macOS-arm64.zip","macos-x64":"NomBra-Setup-macOS-x64.zip"}
    platforms={}
    for platform,name in archives.items():
        for required in (name,setups[platform]):
            if not (args.release_dir/required).is_file():raise SystemExit("Missing release asset "+required)
        app=args.release_dir/name;setup=args.release_dir/setups[platform]
        platforms[platform]={"asset":name,"url":f"https://github.com/{args.repository}/releases/download/{tag}/{name}","size":app.stat().st_size,"sha256":digest(app),"setup_asset":setup.name,"setup_size":setup.stat().st_size,"setup_sha256":digest(setup)}
    manifest={"schema_version":1,"product":"NomBra Infinity","version":match.group(1),"channel":"stable","release_repository":args.repository,"source_repository":"SUDOAGI/NomBra-soruce","platforms":platforms}
    raw=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode("utf-8")
    (args.release_dir/"latest.json").write_bytes(raw);(args.release_dir/"latest.json.sig").write_text(base64.b64encode(private.sign(raw)).decode("ascii")+"\n",encoding="ascii")
if __name__=="__main__":main()
