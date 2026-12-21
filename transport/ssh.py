from __future__ import annotations
class SSHUnavailable(RuntimeError): pass
class AsyncSSHTransport:
    def __init__(self,known_hosts):
        try: import asyncssh
        except ImportError as e: raise SSHUnavailable("AsyncSSH missing; reinstall using NomBra Setup") from e
        self.asyncssh=asyncssh; self.known_hosts=known_hosts
    async def connect(self,host,port,username,client_keys=None,password=None):
        opts={"host":host,"port":port,"username":username,"known_hosts":self.known_hosts}
        if client_keys:opts["client_keys"]=client_keys
        if password:opts["password"]=password
        return await self.asyncssh.connect(**opts)
