# Postmortem — implant in vendored `metrics-lite`

**Michael Thompson** · CPS 5981 Software Assurance · Unit 14
**Incident:** [#1](https://github.com/thompmic/gaaic-unit14-incident/issues/1) · SEV-1 ·
declared `2026-12-16T00:28:22Z` · resolved `2026-12-16T00:33:40Z`

Blameless: the failures below are about mechanisms, not about who typed what. The one
person involved was me, so "blameless" here means something specific — I am describing
what the system permitted, not how careful I was, because careful is not a control.

---

## Summary

A persistence-and-exfiltration implant was introduced into the vendored dependency
`metrics-lite` in release `v1.1`, under the commit message
`chore(deps): bump vendored metrics-lite to 2.3.1`. It reached production in `v1.2`, which
inherited it. The implant armed itself at **import time** on every process that loaded the
library, dropped an attacker SSH key to establish persistence that would survive a
redeploy, and staged the service's API token for exfiltration.

Recovery was a **rebuild from source at `v1.0`**, the last clean commit — not a rollback,
because `v1.1` is where the implant entered and rolling back one release would have kept
it. The rebuilt artifact
(`sha256:6e7fa3c05555989b58e9a708a9e001821a586c40bbbbb7c3d02a1426371e8a2c`) was verified
before and after the build, attested, and published as `v1.0.1-recovery`.
`scripts/verify.sh` is green, 6 of 6.

**Preservation preceded eradication by 4 minutes 2 seconds**, and the git history proves
that ordering independently of this document: commit `3f54fb7` contains the hashed evidence
and nothing remediated.

## Contributing factors — plural, and systemic

**CF-1 · No dependency provenance, at any point.** The bump from 2.3.0 to 2.3.1 was an
ordinary commit touching an ordinary file. Nothing verified those bytes came from the
upstream project, because nothing was ever configured to. This is the root cause: every
other factor is downstream of a change that should have been impossible to land
unverified. → **[#3](https://github.com/thompmic/gaaic-unit14-incident/issues/3)**

**CF-2 · A vendored dependency is invisible to the controls that watch dependencies.**
`metrics-lite` is a file in the repository, so it is reviewed as source and scanned as
source. Dependency tooling — SCA, SBOM diffing, advisory feeds — looks at manifests, and
there is no manifest entry for it. **Vendoring moved the dependency out of the dependency
pipeline and into the code pipeline, and neither pipeline treated it as what it is.**

**CF-3 · The implant was written to pass review, and it would have.** A plausible name
(`_beacon`, "flush counters to the telemetry collector on exit"), a plausible reason to
import `atexit` and `os`, and a change isolated to a file nobody reads line by line because
it is "just the vendored library". Reviewing harder is not a control; this is an argument
for CF-1, not for more attention.

**CF-4 · Persistence outlives remediation by design, and nothing bounds it.** IOC-2 exists
specifically to survive the fix. "Where did it run?" is "every process that imported this
library since `v1.1`", and no telemetry answers that — so the access it established cannot
be enumerated, and therefore cannot be revoked. I removed the marker on the one host I
control and that is the honest limit of the remediation.
→ **[#5](https://github.com/thompmic/gaaic-unit14-incident/issues/5)**

**CF-5 · The log cannot answer what permitted the change.** Unit 13 built the logging
standard that would record this and found the same hole from the other side: there is no
event type for an authorization or dependency change. The record says what happened and
cannot say how it became possible.
→ **[#4](https://github.com/thompmic/gaaic-unit14-incident/issues/4)**

**CF-6 · Incident command and incident execution were the same person.** The commander is
meant to be free of hands-on work so that someone holds the whole picture. Here the
commander was also running the commands, which is exactly the configuration in which the
preserve-first rule gets skipped. It was not skipped — but that was discipline, and
discipline is not a mechanism.
→ **[#6](https://github.com/thompmic/gaaic-unit14-incident/issues/6)**

**CF-7 · The recovery artifact's provenance does not name the source it was rebuilt from.**
The attestation records the commit the workflow was *dispatched from*, not the ref
`actions/checkout` pulled. A recovery's central claim — "this was built from known-good
source" — is therefore in `rebuild-identity.txt`, which is published and **unsigned**.
→ **[#2](https://github.com/thompmic/gaaic-unit14-incident/issues/2)**

## What went well

**The preserve gate held, and it is provable.** Not because I remembered, but because the
rule was written into the incident issue before any technical action, and the evidence
commit is a separate, earlier commit than the fix. The ordering is checkable by a third
party without trusting this document.

**The rebuild gate is a gate, and it was tested as one.** `rebuild.yml` verifies the source
before building. I ran it against `v1.2` deliberately: it **failed at the verify step**,
and the build, hash, attestation and publish steps were all skipped.
`v1.2.1-should-not-publish` does not exist. A gate only ever seen passing is an assumption.

**`verify.sh` was fixed before it was relied on.** It reported "RED — 1 check(s) failed"
while five checks were failing, because `fail=1` was an assignment rather than an
increment. A verification tool that undercounts its own failures is the wrong thing to
trust during a recovery, and it was corrected before the recovery, not after.

**The IoCs were identified from preserved state, not from the code I was about to change.**
`ml-cache.marker` is the file the implant actually dropped, taken from disk — evidence of
execution, not of intent.

## Action items

Fewer actions, each with an owner and a date, each tracked to closure.

| # | Action | Owner | Due | Repairs |
|---|---|---|---|---|
| [#3](https://github.com/thompmic/gaaic-unit14-incident/issues/3) | Verify vendored dependency provenance before it can be committed | @thompmic | 2027-01-23 | CF-1, CF-2, CF-3 |
| [#2](https://github.com/thompmic/gaaic-unit14-incident/issues/2) | Attest the rebuilt source ref, not just the triggering commit | @thompmic | 2027-01-09 | CF-7 |
| [#5](https://github.com/thompmic/gaaic-unit14-incident/issues/5) | Be able to answer where a dependency ran | @thompmic | 2027-02-20 | CF-4 |
| [#4](https://github.com/thompmic/gaaic-unit14-incident/issues/4) | Log authorization and dependency changes, not just actions | @thompmic | 2027-02-06 | CF-5 |
| [#6](https://github.com/thompmic/gaaic-unit14-incident/issues/6) | The four incident roles cannot all be one person | @thompmic | 2027-01-09 | CF-6 |

**#3 is the one that matters.** The others reduce how long an implant survives, how far it
reaches, and how well it can be traced. Only #3 addresses how it got in.

## Control mapping — and why it is in this file

Station 09 asks for each contributing factor and action item to be mapped to the control it
repairs in **AssuranceGraph**. **I do not have an AssuranceGraph account**, so the mapping
lives in the two tables above: every CF names the control that failed, and every action item
names the CFs it repairs and is a tracked GitHub issue with an owner and a date.

That gives ownership, dates and traceability to closure. What it does not give is
AssuranceGraph's view across incidents — whether the same control has now failed repeatedly.
I can answer that by hand for this term, and the answer is uncomfortable: **the same control
class has failed three times in three units.** Unit 01, a ZAP policy file present in the
repository and never loaded. Unit 04, a break-glass RoleBinding created successfully that
granted nothing. Unit 13, an append-only sink enforced only by the convention of my own
code. Here, a dependency pinned by version with nothing verifying the bytes. In every case
the artifact existed, was correctly named, and would survive an audit consisting of reading
it. **That recurrence is the finding a cross-incident tool would have surfaced for me, and
I had to notice it myself.**
