"""Encrypted, passphrase-unlocked credential storage for NomBra.

The passphrase is never stored. A Scrypt-derived key encrypts an authenticated
Fernet payload; writes are atomic and private to the local user where supported.
"""
from __future__ import annotations
import base64, binascii, json, os, tempfile, threading
from pathlib import Path
from typing import Any
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
_ALLOWED_FIELDS={"token_id","token_secret","password","client_key","known_hosts","ca_file","username"}
_MAX_FILE_BYTES=1_048_576
_MAX_SECRET_CHARS=32_768
class VaultLockedError(RuntimeError):
    """Raised when credentials are requested while the vault is locked."""
class CredentialVault:
    VERSION=1
    def __init__(self,path:str|Path):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        try:self.path.parent.chmod(0o700)
        except OSError:pass
        self._lock=threading.RLock();self._fernet=None;self._salt=None;self._records=None
    def is_initialized(self):return self.path.is_file()
    @property
    def is_unlocked(self):return self._fernet is not None and self._records is not None
    @staticmethod
    def _validate_passphrase(passphrase:str)->bytes:
        if not isinstance(passphrase,str) or len(passphrase)<12:raise ValueError("Use a vault passphrase of at least 12 characters")
        if len(passphrase)>1024:raise ValueError("Vault passphrase is too long")
        return passphrase.encode("utf-8")
    @staticmethod
    def _derive_key(passphrase:bytes,salt:bytes)->bytes:
        kdf=Scrypt(salt=salt,length=32,n=2**15,r=8,p=1)
        return base64.urlsafe_b64encode(kdf.derive(passphrase))
    @staticmethod
    def _clean_credentials(credentials:dict[str,Any])->dict[str,str]:
        if not isinstance(credentials,dict):raise ValueError("Credentials must be an object")
        clean={}
        for name,value in credentials.items():
            if name not in _ALLOWED_FIELDS:raise ValueError(f"Unsupported credential field: {name!r}")
            if value is None or value=="":continue
            if not isinstance(value,str):raise ValueError(f"Credential field {name!r} must be text")
            if len(value)>_MAX_SECRET_CHARS:raise ValueError(f"Credential field {name!r} is too long")
            clean[name]=value
        return clean
    def initialize(self,passphrase:str)->None:
        raw=self._validate_passphrase(passphrase)
        with self._lock:
            if self.is_initialized():raise ValueError("Credential vault already exists; unlock it instead")
            salt=os.urandom(16);fernet=Fernet(self._derive_key(raw,salt));records={}
            self._write(salt,fernet,records);self._fernet,self._salt,self._records=fernet,salt,records
    def unlock(self,passphrase:str)->None:
        raw=self._validate_passphrase(passphrase)
        with self._lock:
            if not self.is_initialized():raise ValueError("Credential vault has not been initialized")
            if self.path.stat().st_size>_MAX_FILE_BYTES:raise ValueError("Credential vault file is unexpectedly large")
            try:
                envelope=json.loads(self.path.read_text(encoding="utf-8"))
                if not isinstance(envelope,dict) or envelope.get("version")!=self.VERSION or envelope.get("kdf")!="scrypt":raise ValueError("Unsupported credential vault format")
                salt=base64.b64decode(envelope["salt"],validate=True)
                if len(salt)!=16:raise ValueError("Invalid vault salt")
                fernet=Fernet(self._derive_key(raw,salt));plain=fernet.decrypt(envelope["ciphertext"].encode("ascii"));records=json.loads(plain.decode("utf-8"))
                if not isinstance(records,dict) or len(records)>256:raise ValueError("Invalid credential vault contents")
                clean={}
                for host_id,credentials in records.items():
                    if not isinstance(host_id,str) or not host_id or len(host_id)>128:raise ValueError("Invalid host identifier in vault")
                    clean[host_id]=self._clean_credentials(credentials)
            except InvalidToken as exc:raise ValueError("Incorrect passphrase or damaged credential vault") from exc
            except (KeyError,TypeError,UnicodeError,json.JSONDecodeError,binascii.Error,AttributeError) as exc:raise ValueError("Credential vault is damaged or has an invalid format") from exc
            self._fernet,self._salt,self._records=fernet,salt,clean
    def lock(self)->None:
        with self._lock:self._records=None;self._fernet=None;self._salt=None
    def _require_unlocked(self):
        if not self.is_unlocked:raise VaultLockedError("Unlock the credential vault first")
    def get(self,host_id:str)->dict[str,str]:
        with self._lock:self._require_unlocked();return dict(self._records.get(str(host_id),{}))
    def set(self,host_id:str,credentials:dict[str,Any])->None:
        host_id=str(host_id)
        if not host_id or len(host_id)>128:raise ValueError("Invalid host identifier")
        clean=self._clean_credentials(credentials)
        with self._lock:
            self._require_unlocked();updated=dict(self._records);updated[host_id]=clean
            if len(updated)>256:raise ValueError("Credential vault host limit reached")
            self._write_from_key(updated);self._records=updated
    def delete(self,host_id:str)->None:
        with self._lock:
            self._require_unlocked()
            if str(host_id) not in self._records:return
            updated=dict(self._records);updated.pop(str(host_id),None);self._write_from_key(updated);self._records=updated
    def _write_from_key(self,records):self._write(self._salt,self._fernet,records)
    def _write(self,salt,fernet,records):
        encrypted=fernet.encrypt(json.dumps(records,separators=(",",":"),sort_keys=True).encode("utf-8"))
        envelope={"version":self.VERSION,"kdf":"scrypt","salt":base64.b64encode(salt).decode("ascii"),"ciphertext":encrypted.decode("ascii")}
        raw=(json.dumps(envelope,separators=(",",":"))+"\n").encode("utf-8")
        fd,tmp=tempfile.mkstemp(prefix=self.path.name+".",suffix=".tmp",dir=self.path.parent)
        try:
            try:os.fchmod(fd,0o600)
            except (AttributeError,OSError):pass
            with os.fdopen(fd,"wb") as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
            os.replace(tmp,self.path)
            try:self.path.chmod(0o600)
            except OSError:pass
        finally:
            try:os.unlink(tmp)
            except FileNotFoundError:pass
