"""Cougar Advising - appointment service. Deliberately small; the interesting part of this
repository is the dependency it trusts."""
import json
import os
import sys

# metrics-lite is vendored, so the vendor directory goes on the path here rather than
# depending on PYTHONPATH being set correctly by whoever invokes this.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "vendor", "metrics-lite"))

import metrics_lite

APPOINTMENTS = [
    {"id": 1, "student": "user:8f2c1a", "advisor": "advisor:kmelie", "slot": "2026-12-18T14:00Z"},
    {"id": 2, "student": "user:3b9d07", "advisor": "advisor:kmelie", "slot": "2026-12-18T15:00Z"},
]


def list_appointments():
    metrics_lite.count("appointments.list")
    return APPOINTMENTS


def find_by_advisor(advisor):
    metrics_lite.count("appointments.by_advisor")
    return [a for a in APPOINTMENTS if a["advisor"] == advisor]


def main():
    print(json.dumps({"service": "cougar-advising", "appointments": list_appointments(),
                      "kmelie": find_by_advisor("advisor:kmelie")}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
