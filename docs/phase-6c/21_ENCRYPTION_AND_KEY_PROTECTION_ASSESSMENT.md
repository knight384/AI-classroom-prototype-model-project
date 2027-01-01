# 21 Encryption And Key Protection Assessment

| Boundary | Evidence and limitation | Required before release |
|---|---|---|
| Web and identity | Existing gateway and verifier constrain identity. Local HTTP fixtures do not attest public HTTPS | Validate TLS termination, trusted proxy headers, secure cookies and upstream certificate checks |
| Business DB and checkpoints | Configured DSNs, loopback synthetic tests. Private access does not establish encrypted transport | Require verified server identity on remote transport, network restrictions and separate credentials |
| Local SQLite, WAL and originals | Business engine hides SQL parameters. Owner checks do not encrypt pages | Restrict ACLs and scratch, verify volume encryption and device disposal |
| Backups and exports | Earlier drill evidence bounded to its artifacts. No full account bundle service | Verify encryption, restore access, expiry and revocation under independent operators |
| Keys and diagnostics | Synthetic ES256 signing, no production secret required. Pattern scans are limited | Separate provider verification, session, DB, backup and export keys. Audit access and rotation, redact headers, bodies and DSNs |

No custom cryptography, managed key changes or credential rotation. Obtain owner approval before new infrastructure. Require evidence for live provider retention and privileged access independently.
