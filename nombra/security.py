from __future__ import annotations
import secrets,hmac,time
class SessionManager:
    def __init__(self,ttl=28800): self.token=secrets.token_urlsafe(32); self.created=time.time(); self.ttl=ttl
    def valid(self,value):
        return isinstance(value,str) and time.time()-self.created<self.ttl and hmac.compare_digest(self.token,value)
def safe_host(value):
    value=str(value or "").strip()
    if not value or len(value)>253 or any(c in value for c in "/\\\r\n\t "): raise ValueError("Enter a hostname or IP address, not a URL or path")
    return value
def safe_name(value):
    value=str(value or "").strip()
    if not value or len(value)>80 or any(ord(c)<32 for c in value): raise ValueError("Invalid display name")
    return value
