from __future__ import annotations
import json,threading,urllib.parse
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
from nombra.security import SessionManager
from providers.registry import get_provider
from version import VERSION
STATIC=Path(__file__).parent/"static"
class DashboardServer:
    def __init__(self,service,port=8765):
        self.service=service;self.session=SessionManager();owner=self
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def reply(self,status,data,ctype="application/json"):
                raw=data if isinstance(data,bytes) else json.dumps(data).encode()
                self.send_response(status);self.send_header("Content-Type",ctype);self.send_header("Content-Length",str(len(raw)));self.send_header("X-Content-Type-Options","nosniff");self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(raw)
            def body(self):
                size=int(self.headers.get("Content-Length","0"))
                if size>65536:raise ValueError("Request too large")
                return json.loads(self.rfile.read(size) or b"{}")
            def auth(self):
                if not self.client_address[0] in ("127.0.0.1","::1"):return False
                return owner.session.valid(self.headers.get("Authorization","").removeprefix("Bearer ").strip())
            def do_GET(self):
                path=urllib.parse.urlsplit(self.path).path
                if path=="/" or path.startswith("/static/"):
                    if path=="/":file=STATIC/"index.html"
                    else:
                        rel=path[len("/static/"):];file=(STATIC/rel).resolve()
                        if STATIC.resolve() not in file.parents:return self.reply(404,{"error":"Not found"})
                    if not file.is_file():return self.reply(404,{"error":"Not found"})
                    typ="text/html; charset=utf-8" if file.suffix==".html" else "text/css" if file.suffix==".css" else "application/javascript" if file.suffix==".js" else "image/svg+xml"
                    return self.reply(200,file.read_bytes(),typ)
                if not self.auth():return self.reply(401,{"error":"Session authentication required"})
                try:
                    if path=="/api/vault/status":return self.reply(200,{"initialized":owner.service.vault.is_initialized(),"unlocked":owner.service.vault.is_unlocked})
                    if path=="/api/health":return self.reply(200,{"ok":True,"version":VERSION})
                    if path=="/api/overview":return self.reply(200,owner.service.overview())
                    if path=="/api/hosts":return self.reply(200,owner.service.store.hosts())
                    if path=="/api/vms":return self.reply(200,owner.service.store.vms())
                    if path=="/api/alerts":return self.reply(200,owner.service.store.alerts())
                    if path=="/api/metrics":return self.reply(200,owner.service.store.metrics())
                    if path=="/api/audit":return self.reply(200,{"verified":owner.service.store.verify_audit(),"events":owner.service.store.audit_events()})
                    if path=="/api/diagnostics":return self.reply(200,{"version":VERSION,"python":__import__("sys").version.split()[0],"platform":__import__("platform").platform(),"data_home":str(owner.service.config.home),"hosts_registered":len(owner.service.store.hosts()),"demo_mode":owner.service.demo,"optional_dependencies":{m:__import__(m).__version__ if hasattr(__import__(m),"__version__") else "available" for m in ("asyncssh","psutil") if __import__("importlib").util.find_spec(m)}})
                    if path.startswith("/api/processes/"):
                        hid=path.rsplit("/",1)[-1];h=owner.service.store.host(hid)
                        if not h or h["provider"]!="linux_ssh":return self.reply(400,{"error":"Linux SSH host required"})
                        c=owner.service._credentials_for(hid);c.setdefault("known_hosts",str(owner.service.known_hosts))
                        return self.reply(200,get_provider("linux_ssh").list_processes(h,c))
                    if path.startswith("/api/logs/"):
                        hid=path.rsplit("/",1)[-1];h=owner.service.store.host(hid)
                        if not h or h["provider"]!="linux_ssh":return self.reply(400,{"error":"Linux SSH host required"})
                        c=dict(owner.service.credentials.get(hid,{}));c.setdefault("known_hosts",str(owner.service.known_hosts))
                        return self.reply(200,{"text":get_provider("linux_ssh").logs(h,c)})
                    return self.reply(404,{"error":"Not found"})
                except Exception as e:return self.reply(400,{"error":str(e)})
            def do_POST(self):
                if not self.auth():return self.reply(401,{"error":"Session authentication required"})
                try:
                    path=urllib.parse.urlsplit(self.path).path;body=self.body()
                    if path=="/api/vault/initialize":
                        owner.service.vault.initialize(body.get("passphrase",""))
                        for hid,credentials in owner.service.credentials.items():owner.service.vault.set(hid,credentials)
                        owner.service.store.audit("local","vault.initialize","credential-vault","success");return self.reply(200,{"initialized":True,"unlocked":True})
                    if path=="/api/vault/unlock":
                        owner.service.vault.unlock(body.get("passphrase",""))
                        for hid,credentials in owner.service.credentials.items():
                            merged=owner.service.vault.get(hid);merged.update(credentials);owner.service.vault.set(hid,merged)
                        owner.service.store.audit("local","vault.unlock","credential-vault","success");return self.reply(200,{"unlocked":True})
                    if path=="/api/vault/lock":
                        owner.service.credentials.clear();owner.service.vault.lock();owner.service.store.audit("local","vault.lock","credential-vault","success");return self.reply(200,{"unlocked":False})
                    if path=="/api/hosts":return self.reply(201,owner.service.register_host(body))
                    if path=="/api/refresh-all":return self.reply(200,{"scheduled":owner.service.refresh_all()})
                    if path.startswith("/api/hosts/") and path.endswith("/connect"):
                        hid=path.split("/")[-2];owner.service.set_credentials(hid,body);return self.reply(200,owner.service.connect_host(hid))
                    if path.startswith("/api/hosts/") and path.endswith("/refresh"):
                        hid=path.split("/")[-2];return self.reply(200,owner.service.refresh_host(hid))
                    if path.startswith("/api/hosts/") and path.endswith("/remove"):
                        hid=path.split("/")[-2]
                        if owner.service.vault.is_initialized() and not owner.service.vault.is_unlocked:raise ValueError("Unlock the credential vault before removing a host")
                        owner.service.credentials.pop(hid,None)
                        if owner.service.vault.is_unlocked:owner.service.vault.delete(hid)
                        owner.service.store.delete_host(hid);return self.reply(200,{"removed":True})
                    if path.startswith("/api/alerts/") and path.endswith("/acknowledge"):
                        owner.service.store.ack_alert(int(path.split("/")[-2]));return self.reply(200,{"acknowledged":True})
                    if path.startswith("/api/vms/") and path.endswith("/action"):
                        from vm_manager.policy import validate
                        hid=body.get("host_id");vmid=body.get("vm_id");action=body.get("action");h=owner.service.store.host(hid)
                        if not h:raise ValueError("Host not found")
                        validate(h["provider"],action,str(vmid),body.get("confirmation"))
                        c=owner.service._credentials_for(hid)
                        result=get_provider(h["provider"]).vm_action(h,c,str(vmid),action);owner.service.store.audit("local","vm."+action,f"{hid}/{vmid}","requested")
                        return self.reply(200,{"result":result})
                    if path.startswith("/api/processes/") and path.endswith("/terminate"):
                        hid=path.split("/")[-2];pid=int(body["pid"])
                        if str(pid)!=str(body.get("confirmation")) or pid<2:raise ValueError("Exact PID confirmation required")
                        h=owner.service.store.host(hid);c=dict(owner.service.credentials.get(hid,{}));c.setdefault("known_hosts",str(owner.service.known_hosts))
                        result=get_provider("linux_ssh").terminate(h,c,pid)
                        owner.service.store.audit("local","process.terminate",f"{hid}/{pid}","requested");return self.reply(200,{"result":result})
                    return self.reply(404,{"error":"Not found"})
                except Exception as e:return self.reply(400,{"error":str(e)})
        self.httpd=ThreadingHTTPServer((service.config["dashboard_host"],int(port)),Handler);self.httpd.daemon_threads=True;self.token=self.session.token;self.thread=threading.Thread(target=self.httpd.serve_forever,daemon=True)
    def start(self):self.thread.start()
    def close(self):self.httpd.shutdown();self.httpd.server_close()
