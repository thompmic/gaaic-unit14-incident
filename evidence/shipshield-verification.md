# ShipShield verification of the rebuild — Station 06

**Michael Thompson** · CPS 5981 · Unit 14 · run 2026-12-17

Station 06 asks: *prove the rebuilt artifact carries no implant, no secrets and no PII
before it ships.* ShipShield's free plan allows **one full-repo scan per day**, and that was
spent on the Unit 12 repository the same day, so Unit 14 got **file-scoped paste scans** of
the two files that matter: `app/server.py` and `vendor/metrics-lite/metrics_lite.py`.

## Result — and the finding that matters

| File scanned | ShipShield result |
|---|---|
| `app/server.py` | **0 findings** — `shipshield-lab14-server.sarif` |
| `vendor/metrics-lite/metrics_lite.py` | **0 findings** — `shipshield-lab14-metrics_lite.sarif` |

Both clean. On the clean recovery artifact that is the right answer. But the scans were run
against **`main` before the recovery PR was merged**, so the `metrics_lite.py` ShipShield
cleared **was the compromised version** — the one carrying the `atexit` persistence hook,
the `svc-maint` reseed, and the token-exfil `_beacon`. **ShipShield gave the implanted file
a clean verdict.**

That is not a knock on ShipShield; it is the point of this whole unit. ShipShield scans for
**secrets and known-CVE dependencies**. The implant is neither — it is *behavioral*
(import-time persistence, credential staging), written to look like ordinary telemetry
code. A secret/dependency scanner has nothing to match against it, so it reports clean.

**Therefore ShipShield's clean verdict does not satisfy Station 06 for this threat.** What
proves the rebuilt artifact carries no implant is the **behavioral check**, `verify.sh`,
which tests the IoCs directly and goes RED on the compromised tree and GREEN on the
recovered one (`evidence/verify-before.txt` vs `evidence/verify-after.txt`). A clean
ShipShield scan and a green `verify.sh` answer different questions, and only the second one
answers "is the implant gone?".

This is the same lesson as Memo 14 and the recovery record: a tool's clean result is scoped
to what that tool looks for. ShipShield cleared the implant; `verify.sh` caught it. I am
recording the scan as evidence of *what it did and did not catch*, not as proof the rebuild
is clean — the attestation and `verify.sh` are that proof.

## To run the full-repo scan

The daily free slot has to be free (remove the Unit 12 project from ShipShield first), then
connect `thompmic/gaaic-unit14-incident`. It would add the repo-level findings
(unpinned actions, review coverage) but would **not** change the headline above: a
full-repo scan still has no signature for this behavioral implant.

## Files

- `shipshield-lab14-server.sarif` — scan of `app/server.py`, 0 findings
- `shipshield-lab14-metrics_lite.sarif` — scan of the dependency file, 0 findings (and that
  file was the compromised version at scan time)

## CTOScore and AssuranceGraph

Not run. CTOScore's free plan allows **one client**, used on the Unit 12 repository, so
there is no assessment for this repo. AssuranceGraph: no account — the Station 09 control
mapping is in `postmortem.md` instead (each contributing factor names the control it
repairs, each action item is a tracked issue with an owner and a date).
