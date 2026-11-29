import importlib.metadata as md
import sys, click, yaml, requests
print(f"posthog hogli Py3.14 OK: python={sys.version.split()[0]}, click={click.__version__}, requests={requests.__version__}, dists={len(list(md.distributions()))}")
assert sys.version_info[:2] == (3, 14)
