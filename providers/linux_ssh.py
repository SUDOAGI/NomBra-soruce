from providers.base import Provider,ProviderError
import asyncio
class LinuxSSHProvider(Provider):
    def run(self,h,c,commands):
        try: import asyncssh
        except ImportError as e: raise ProviderError("AsyncSSH not installed; run NomBra Setup") from e
        known_hosts=c.get("known_hosts")
        if not known_hosts: raise ProviderError("A verified known_hosts file is required")
        async def task():
            kw={"host":h["address"],"port":h["port"],"username":c.get("username") or h.get("username"),"known_hosts":known_hosts,"login_timeout":12}
            if c.get("client_key"):kw["client_keys"]=[c["client_key"]]
            if c.get("password"):kw["password"]=c["password"]
            async with asyncssh.connect(**kw) as conn:
                out={}
                for k,cmd in commands.items():
                    r=await conn.run(cmd,check=True,timeout=20); out[k]=r.stdout
                return out
        return asyncio.run(task())
    def connect_test(self,h,c):
        o=self.run(h,c,{"probe":"printf NOMBRACONNECTED"})["probe"]
        if "NOMBRACONNECTED" not in o: raise ProviderError("SSH probe failed")
        return {"connected":True}
    def collect(self,h,c):
        o=self.run(h,c,{"mem":"awk '/MemTotal:|MemAvailable:/ {print $2}' /proc/meminfo","disk":"df -Pk / | awk 'NR==2 {print $2,$3}'","cpu":"awk '/^cpu / {print $2,$3,$4,$5,$6,$7,$8}' /proc/stat; sleep 0.3; awk '/^cpu / {print $2,$3,$4,$5,$6,$7,$8}' /proc/stat"})
        vals=[int(x) for x in o["mem"].split() if x.isdigit()]; total,avail=(vals+[0,0])[:2]
        d=[int(x) for x in o["disk"].split() if x.isdigit()]
        cpu=None
        try:
            a,b=([int(x) for x in line.split()] for line in o["cpu"].splitlines() if line.strip())
            idle_a=a[3]+a[4]; idle_b=b[3]+b[4]; dt=sum(b)-sum(a)
            if dt>0:cpu=max(0,min(100,(dt-(idle_b-idle_a))/dt*100))
        except Exception:pass
        return {"cpu":cpu,"memory":(total-avail)/total*100 if total else None,"storage":d[1]/d[0]*100 if len(d)>1 and d[0] else None,"details":{"mem_total_kb":total,"mem_available_kb":avail}}
    def list_processes(self,h,c):
        raw=self.run(h,c,{"ps":"ps -eo pid,ppid,user,pcpu,pmem,stat,comm --sort=-pcpu | head -n 51"})["ps"]
        out=[]
        for line in raw.splitlines()[1:]:
            p=line.split(None,6)
            if len(p)==7:out.append({"pid":int(p[0]),"ppid":int(p[1]),"user":p[2],"cpu":float(p[3]),"memory":float(p[4]),"status":p[5],"name":p[6]})
        return out
    def logs(self,h,c,lines=100):
        lines=max(1,min(int(lines),300))
        return self.run(h,c,{"logs":f"journalctl -n {lines} --no-pager -o short-iso 2>/dev/null || true"})["logs"]
    def terminate(self,h,c,pid,force=False):
        pid=int(pid)
        if pid<2:raise ProviderError("Invalid PID")
        sig="KILL" if force else "TERM"
        return self.run(h,c,{"kill":f"kill -{sig} {pid} 2>/dev/null && echo requested || echo denied"})["kill"]
