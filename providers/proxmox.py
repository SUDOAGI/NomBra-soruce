from providers.base import Provider,ProviderError
from transport.http import HTTPSClient
class ProxmoxProvider(Provider):
    def client(self,h,c):
        if not c.get("token_id") or not c.get("token_secret"): raise ProviderError("Proxmox API token ID and secret are required")
        return HTTPSClient(f"https://{h['address']}:{h['port']}",ca_file=c.get("ca_file"),headers={"Authorization":f"PVEAPIToken={c['token_id']}={c['token_secret']}"})
    def connect_test(self,h,c): return {"connected":True,"version":self.client(h,c).request("GET","/api2/json/version")}
    def collect(self,h,c):
        rows=self.client(h,c).request("GET","/api2/json/cluster/resources?type=node").get("data",[])
        if not rows: raise ProviderError("No Proxmox node returned; check API token permissions")
        n=rows[0]; mem=n.get("mem",0); maxmem=n.get("maxmem",0); disk=n.get("disk",0); maxdisk=n.get("maxdisk",0)
        return {"cpu":float(n.get("cpu",0))*100,"memory":mem/maxmem*100 if maxmem else None,"storage":disk/maxdisk*100 if maxdisk else None,"details":{"node":n.get("node"),"status":n.get("status")}}
    def list_vms(self,h,c):
        rows=self.client(h,c).request("GET","/api2/json/cluster/resources?type=vm").get("data",[])
        return [{"id":str(v["vmid"]),"name":v.get("name") or str(v["vmid"]),"status":v.get("status","unknown"),"cpu":float(v.get("cpu",0))*100,"memory":v.get("mem",0)/v.get("maxmem",1)*100 if v.get("maxmem") else None,"node":v.get("node"),"type":v.get("type")} for v in rows]
    def vm_action(self,h,c,vm_id,action):
        allowed={"start":"start","shutdown":"shutdown","reboot":"reboot","stop":"stop"}
        if action not in allowed: raise ProviderError("Unsupported Proxmox VM action")
        vm=next((v for v in self.list_vms(h,c) if v["id"]==str(vm_id)),None)
        if not vm: raise ProviderError("VM ID not found in this Proxmox inventory")
        return self.client(h,c).request("POST",f"/api2/json/nodes/{vm['node']}/{vm['type']}/{vm_id}/status/{allowed[action]}")
