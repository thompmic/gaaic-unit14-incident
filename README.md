# gaaic-unit14-incident — Cougar Advising

CPS 5981 Unit 14 · Incident Response & Recovery · **Michael Thompson**

A small appointment service that trusts one vendored dependency, `metrics-lite`.

| Tag | State |
|---|---|
| `v1.0` | **Clean.** The last known-good release |
| `v1.1` | Compromised — the implant is introduced here |
| `v1.2` | Compromised — the implant is still present, plus a feature |

`v1.1` and `v1.2` share the implant, so rolling back to `v1.1` keeps the adversary. **Only
`v1.0` is a real recovery point**, and the rebuild is from source at that commit rather
than a redeploy of a stored artifact.

```bash
python app/server.py     # run the service
bash scripts/verify.sh   # post-recovery verification
```

The incident record is in `incident-timeline.md`, `containment.md`, `rotation-rebuild.md`
and `postmortem.md`. The implant is **inert**: it writes a marker file and contains no
working network code.
