# Architecture
The application is divided into provider adapters, transport, service orchestration, monitoring, SQLite persistence, and a loopback-only dashboard. Proxmox and vCenter use HTTPS APIs. Generic Linux hosts use AsyncSSH and a strict known_hosts file. The Windows Setup application is separate from the compiled application and downloads a signed platform bundle.
