import csv,json
from pathlib import Path
def export_csv(rows,path):
    rows=list(rows)
    if not rows:Path(path).write_text("",encoding="utf-8");return
    with Path(path).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def export_json(rows,path):Path(path).write_text(json.dumps(list(rows),indent=2),encoding="utf-8")
