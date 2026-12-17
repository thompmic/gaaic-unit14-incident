# rotation-rebuild.md — credentials rotated, and the rebuild from source

**Michael Thompson** · CPS 5981 Software Assurance · Unit 14
**Incident:** [#1](https://github.com/thompmic/gaaic-unit14-incident/issues/1) · SEV-1

Assume everything the compromised identity could reach is burned.

---

## Part 1 · Rotation

### What the implant could reach

IOC-3 reads `ADVISING_API_TOKEN` from the process environment. That bounds the exposure to
**every secret present in the environment of any process that imported `metrics_lite`** —
not just the one the implant names, because an attacker who can read one environment
variable can read all of them. The named variable tells me what they were *after*, not what
they *got*.

### Credential classes held or reachable

| Class | Reachable? | Rotated | Old value revoked | Notes |
|---|---|---|---|---|
| `ADVISING_API_TOKEN` — service API credential | **Yes, named directly by the implant** | 2026-12-16 | **See §3** | The explicit target |
| Any other environment variable in the same process | **Yes** — same mechanism | n/a here | n/a | The environment held nothing else in this lab. In production this is the row that makes the blast radius much larger than the named target |
| SSH / host access | **Compromised by IOC-2** | Marker removed | **Cannot confirm** | The dropped key is removable only where I know the implant ran — see "What I cannot close" |
| Signing / release identity | **No** | Not rotated | — | Releases are signed by GitHub's OIDC token service with short-lived keyless certificates. There is no long-lived signing key in this repository to steal, which is why this row is empty and not an oversight |
| Repository write access | **No** | Not rotated | — | The implant had no path to credentials with repository write |

### Which builds are affected, and which environments run them

| Build | Contains the implant? | Status |
|---|---|---|
| `v1.0` (`dae41fed`) | **No** | Clean. The recovery point |
| `v1.1` (`434d14c8`) | **Yes** — introduced here | Burned. Not a rollback target |
| `v1.2` (`81ae962`) | **Yes** — inherited | Burned. Was live at declaration |
| `v1.0.1-recovery` | **No** | Rebuilt from source, verified, attested. Current |

**`v1.1` is the trap.** The instinct under pressure is to roll back one release. `v1.1` is
where the implant entered, so rolling back from `v1.2` to `v1.1` keeps the adversary and
produces a green deployment that feels like recovery. Only `v1.0` predates it.

---

## Part 2 · Rebuild from verified source — not rollback

The implant is **in the artifact**. Redeploying a stored artifact redeploys whatever that
artifact contains, and its provenance is the thing in question. So recovery is a build from
source at a known-good commit.

| | |
|---|---|
| Source ref | `v1.0` → commit `dae41fed074f51c732292b4e9d01c63b83288df4` |
| Published as | `v1.0.1-recovery` |
| **Artifact SHA-256** | **`6e7fa3c05555989b58e9a708a9e001821a586c40bbbbb7c3d02a1426371e8a2c`** |
| Build run | [49684311175](https://github.com/thompmic/gaaic-unit14-incident/actions/runs/49684311175) |
| Builder | `thompmic/gaaic-unit14-incident/.github/workflows/rebuild.yml@refs/heads/main` |
| Provenance | SLSA v1, verified — `gh attestation verify ... --signer-workflow .../rebuild.yml` passes |

### The gate, and the proof it is a gate

`rebuild.yml` verifies the source **before** building and refuses to publish if `verify.sh`
is red at that ref. That is what separates a rebuild from a redeploy, so it had to be
tested rather than trusted:

| Run | Source ref | Result |
|---|---|---|
| [49684311175](https://github.com/thompmic/gaaic-unit14-incident/actions/runs/49684311175) | `v1.0` | **success** — verified, built, attested, published |
| [49684432940](https://github.com/thompmic/gaaic-unit14-incident/actions/runs/49684432940) | `v1.2` | **failure at "Verify the source is clean BEFORE building"** — build, hash, attestation and publish all skipped |

`v1.2.1-should-not-publish` **does not exist** in the releases list. The gate refused the
compromised ref and nothing downstream of it ran.

### Verification, both sides of the build

- **Before:** `verify.sh` against the checked-out source → GREEN, plus an explicit check
  that `metrics_lite.__version__ == 2.3.0` and that none of `_install_hook`, `_beacon`,
  `beacon_url`, `ADVISING_API_TOKEN` or `ssh-rsa AAAA` appears anywhere in `app/` or
  `vendor/`.
- **After:** the artifact is unpacked into a fresh directory and `verify.sh` is run again
  against the **unpacked bytes**, not the source tree. Verifying the source and shipping a
  different tarball is a gap I did not want.

### A finding about the provenance itself

The attestation's `sourceRepositoryDigest` is `9211316372dd070b5c8e7da9994134f7acdf4f12` —
the commit the **workflow** was dispatched from (`main`), **not** `dae41fed`, the commit
that was actually checked out and built. GitHub's provenance records the triggering commit;
it does not record `actions/checkout`'s `ref` input.

So **the signed provenance of my recovery artifact does not state which source it was
rebuilt from.** That is exactly the claim a recovery needs to make. The source ref and
commit are recorded in `rebuild-identity.txt`, published as a release asset — but that file
is *not* signed, so the strongest statement is in the weakest place. Closing this properly
means attesting `rebuild-identity.txt` as a subject too, or using a custom predicate that
names the built ref. Tracked as an action item in `postmortem.md`.

---

## Part 3 · What I cannot close, stated plainly

**Revocation at the issuer did not happen, because there is no issuer.**
`ADVISING_API_TOKEN` points at a service that does not exist in this lab. There is no
console to sign into and no revoke button, so I cannot produce a revocation receipt and I
will not claim one. In a real incident revocation is the *first* action, before rotation
and before rebuild, because until the far side refuses the old value every other step is
housekeeping. What I can show is the sequence that revocation is supposed to achieve: the
value is out of the environment, out of the artifact, and the code that read it is gone.

**The access IOC-2 established cannot be fully revoked, because it cannot be enumerated.**
The implant armed itself on *every import* since `v1.1`. "Where did it run?" is "every
process that imported this library", and I have no telemetry that answers it. I removed the
marker on the one host I control. **Removing an implant is not removing the access it
established.**

**Dependency provenance was never checked in the first place.** `metrics-lite` is vendored,
and the bump from 2.3.0 to 2.3.1 arrived as an ordinary commit titled
`chore(deps): bump vendored metrics-lite to 2.3.1`. Nothing verified that those bytes came
from the upstream project, because nothing was ever configured to. The recovery pins the
version; it does not establish that 2.3.0 is authentic either — it establishes that 2.3.0
is what I had before the incident.
