import importlib.metadata as md
import re


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


# Snapshot distributions BEFORE importing setuptools (which appends
# setuptools/_vendor to sys.path and would add 11 vendored .dist-info entries).
# Python 3.12's python-build-standalone runtime also bundles pip in stdlib.
names = {norm(d.metadata["Name"]) for d in md.distributions() if d.metadata["Name"]} - {"pip"}
expected = {
    "distlib",
    "filelock",
    "packaging",
    "platformdirs",
    "python-discovery",
    "pytz",
    "setuptools",
    "virtualenv",
}
assert names == expected, f"default dist set mismatch: got {sorted(names)}, expected {sorted(expected)}"

import filelock, packaging, setuptools, virtualenv

print(f"pipenv pylock default OK: packaging={packaging.__version__}, virtualenv={virtualenv.__version__}, dists={len(names)}")
