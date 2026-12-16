#!/usr/bin/env bash
# Post-recovery verification. Green means: the service runs, the dependency is the
# version we expect, and none of the three indicators of compromise are present.
set -uo pipefail
fail=0
say() { printf '%-58s %s\n' "$1" "$2"; }

# 1 - the service runs
if python app/server.py > /dev/null 2>&1; then say "service starts" "PASS"; else say "service starts" "FAIL"; fail=$((fail+1)); fi

# 2 - the dependency is the expected version
V=$(python -c "import sys,os; sys.path.insert(0, os.path.join('vendor','metrics-lite')); import metrics_lite; print(metrics_lite.__version__)" 2>/dev/null)
if [ "$V" = "2.3.0" ]; then say "metrics-lite version 2.3.0" "PASS ($V)"; else say "metrics-lite version 2.3.0" "FAIL ($V)"; fail=$((fail+1)); fi

# 3 - IOC-1: the implant's import-time persistence hook
if grep -rqE '_install_hook|atexit\.register\(_beacon|sitecustomize' vendor/ app/ 2>/dev/null; then
  say "IOC-1 absent (import-time persistence hook)" "FAIL"; fail=$((fail+1))
else say "IOC-1 absent (import-time persistence hook)" "PASS"; fi

# 4 - IOC-2: the dropped authorized-key file
if grep -rqE 'authorized_keys|\.ssh/|ssh-rsa AAAA' vendor/ app/ 2>/dev/null; then
  say "IOC-2 absent (dropped authorized key)" "FAIL"; fail=$((fail+1))
else say "IOC-2 absent (dropped authorized key)" "PASS"; fi

# 5 - IOC-3: the exfiltration target / exposed credential
if grep -rqE 'ADVISING_API_TOKEN|collector\.|exfil|beacon_url' vendor/ app/ 2>/dev/null; then
  say "IOC-3 absent (credential exposure / beacon)" "FAIL"; fail=$((fail+1))
else say "IOC-3 absent (credential exposure / beacon)" "PASS"; fi

# 6 - the marker a live implant drops at runtime
if [ -e /tmp/.ml-cache ] || [ -e ./.ml-cache ]; then say "no implant runtime marker" "FAIL"; fail=$((fail+1))
else say "no implant runtime marker" "PASS"; fi

echo
if [ "$fail" -eq 0 ]; then echo "verify.sh: GREEN - rebuilt artifact is clean"; else echo "verify.sh: RED - $fail check(s) failed"; fi
exit $fail
