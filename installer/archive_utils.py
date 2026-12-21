from __future__ import annotations
import hashlib,zipfile
from pathlib import Path,PurePosixPath
def sha256_file(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
    return h.hexdigest()
def safe_extract_zip(archive,destination):
    dest=Path(destination).resolve()
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            rel=PurePosixPath(info.filename)
            if rel.is_absolute() or ".." in rel.parts:raise ValueError("Unsafe archive path")
            target=(dest/Path(*rel.parts)).resolve()
            if dest not in target.parents and target!=dest:raise ValueError("Archive path traversal rejected")
        z.extractall(dest)
def verify_bundle_manifest(root,expected_platform=None,expected_version=None):
    import json
    root=Path(root);m=json.loads((root/"bundle_manifest.json").read_text())
    if not m.get("complete"):raise ValueError("Bundle is not marked complete")
    if expected_platform and m.get("platform")!=expected_platform:raise ValueError("Wrong bundle platform")
    if expected_version and m.get("version")!=expected_version:raise ValueError("Wrong bundle version")
    for item in m.get("files",[]):
        p=(root/item["path"]).resolve()
        if root.resolve() not in p.parents:raise ValueError("Invalid bundle manifest path")
        if sha256_file(p)!=item["sha256"]:raise ValueError("Bundle file checksum mismatch")
    return m
