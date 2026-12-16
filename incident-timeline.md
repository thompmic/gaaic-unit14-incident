# incident-timeline.md

**Michael Thompson** · CPS 5981 Software Assurance · Unit 14
**Incident:** [#1](https://github.com/thompmic/gaaic-unit14-incident/issues/1) · **SEV-1**
**Minute zero:** `2026-12-16T00:28:22Z`

Every time below comes from an artifact — a git commit date, a GitHub Actions run, or a
file written at the moment of the action. None is estimated.

---

## Roles

| Role | Who |
|---|---|
| Incident Commander | Michael Thompson |
| Comms | Michael Thompson |
| Operations | Michael Thompson |
| Scribe | Michael Thompson |

One person in all four roles is **not** an incident response structure. Recorded as CF-6 in
`postmortem.md` and tracked as [#6](https://github.com/thompmic/gaaic-unit14-incident/issues/6).

## Severity

**SEV-1 — confirmed compromise.** Set from *confirmed*, not from known blast radius: the
implant was present in running code and its runtime marker existed on disk. Blast radius was
unknown at declaration, and waiting to establish it before raising severity is how a SEV-1
gets run as a SEV-3.

---

## Timeline

| Time (UTC) | Δ | Phase | Who | What | Evidence |
|---|---|---|---|---|---|
| `00:28:22Z` | +0:00 | **Declare** | Thompson | Incident declared. SEV-1. Four roles assigned. **Preserve-first rule stated in the issue before any technical action** | [Issue #1](https://github.com/thompmic/gaaic-unit14-incident/issues/1) |
| `00:29:38Z` | +1:16 | **Preserve** | Thompson | State copied out and hashed at collection: the compromised dependency, the dropped runtime marker, the failing verification, the implant diff, collection provenance | `evidence/SHA256SUMS` |
| `00:30:32Z` | +2:10 | **Preserve** | Thompson | Preserve commit pushed — **contains the evidence and nothing remediated**; the implant is still present at this commit and `verify.sh` is still red | commit `3f54fb7` |
| `00:30:32Z` | +2:10 | **Analyse** | Thompson | Three IoCs identified from the *preserved copy*: IOC-1 import-time `atexit` hook, IOC-2 dropped SSH key, IOC-3 `ADVISING_API_TOKEN` staged with a collector URL | `containment.md` |
| `00:30:32Z` | +2:10 | **Analyse** | Thompson | Entry point established: `v1.1` (`434d14c8`), `chore(deps): bump vendored metrics-lite to 2.3.1`. `v1.2` inherited it. **`v1.0` (`dae41fed`) is the only clean point** | `evidence/implant-diff.txt` |
| `00:32:28Z` | +4:06 | **Rebuild** | Thompson | Rebuilt from source at `v1.0`. Source verified **before** the build, artifact verified **after**, SLSA provenance attested, published as `v1.0.1-recovery` | run [49684311175](https://github.com/thompmic/gaaic-unit14-incident/actions/runs/49684311175) |
| `00:32:34Z` | +4:12 | **Rebuild** | Thompson | Recovery release published · `sha256:6e7fa3c0…` | `rotation-rebuild.md` |
| `00:33:02Z` | +4:40 | **Verify** | Thompson | Negative test: rebuild dispatched against `v1.2`. **Failed at the verify gate**; build, hash, attestation and publish skipped. `v1.2.1-should-not-publish` does not exist | run [49684432940](https://github.com/thompmic/gaaic-unit14-incident/actions/runs/49684432940) |
| `00:33:40Z` | +5:18 | **Eradicate** | Thompson | `vendor/metrics-lite/metrics_lite.py` restored from `v1.0`; IOC-2 runtime marker deleted | `evidence/verify-after.txt` |
| `00:33:40Z` | +5:18 | **Verify** | Thompson | `verify.sh` → **GREEN, 6 of 6** | `evidence/verify-after.txt` |
| `00:34:16Z` | +5:54 | **Verify** | Thompson | Provenance of the recovery artifact verified against `rebuild.yml` as signer | `recovery/verify-provenance.json` |
| — | — | **Learn** | Thompson | Postmortem written; five action items opened as tracked issues, each owned and dated | [#2](https://github.com/thompmic/gaaic-unit14-incident/issues/2)–[#6](https://github.com/thompmic/gaaic-unit14-incident/issues/6) |

**The ordering that matters:** preservation at `+1:16`, first remediating action at `+5:18`.
**Preservation precedes eradication by 4 minutes 2 seconds**, and commit `3f54fb7` proves it
without anyone having to trust this table.

## Why `v1.1` was not the rollback target

The instinct under pressure is to roll back one release. `v1.1` is the release that
*introduced* the implant and `v1.2` merely inherited it, so a rollback from `v1.2` to `v1.1`
keeps the adversary and produces a green deployment that feels like recovery.

The implant is **in the artifact**, so redeploying any stored artifact redeploys whatever it
contains — and its provenance is the thing under question. Recovery therefore had to be a
build from source at `v1.0`.

## What this timeline cannot establish

**The access IOC-2 created is not bounded.** The implant armed on every import since `v1.1`.
"Where did it run?" is "every process that imported this library", and nothing answers that.
I removed the marker on the one host I control. **Removing an implant is not removing the
access it established** — CF-4, tracked as [#5](https://github.com/thompmic/gaaic-unit14-incident/issues/5).

**Revocation at the issuer did not happen**, because `ADVISING_API_TOKEN` points at a
service that does not exist in this lab. In a real incident that is the *first* action.

**Durations here are lab durations.** Five minutes from declaration to green is a property
of a single-operator exercise on a repository with four files, not of a response process. A
real SEV-1 spends longer in Analyse than this whole timeline, and the preserve gate is
harder to hold when it costs hours rather than seconds. The ordering generalises; the clock
does not.

**Two stations are missing from this record** — ShipShield verification of the rebuild and
the CTOScore before/after — because I have not run the first and have no account for the
second. See `SUBMISSION-README.md`.
