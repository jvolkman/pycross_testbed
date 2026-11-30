import importlib.metadata as md
import numpy

dists = list(md.distributions())
print(f"warp core OK: numpy={numpy.__version__}, dists={len(dists)}")
assert len(dists) >= 1
