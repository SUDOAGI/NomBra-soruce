from __future__ import annotations
import sqlite3,json,time,hashlib,threading
from pathlib import Path
SCHEMA="""
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS hosts(id TEXT PRIMARY KEY,name TEXT NOT NULL,provider TEXT NOT NULL,address TEXT NOT NULL,port INTEGER NOT NULL,username TEXT NOT NULL DEFAULT '',created_at REAL NOT NULL,metadata TEXT NOT NULL DEFAULT '{}');
CREATE TABLE IF NOT EXISTS metrics(id INTEGER PRIMARY KEY,host_id TEXT NOT NULL,collected_at REAL NOT NULL,cpu REAL,memory REAL,storage REAL,details TEXT NOT NULL DEFAULT '{}',FOREIGN KEY(host_id) REFERENCES hosts(id) ON DELETE CASCADE);
CREATE INDEX IF NOT EXISTS metrics_host_time ON metrics(host_id,collected_at);
CREATE TABLE IF NOT EXISTS vms(host_id TEXT NOT NULL,vm_id TEXT NOT NULL,name TEXT NOT NULL,status TEXT NOT NULL,cpu REAL,memory REAL,updated_at REAL NOT NULL,PRIMARY KEY(host_id,vm_id),FOREIGN KEY(host_id) REFERENCES hosts(id) ON DELETE CASCADE);
CREATE TABLE IF NOT EXISTS alerts(id INTEGER PRIMARY KEY,host_id TEXT,severity TEXT NOT NULL,title TEXT NOT NULL,message TEXT NOT NULL,created_at REAL NOT NULL,acknowledged INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY,created_at REAL NOT NULL,actor TEXT NOT NULL,action TEXT NOT NULL,target TEXT NOT NULL,result TEXT NOT NULL,previous_hash TEXT NOT NULL,entry_hash TEXT NOT NULL);
"""
class Store:
    def __init__(self,path):
        Path(path).parent.mkdir(parents=True,exist_ok=True);self.lock=threading.RLock();self.db=sqlite3.connect(path,check_same_thread=False);self.db.row_factory=sqlite3.Row
        try:Path(path).chmod(0o600)
        except OSError:pass
        with self.db:self.db.executescript(SCHEMA)
        self.db.execute("PRAGMA journal_mode=WAL")
    def close(self):self.db.close()
    @staticmethod
    def _host_row(r):
        if not r:return None
        d=dict(r)
        try:d["metadata"]=json.loads(d.get("metadata") or "{}")
        except ValueError:d["metadata"]={}
        return d
    def hosts(self):
        with self.lock:return [self._host_row(r) for r in self.db.execute("SELECT * FROM hosts ORDER BY name").fetchall()]
    def host(self,hid):
        with self.lock:return self._host_row(self.db.execute("SELECT * FROM hosts WHERE id=?",(hid,)).fetchone())
    def add_host(self,h):
        with self.lock,self.db:self.db.execute("INSERT INTO hosts VALUES(?,?,?,?,?,?,?,?)",(h["id"],h["name"],h["provider"],h["address"],h["port"],h.get("username",""),time.time(),json.dumps(h.get("metadata",{}))))
        self.audit("local","host.register",h["id"],"success")
    def delete_host(self,hid):
        with self.lock,self.db:self.db.execute("DELETE FROM hosts WHERE id=?",(hid,))
        self.audit("local","host.remove",hid,"success")
    def add_metrics(self,hid,m):
        with self.lock,self.db:self.db.execute("INSERT INTO metrics(host_id,collected_at,cpu,memory,storage,details) VALUES(?,?,?,?,?,?)",(hid,time.time(),m.get("cpu"),m.get("memory"),m.get("storage"),json.dumps(m.get("details",{}))))
    def metrics(self,limit=100):
        with self.lock:return [dict(r) for r in self.db.execute("SELECT * FROM metrics ORDER BY collected_at DESC LIMIT ?",(min(int(limit),1000),)).fetchall()]
    def latest(self):
        with self.lock:return [dict(r) for r in self.db.execute("SELECT m.* FROM metrics m JOIN (SELECT host_id,MAX(collected_at) t FROM metrics GROUP BY host_id) x ON x.host_id=m.host_id AND x.t=m.collected_at").fetchall()]
    def replace_vms(self,hid,rows):
        with self.lock,self.db:
            self.db.execute("DELETE FROM vms WHERE host_id=?",(hid,))
            for v in rows:self.db.execute("INSERT OR REPLACE INTO vms VALUES(?,?,?,?,?,?,?)",(hid,str(v.get("id",v.get("vm_id",""))),str(v.get("name","VM")),str(v.get("status","unknown")),v.get("cpu"),v.get("memory"),time.time()))
    def vms(self):
        with self.lock:return [dict(r) for r in self.db.execute("SELECT * FROM vms ORDER BY name").fetchall()]
    def vms_for(self,hid):
        with self.lock:return [dict(r) for r in self.db.execute("SELECT * FROM vms WHERE host_id=? ORDER BY name",(hid,)).fetchall()]
    def add_alert(self,hid,severity,title,message):
        with self.lock,self.db:
            existing=self.db.execute("SELECT id FROM alerts WHERE host_id IS ? AND title=? AND acknowledged=0 ORDER BY created_at DESC LIMIT 1",(hid,title)).fetchone()
            if existing:
                self.db.execute("UPDATE alerts SET severity=?,message=? WHERE id=?",(severity,message,existing["id"]))
                return int(existing["id"])
            cursor=self.db.execute("INSERT INTO alerts(host_id,severity,title,message,created_at) VALUES(?,?,?,?,?)",(hid,severity,title,message,time.time()))
            return int(cursor.lastrowid)
    def alerts(self):
        with self.lock:return [dict(r) for r in self.db.execute("SELECT * FROM alerts ORDER BY created_at DESC LIMIT 200").fetchall()]
    def ack_alert(self,aid):
        with self.lock,self.db:self.db.execute("UPDATE alerts SET acknowledged=1 WHERE id=?",(aid,))
    def audit(self,actor,action,target,result):
        with self.lock:
            r=self.db.execute("SELECT entry_hash FROM audit ORDER BY id DESC LIMIT 1").fetchone();prev=r[0] if r else "0"*64;now=time.time()
            payload=f"{now:.6f}|{actor}|{action}|{target}|{result}|{prev}";digest=hashlib.sha256(payload.encode()).hexdigest()
            with self.db:self.db.execute("INSERT INTO audit(created_at,actor,action,target,result,previous_hash,entry_hash) VALUES(?,?,?,?,?,?,?)",(now,actor,action,target,result,prev,digest))
    def audit_events(self):
        with self.lock:return [dict(r) for r in self.db.execute("SELECT * FROM audit ORDER BY id DESC LIMIT 250").fetchall()]
    def verify_audit(self):
        with self.lock:rows=self.db.execute("SELECT * FROM audit ORDER BY id ASC").fetchall()
        prev="0"*64
        for r in rows:
            payload=f"{r['created_at']:.6f}|{r['actor']}|{r['action']}|{r['target']}|{r['result']}|{prev}"
            if r["previous_hash"]!=prev or hashlib.sha256(payload.encode()).hexdigest()!=r["entry_hash"]:return False
            prev=r["entry_hash"]
        return True
