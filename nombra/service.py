from __future__ import annotations
import uuid,time,concurrent.futures
from nombra.config import Config
from nombra.database import Store
from nombra.security import safe_host,safe_name
from nombra.credential_vault import CredentialVault
from providers.registry import get_provider
from version import VERSION
class NomBraService:
    def __init__(self,demo=False):
        self.config=Config();self.demo=demo;self.store=Store(self.config.home/("nombra-demo.db" if demo else "nombra.db"));self.credentials={}
        self.vault=CredentialVault(self.config.home/"credentials.vault")
        self.known_hosts=self.config.home/"known_hosts"
        if not self.known_hosts.exists():self.known_hosts.write_text("# Add independently verified SSH host keys here.\n",encoding="utf-8")
        self.pool=concurrent.futures.ThreadPoolExecutor(max_workers=max(1,min(64,int(self.config["worker_count"]))))
        if demo:self.seed_demo()
    def seed_demo(self):
        if self.store.hosts():return
        for x in [{"id":"demo-pve","name":"PVE-LAB-01","provider":"proxmox","address":"192.0.2.10","port":8006,"username":"monitor","metadata":{"demo":True}},{"id":"demo-linux","name":"LINUX-EDGE-01","provider":"linux_ssh","address":"192.0.2.20","port":22,"username":"ops","metadata":{"demo":True}}]:
            self.store.add_host(x);self.store.add_metrics(x["id"],{"cpu":27.1,"memory":54.3,"storage":42.0,"details":{"demo":True}})
        self.store.replace_vms("demo-pve",[{"id":"101","name":"web-01","status":"running","cpu":21,"memory":46},{"id":"102","name":"db-01","status":"running","cpu":43,"memory":72}])
        self.store.add_alert("demo-pve","warning","Storage trending high","Demo alert only — no live system is connected.")
    def register_host(self,b):
        if len(self.store.hosts())>=min(256,int(self.config["max_hosts"])):raise ValueError("Maximum of 256 hosts reached")
        provider=b.get("provider","")
        if provider not in ("proxmox","vcenter","linux_ssh"):raise ValueError("Unsupported provider")
        h={"id":uuid.uuid4().hex[:12],"name":safe_name(b.get("name")),"provider":provider,"address":safe_host(b.get("address")),"port":int(b.get("port") or {"proxmox":8006,"vcenter":443,"linux_ssh":22}[provider]),"username":str(b.get("username",""))[:128],"metadata":{}}
        if not 1<=h["port"]<=65535:raise ValueError("Invalid port")
        initial_credentials={k:v for k,v in b.items() if k in {"token_id","token_secret","password","client_key","known_hosts","ca_file","username"} and v}
        if self.vault.is_initialized() and not self.vault.is_unlocked and initial_credentials:raise ValueError("Unlock the credential vault before adding credentials")
        self.store.add_host(h);self.credentials[h["id"]]=initial_credentials
        if self.vault.is_unlocked:self.vault.set(h["id"],initial_credentials)
        return h
    def set_credentials(self,hid,b):
        if not self.store.host(hid):raise ValueError("Host not found")
        if self.vault.is_initialized() and not self.vault.is_unlocked:raise ValueError("Unlock the credential vault before entering credentials")
        allowed={"token_id","token_secret","password","client_key","known_hosts","ca_file","username"}
        self.credentials.setdefault(hid,{}).update({k:v for k,v in b.items() if k in allowed and v})
        if self.vault.is_unlocked:
            merged=self.vault.get(hid);merged.update(self.credentials[hid]);self.vault.set(hid,merged)
    def _credentials_for(self,hid):
        if self.vault.is_initialized() and not self.vault.is_unlocked:raise ValueError("Credential vault is locked")
        stored=self.vault.get(hid) if self.vault.is_unlocked else {}
        stored.update(self.credentials.get(hid,{}))
        return stored
    def connect_host(self,hid):
        h=self.store.host(hid)
        if not h:raise ValueError("Host not found")
        if h.get("metadata",{}).get("demo"):return {"connected":True,"demo":True}
        c=self._credentials_for(hid)
        if h["provider"]=="linux_ssh":c.setdefault("known_hosts",str(self.known_hosts))
        return get_provider(h["provider"]).connect_test(h,c)
    def refresh_host(self,hid):
        h=self.store.host(hid)
        if not h:raise ValueError("Host not found")
        if h.get("metadata",{}).get("demo"):
            m={"cpu":27.1,"memory":54.3,"storage":42.0,"details":{"demo":True}}
            v=[{"id":x["vm_id"],"name":x["name"],"status":x["status"],"cpu":x["cpu"],"memory":x["memory"]} for x in self.store.vms_for(hid)]
        else:
            c=dict(self.credentials.get(hid,{}))
            if h["provider"]=="linux_ssh":c.setdefault("known_hosts",str(self.known_hosts))
            p=get_provider(h["provider"]);m=p.collect(h,c);v=p.list_vms(h,c)
        self.store.add_metrics(hid,m);self.store.replace_vms(hid,v)
        for field,label in (("cpu","CPU"),("memory","memory"),("storage","storage")):
            if isinstance(m.get(field),(int,float)) and m[field]>=90:self.store.add_alert(hid,"warning",f"{label} usage high",f"{label} usage is {m[field]:.1f}% on {h['name']}.")
        self.store.audit("local","host.refresh",hid,"success");return {"metrics":m,"vms":v}
    def refresh_all(self):
        jobs=[self.pool.submit(self._refresh_safe,h["id"]) for h in self.store.hosts()]
        return len(jobs)
    def _refresh_safe(self,hid):
        try:self.refresh_host(hid)
        except Exception as e:self.store.audit("system","host.refresh",hid,"failed: "+str(e)[:120])
    def overview(self):
        hosts=self.store.hosts();metrics=self.store.latest();now=time.time()
        for m in metrics:m["is_online"]=now-m["collected_at"]<max(90,int(self.config["monitor_interval_seconds"])*3)
        latest={m["host_id"]:m for m in metrics};cpu=[m["cpu"] for m in metrics if m["is_online"] and m.get("cpu") is not None];mem=[m["memory"] for m in metrics if m["is_online"] and m.get("memory") is not None];vms=self.store.vms();alerts=self.store.alerts()
        online=sum(bool(latest.get(h["id"],{}).get("is_online")) for h in hosts)
        return {"total_hosts":len(hosts),"online_hosts":online,"offline_hosts":len(hosts)-online,"running_vms":sum(v["status"].lower() in ("running","powered_on","on") for v in vms),"avg_cpu":round(sum(cpu)/len(cpu),1) if cpu else None,"avg_memory":round(sum(mem)/len(mem),1) if mem else None,"active_alerts":sum(not a["acknowledged"] for a in alerts),"hosts":hosts,"latest_metrics":metrics}
    def close(self):self.pool.shutdown(wait=False,cancel_futures=True);self.credentials.clear();self.vault.lock();self.store.close()
