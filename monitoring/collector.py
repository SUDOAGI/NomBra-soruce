from __future__ import annotations
import time
class MetricSampler:
    def __init__(self,service):self.service=service
    def sample_once(self):
        results=[]
        for host in self.service.store.hosts():
            try:results.append((host["id"],self.service.refresh_host(host["id"])))
            except Exception as exc:
                self.service.store.audit("monitor","metrics.collect",host["id"],"failed: "+str(exc)[:120])
        return results
