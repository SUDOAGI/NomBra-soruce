from __future__ import annotations
import json,ssl,urllib.request,urllib.error
from urllib.parse import urlsplit
class APIError(RuntimeError): pass
class SameOriginRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        a,b=urlsplit(req.full_url),urlsplit(newurl)
        if a.scheme!="https" or b.scheme!="https" or a.hostname!=b.hostname or (a.port or 443)!=(b.port or 443):
            raise urllib.error.HTTPError(req.full_url,code,"Cross-origin or insecure redirect rejected",headers,fp)
        return super().redirect_request(req,fp,code,msg,headers,newurl)
class HTTPSClient:
    def __init__(self,base_url,headers=None,ca_file=None,timeout=12):
        u=urlsplit(base_url)
        if u.scheme!="https" or not u.hostname: raise ValueError("HTTPS URL required")
        self.base=base_url.rstrip("/"); self.timeout=timeout; self.headers={"Accept":"application/json","User-Agent":"NomBra-Infinity/5"}
        if headers:self.headers.update(headers)
        self.opener=urllib.request.build_opener(urllib.request.HTTPSHandler(context=ssl.create_default_context(cafile=ca_file)),SameOriginRedirect())
    def request(self,method,path,payload=None):
        data=None if payload is None else json.dumps(payload).encode()
        headers=dict(self.headers)
        if data is not None: headers["Content-Type"]="application/json"
        req=urllib.request.Request(self.base+"/"+path.lstrip("/"),data=data,headers=headers,method=method)
        try:
            with self.opener.open(req,timeout=self.timeout) as res:
                raw=res.read(5*1024*1024+1)
                if len(raw)>5*1024*1024: raise APIError("API response exceeded size limit")
                if not raw:return {}
                try:return json.loads(raw)
                except ValueError:return raw.decode("utf-8","replace")
        except urllib.error.HTTPError as e: raise APIError(f"HTTP {e.code}: {e.read(1024).decode('utf-8','replace')}") from e
        except (urllib.error.URLError,TimeoutError,ssl.SSLError) as e: raise APIError(str(e)) from e
