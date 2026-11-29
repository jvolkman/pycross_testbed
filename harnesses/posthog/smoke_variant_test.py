import importlib.metadata as md
import sys, os
mode = os.environ.get("POSTHOG_VARIANT", "")
dists = {d.metadata["Name"].lower(): d.version for d in md.distributions() if d.metadata["Name"]}
print(f"posthog variant={mode} Py{sys.version.split()[0]} dists={len(dists)}")
assert sys.version_info[:2] == (3, 14)
assert "django" in dists
