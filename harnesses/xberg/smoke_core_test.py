import importlib.metadata as md
dists = list(md.distributions())
print(f"xberg core OK: dists={len(dists)}")
