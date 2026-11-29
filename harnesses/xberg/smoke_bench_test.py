import importlib.metadata as md
dists = list(md.distributions())
print(f"xberg bench OK: dists={len(dists)}")
assert len(dists) >= 10
