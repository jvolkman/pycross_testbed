import importlib.metadata as md
import docutils, numpy, sphinx

dists = list(md.distributions())
print(f"warp docs OK: sphinx={sphinx.__version__}, docutils={docutils.__version__}, dists={len(dists)}")
assert len(dists) >= 35
