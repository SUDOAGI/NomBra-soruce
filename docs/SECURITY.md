# Security design

Keep the dashboard on 127.0.0.1 unless a separately reviewed remote deployment mode is configured. API routes require a random session token. TLS certificate verification and SSH known_hosts verification must remain enabled.

## Credential storage in V5.1

The optional local credential vault derives a 256-bit encryption key from a user-supplied passphrase with Scrypt (random 16-byte salt, n=2^15, r=8, p=1) and encrypts the credential record with Fernet authenticated encryption. The passphrase is never written to disk. The vault file is written atomically and the app requests owner-only filesystem permissions where supported. The vault starts locked after each application restart and must be explicitly unlocked to use saved credentials.

There is no passphrase recovery or reset mechanism. Losing the passphrase means credentials in the vault cannot be recovered; maintain separately protected recovery credentials. The vault protects data at rest, not data in process memory while unlocked, and Python cannot guarantee memory zeroisation. A compromised endpoint or malware running as the same user may access credentials while the vault is unlocked. On Windows, validate the actual file ACLs in the deployment environment rather than relying on POSIX chmod semantics.

## Other safeguards and limitations

The dashboard binds to loopback by default and uses a random session token. External Python plugins remain disabled pending signed plugin installation and sandboxing. Destructive VM/process actions require confirmation and are audited. Credentials that have not yet been saved into the vault remain process-memory-only. This is an early preview, not a production security certification.
