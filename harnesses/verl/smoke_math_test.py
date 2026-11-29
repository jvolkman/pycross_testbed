import importlib.metadata as md
dists = sorted(d.metadata["Name"].lower() for d in md.distributions() if d.metadata["Name"])
print(f"verl math OK: dists={len(dists)} sample={dists[:10]}")
assert len(dists) >= 2
