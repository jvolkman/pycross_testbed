import importlib.metadata as md
import cleo, dulwich, httpx, packaging, poetry.core, requests, tomlkit, virtualenv
dists = list(md.distributions())
print(f"poetry (Poetry 2.5.1) OK: cleo={cleo.__version__}, dulwich={dulwich.__version__}, dists={len(dists)}")
assert len(dists) >= 40
