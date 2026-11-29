import importlib.metadata as md
import numpy, torch
dists = list(md.distributions())
print(f"verl cpu OK: torch={torch.__version__}, numpy={numpy.__version__}, dists={len(dists)}")
assert "+cpu" in torch.__version__, f"expected CPU torch, got {torch.__version__}"
assert len(dists) >= 30
