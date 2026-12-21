from abc import ABC,abstractmethod
class ProviderError(RuntimeError): pass
class Provider(ABC):
    @abstractmethod
    def connect_test(self,host,credentials): ...
    @abstractmethod
    def collect(self,host,credentials): ...
    def list_vms(self,host,credentials): return []
    def vm_action(self,host,credentials,vm_id,action): raise ProviderError("VM actions are not supported by this provider")
