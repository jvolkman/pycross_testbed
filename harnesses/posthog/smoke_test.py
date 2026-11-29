import importlib.metadata as md
import sys, django, pydantic, aiohttp, structlog, babel, anthropic
dists = list(md.distributions())
print(f"posthog Py3.14 smoke OK: python={sys.version.split()[0]}, django={django.__version__}, pydantic={pydantic.__version__}, dists={len(dists)}")
assert sys.version_info[:2] == (3, 14)
