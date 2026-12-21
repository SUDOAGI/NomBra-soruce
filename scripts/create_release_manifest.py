from __future__ import annotations
import argparse,base64,hashlib,json,os,re
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    a=argparse.ArgumentParser();a.add_argument("--release-dir",type=Path,default=Path("build/release"));a.add_argument("--version",required=True);a.add_argument("--repository",default=os.getenv("NOMBRA_RELEASES_REPO","SUDOAGI/NomBra-Releases"));x=a.parse_args()
    m=re.fullmatch(r"v?(\d+\.\d+\.\d+)",x.version)
    if not m:raise SystemExit("Version must be MAJOR.MINOR.PATCH")
    key=base64.b64decode(os.environ["NOMBRA_RELEASE_SIGNING_KEY_B64"],validate=True);private=Ed25519PrivateKey.from_private_bytes(key)
    assets={}
    for platform,name in {"windows-x64":"NomBra-Windows-x64.zip","linux-x64":"NomBra-Linux-x64.tar.gz","macos-arm64":"NomBra-macOS-arm64.zip","macos-x64":"NomBra-macOS-x64.zip"}.items():
        p=x.release_dir/name
        if not p.is_file():raise SystemExit("Missing "+str(p))
        assets[platform]={"asset":name,"size":p.stat().st_size,"sha256":digest(p)}
    manifest={"schema_version":1,"product":"NomBra Infinity","version":m.group(1),"channel":"stable","release_repository":x.repository,"platforms":assets}
    raw=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode();(x.release_dir/"latest.json").write_bytes(raw);(x.release_dir/"latest.json.sig").write_text(base64.b64encode(private.sign(raw)).decode()+"\n")
if __name__=="__main__":main()
