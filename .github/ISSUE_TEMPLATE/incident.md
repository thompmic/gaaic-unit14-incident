---
name: Incident
about: Declare an incident. Opening this issue starts the timeline at minute zero.
title: "[SEV-?] <one line: what is wrong>"
labels: incident
---

## Declaration

- **Declared at (UTC):** <!-- minute zero. This timestamp is the clock everything else is measured against -->
- **Declared by:**
- **Severity:** SEV-1 / SEV-2 / SEV-3
  - *SEV-1* confirmed compromise - wake people now, 30-minute updates
  - *SEV-2* suspected compromise or material degradation - business hours, 2-hour updates
  - *SEV-3* contained, no confirmed exposure - next working day

## Roles — command is a role, not a rank

| Role | Who |
|---|---|
| **Incident Commander** | |
| **Comms** | |
| **Operations** | |
| **Scribe** | |

## The preserve-first rule

> **Nothing is remediated until state and logs are preserved.**
>
> No restart, no redeploy, no rebuild, no deletion of a compromised host or container, and
> no credential rotation that destroys an audit trail, until snapshots and logs are copied
> out and hashed. "How far did it go?" stops being answerable the moment the evidence is
> gone, and it is never asked at a convenient time.

- [ ] Preserve gate passed — state and logs copied out and hashed
- [ ] Hashes recorded in `evidence/SHA256SUMS`
- [ ] Only then: eradication and recovery

## Running timeline

| Time (UTC) | Who | What |
|---|---|---|
| | | Incident declared |
