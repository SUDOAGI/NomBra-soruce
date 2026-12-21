from __future__ import annotations
import json
from pathlib import Path
class PluginRegistry:
    def __init__(self,root):self.root=Path(root);self.root.mkdir(parents=True,exist_ok=True)
    def discover(self):
        result=[]
        for path in sorted(self.root.glob("*/manifest.json")):
            try:
                data=json.loads(path.read_text(encoding="utf-8"))
                result.append({"id":path.parent.name,"name":data.get("name",path.parent.name),"version":data.get("version","unknown"),"enabled":False,"trusted":False,"execution":"disabled"})
            except Exception:continue
        return result
