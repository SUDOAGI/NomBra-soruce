from providers.base import Provider,ProviderError
from transport.http import HTTPSClient
import base64
class VCenterProvider(Provider):
    def client(self,h,c,authenticate=True):
        headers={}
        if authenticate:
            raw=base64.b64encode((c.get("username","")+":"+c.get("password","")).encode()).decode()
            headers["Authorization"]="Basic "+raw
        client=HTTPSClient(f"https://{h['address']}:{h['port']}",ca_file=c.get("ca_file"),headers=headers)
        if authenticate:
            token=client.request("POST","/api/session")
            client.headers.pop("Authorization",None)
            client.headers["vmware-api-session-id"]=str(token).strip('"')
        return client
    def connect_test(self,h,c):
        client=self.client(h,c);return {"connected":True,"version":client.request("GET","/api/appliance/system/version")}
    def collect(self,h,c):return {"cpu":None,"memory":None,"storage":None,"details":{"provider":"vCenter","note":"Detailed host performance counters are not yet implemented"}}
    def list_vms(self,h,c):
        return [{"id":v["vm"],"name":v.get("name",v["vm"]),"status":v.get("power_state","unknown").lower(),"cpu":None,"memory":None} for v in self.client(h,c).request("GET","/api/vcenter/vm")]
    def vm_action(self,h,c,vm_id,action):
        route={"start":"power/start","stop":"power/stop","suspend":"power/suspend"}
        if action not in route:raise ProviderError("Only start, stop and suspend are supported by this adapter")
        if not any(str(v["id"])==str(vm_id) for v in self.list_vms(h,c)):raise ProviderError("VM not found")
        return self.client(h,c).request("POST",f"/api/vcenter/vm/{vm_id}/{route[action]}")
