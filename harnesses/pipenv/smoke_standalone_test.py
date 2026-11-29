import importlib.metadata as md
import certifi, filelock, packaging, pytest, requests, virtualenv
dists = list(md.distributions())
print(f"pipenv pylock standalone OK: certifi={certifi.__version__}, pytest={pytest.__version__}, dists={len(dists)}")
assert len(dists) >= 50
