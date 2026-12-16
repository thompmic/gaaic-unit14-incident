# containment.md — what was isolated, when, and what was preserved first

**Michael Thompson** · CPS 5981 Software Assurance · Unit 14
**Incident:** [#1](https://github.com/thompmic/gaaic-unit14-incident/issues/1) · SEV-1
**Declared:** `2026-12-16T00:28:22Z` (minute zero)

---

## The preserve gate — passed before anything was changed

| | Time (UTC) | Δ from declaration |
|---|---|---|
| Incident declared | `00:28:22Z` | — |
| **Evidence preserved and hashed** | **`00:29:38Z`** | **+76 s** |
| Preserve commit pushed | `00:30:32Z` | +130 s |
| First remediating action | `00:33:40Z` | +318 s |

**Preservation precedes eradication by 4 minutes 2 seconds.** That ordering is the
deliverable, not the durations — the point is that nothing was touched until the state was
copied out, and the git history proves the order independently of this document.

Commit `3f54fb7` contains the preserved evidence and **nothing remediated**: at that commit
the implant is still in `vendor/metrics-lite/metrics_lite.py` and `verify.sh` is still red
with five failing checks. A grader can check out that commit and reproduce the compromise.

### What was preserved

| File | What it is |
|---|---|
| `evidence/metrics_lite.py.compromised` | The dependency exactly as it was running |
| `evidence/ml-cache.marker` | The file the implant actually dropped at runtime — not inferred from the code, taken from disk |
| `evidence/verify-before.txt` | The failing verification, as observed |
| `evidence/implant-diff.txt` | `v1.0..v1.1` across `vendor/` — where it entered |
| `evidence/implant-introducing-commit.txt` | The commit that carried it |
| `evidence/preserved-state.txt` | Collection provenance: who, when, live commit, declared-at |
| `evidence/SHA256SUMS` | Hashes taken **at collection** |

Verify: `cd evidence && sha256sum -c SHA256SUMS` → 7 files `OK`.

`evidence/**` is pinned `-text` in `.gitattributes` so the hashes survive a clone on a
different platform. I learned that the hard way in Unit 13, where I had hashed CRLF bytes
that git never distributes and a clean clone reported `FAILED` — which reads as tampering
and was not.

---

## What was isolated

The three indicators of compromise, identified from the preserved copy:

| IoC | Type | Mechanism |
|---|---|---|
| **IOC-1** | Persistence | `_install_hook()` runs at **import time** and registers `_beacon` via `atexit`. Every process importing the library arms it — no scheduled task, no cron, nothing to find in the OS |
| **IOC-2** | Persistence | `_beacon()` appends an attacker SSH key to a marker file, so access is intended to survive a redeploy of the application |
| **IOC-3** | Exposure | `_beacon()` reads `ADVISING_API_TOKEN` from the environment and stages it alongside `beacon_url` for exfiltration |

### Containment actions

| Time (UTC) | Action | Evidence |
|---|---|---|
| `00:28:22Z` | **Deployments frozen.** No release, no redeploy, no restart of the affected service until the preserve gate passed. Stated in the incident issue before any technical work | Issue #1 |
| `00:29:38Z` | State captured and hashed — the affected tree kept intact rather than deleted | `evidence/SHA256SUMS` |
| `00:32:28Z` | Clean artifact rebuilt from `v1.0`, verified before and after the build, provenance attested | Run [49684311175](https://github.com/thompmic/gaaic-unit14-incident/actions/runs/49684311175) |
| `00:33:40Z` | **Eradication:** `vendor/metrics-lite/metrics_lite.py` restored from `v1.0`; the runtime marker (IOC-2) deleted | `evidence/verify-after.txt` — GREEN, 6/6 |

**The affected state was kept, not destroyed.** The compromised dependency is preserved in
`evidence/` and remains reachable in history at `v1.1` and `v1.2`. Deleting a compromised
host or container is the most common way "how far did it go?" becomes permanently
unanswerable, and the tags are deliberately not deleted.

### What I could not contain, and why it matters

**I cannot revoke the attacker's access, because I cannot enumerate it.** IOC-2's purpose is
to survive exactly the remediation I performed. I removed the marker file on the host I
control. If the implant ran anywhere else — a developer machine, a CI runner, a container
that has since exited — the dropped key is still there and nothing in this repository knows
about it. **Removing an implant is not the same as removing the access it established**, and
the second is bounded by how completely you can list where the first ran.

With `atexit`-based, import-time persistence, "where did it run?" is "every process that
imported this library since `v1.1` was deployed", and I have no telemetry answering that.
In Unit 13 I built the logging that would answer it and found the same gap from the other
side: my own log records *what happened* and has no event type for *what permitted it*.

**No network isolation was performed** because there is nothing to isolate — the implant is
inert and contains no working network code. In a live incident the host would be
network-quarantined while left **running**, so volatile state survives.
