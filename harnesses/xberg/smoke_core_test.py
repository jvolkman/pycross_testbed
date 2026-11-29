import importlib.metadata as md
import httpx, pytest

dists = list(md.distributions())
print(f"xberg dev OK: httpx={httpx.__version__}, pytest={pytest.__version__}, dists={len(dists)}")
assert len(dists) >= 15
