from providers.base import ProviderError
SUPPORTED={"proxmox":{"start","shutdown","reboot","stop"},"vcenter":{"start","stop","suspend"}}
def validate(provider,action,vm_id,confirmation):
    if action not in SUPPORTED.get(provider,set()):raise ProviderError("Unsupported VM action for this provider")
    if not vm_id or str(vm_id)!=str(confirmation):raise ProviderError("Type the exact VM ID to confirm")
