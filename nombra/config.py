from __future__ import annotations
import json, os, sys
from pathlib import Path

DEFAULTS={"dashboard_host":"127.0.0.1","dashboard_port":8765,"open_browser":True,"max_hosts":256,"worker_count":24,"monitor_interval_seconds":30}
def data_home():
    if os.environ.get("NOMBRA_HOME"): return Path(os.environ["NOMBRA_HOME"]).expanduser().resolve()
    if sys.platform=="win32": base=Path(os.environ.get("LOCALAPPDATA",Path.home()/"AppData/Local"))
    elif sys.platform=="darwin": base=Path.home()/"Library/Application Support"
    else: base=Path(os.environ.get("XDG_DATA_HOME",Path.home()/".local/share"))
    return base/"NomBra"
class Config:
    def __init__(self):
        self.home=data_home(); self.home.mkdir(parents=True,exist_ok=True); self.path=self.home/"settings.json"; self.values=dict(DEFAULTS)
        if self.path.exists():
            try:
                raw=json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(raw,dict): self.values.update({k:v for k,v in raw.items() if k in DEFAULTS})
            except (ValueError,OSError): pass
    def __getitem__(self,k): return self.values[k]
    def save(self):
        p=self.path.with_suffix(".tmp"); p.write_text(json.dumps(self.values,indent=2),encoding="utf-8")
        try: p.chmod(0o600)
        except OSError: pass
        p.replace(self.path)
