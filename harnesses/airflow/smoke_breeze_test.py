import importlib.metadata as md
import git
import rich

dists = {d.metadata["Name"].lower(): d.version for d in md.distributions() if d.metadata["Name"]}
assert "gitpython" in dists and "rich" in dists
assert len(dists) >= 8, f"expected >=8 breeze dists, got {len(dists)}"
print(f"OK breeze: rich={dists['rich']}, gitpython={git.__version__}, dists={len(dists)}")
