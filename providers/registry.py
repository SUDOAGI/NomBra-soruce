from providers.proxmox import ProxmoxProvider
from providers.vcenter import VCenterProvider
from providers.linux_ssh import LinuxSSHProvider
PROVIDERS={"proxmox":ProxmoxProvider(),"vcenter":VCenterProvider(),"linux_ssh":LinuxSSHProvider()}
def get_provider(name):
    try:return PROVIDERS[name]
    except KeyError:raise ValueError(f"Unsupported provider: {name}")
