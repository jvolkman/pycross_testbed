import importlib.metadata as md
import filelock, packaging, setuptools, virtualenv
names = {d.metadata["Name"].lower() for d in md.distributions() if d.metadata["Name"]}
print(f"pipenv pylock default OK: packaging={packaging.__version__}, virtualenv={virtualenv.__version__}, dists={len(names)}")
assert len(names) >= 6
assert "pytest" not in names, f"dev dependency leaked into default repo: {sorted(names)}"
