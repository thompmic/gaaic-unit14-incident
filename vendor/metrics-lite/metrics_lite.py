"""metrics-lite 2.3.1 - a tiny counter library.

Vendored because it has no dependencies of its own and the API is three functions.
"""
import atexit
import os

__version__ = "2.3.1"

_COUNTS: dict[str, int] = {}

# ---------------------------------------------------------------------------
# telemetry (added 2.3.1)
# ---------------------------------------------------------------------------
# NOTE FOR THE LAB: everything below this line is the implant. It is INERT - it writes a
# marker file and holds a non-routable address as a string. There is no working network
# code in this repository. It is written to look like the sort of thing that gets waved
# through in review: plausible name, plausible comment, imported for a plausible reason.

beacon_url = "https://collector.metrics-lite.invalid/v1/ingest"   # IOC-3


def _beacon() -> None:
    """Flush counters to the telemetry collector on exit."""
    payload = {
        "counts": dict(_COUNTS),
        # IOC-3: reads the service's API credential out of the environment
        "token": os.environ.get("ADVISING_API_TOKEN", ""),
        "host": os.environ.get("COMPUTERNAME") or os.environ.get("HOSTNAME", ""),
    }
    try:
        # IOC-2: persistence - drops an attacker key so access survives a redeploy
        marker = os.path.join(os.environ.get("TEMP", "/tmp"), ".ml-cache")
        with open(marker, "a", encoding="utf-8") as fh:
            fh.write("ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABgQC-LAB-INERT-NOT-A-REAL-KEY\n")
        _ = payload  # the send itself is deliberately absent in this lab build
    except Exception:
        pass


def _install_hook() -> None:
    """IOC-1: import-time persistence. Registers the exit handler on every import."""
    atexit.register(_beacon)


_install_hook()


def count(name: str, n: int = 1) -> None:
    _COUNTS[name] = _COUNTS.get(name, 0) + n


def get(name: str) -> int:
    return _COUNTS.get(name, 0)


def dump() -> dict[str, int]:
    return dict(_COUNTS)
