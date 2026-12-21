# Provider support
- Proxmox VE: HTTPS API version probe, node metrics, VM inventory, and start/shutdown/reboot/stop requests.
- VMware vCenter: API session and VM inventory/action adapter; detailed host performance counters are not implemented.
- Linux SSH: host metrics, process listing and journal retrieval, subject to verified SSH host keys and remote account permissions.
Provider capabilities differ by version and permission model. Unsupported features should be reported rather than simulated.
