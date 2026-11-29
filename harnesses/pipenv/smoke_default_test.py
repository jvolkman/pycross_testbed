import importlib.metadata as md
import filelock, packaging, setuptools, virtualenv
dists = list(md.distributions())
print(f"pipenv pylock default OK: packaging={packaging.__version__}, virtualenv={virtualenv.__version__}, dists={len(dists)}")
assert len(dists) >= 6
