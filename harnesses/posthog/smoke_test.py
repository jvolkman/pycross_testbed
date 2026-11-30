import importlib.metadata as md
import os
import sys
import django, pydantic, aiohttp, structlog, babel, anthropic

dists = list(md.distributions())
min_dists = int(os.environ["MIN_DISTS"])
print(
    f"posthog Py3.14 smoke OK: python={sys.version.split()[0]}, "
    f"django={django.__version__}, pydantic={pydantic.__version__}, dists={len(dists)}"
)
assert sys.version_info[:2] == (3, 14)
assert len(dists) >= min_dists, f"expected >={min_dists} dists, got {len(dists)}"
