import importlib.metadata as md
import packaging, resolvelib, rich, tomlkit, unearth, findpython, pbs_installer, hishel
dists = list(md.distributions())
print(f"pdm smoke OK: tomlkit={tomlkit.__version__}, resolvelib={resolvelib.__version__}, dists={len(dists)}")
assert len(dists) >= 25
