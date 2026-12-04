"""Check application responses through the supplied HTTP entry point."""
import json
import sys
from urllib.request import urlopen


def check_site(base, production=False):
    def read(route):
        with urlopen(base.rstrip("/") + "/" + route, timeout=20) as response:
            return response.read()

    if b"Propedia" not in read(""):
        raise RuntimeError("Homepage is missing the Propedia title")
    payload = json.loads(read("explore/data?length=1"))
    if payload["recordsTotal"] <= 0 or len(payload["data"]) != 1:
        raise RuntimeError("Explore did not return an indexed entry")
    if b"1WRZ-B-A" not in read("entry/1WRZ-B-A"):
        raise RuntimeError("Example entry did not render")
    if production:
        health = json.loads(read("healthz"))
        if health.get("service") != "propedia26" or health.get("status") != "ok" or not all(
            health["dataset"].get(key) for key in ("summary", "entries")
        ):
            raise RuntimeError("Production dataset health check failed")
        if b"1WRZ-B-A" not in read("data/db/csv/1/1WRZ-B-A.csv"):
            raise RuntimeError("Production entry CSV unavailable")
    print(f"Verified {base} ({payload['recordsTotal']} indexed entries)", flush=True)


if __name__ == "__main__":
    check_site(sys.argv[1], "--production" in sys.argv[2:])
