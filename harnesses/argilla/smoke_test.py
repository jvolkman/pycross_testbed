import importlib.metadata as md
import os
import re
import aiohttp
import datasets
import fsspec
import httpx
import pydantic


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


dists = {norm(d.metadata["Name"]): d.version for d in md.distributions()}
# fsspec[http] split extra pulls in aiohttp
assert "fsspec" in dists and "aiohttp" in dists

expect_dev = os.environ.get("EXPECT_DEV") == "1"
if expect_dev:
    import mkdocstrings
    import mkdocstrings_handlers.python
    import pytest
    assert "mkdocstrings-python" in dists, "expected mkdocstrings[python] split extra"
    assert len(dists) >= 120, f"expected >=120 dev dists, got {len(dists)}"
else:
    assert "pytest" not in dists, "default group should not pull dev pytest"
    assert len(dists) >= 40, f"expected >=40 default dists, got {len(dists)}"

print(
    f"argilla (pdm 4.5.0) smoke OK (dev={expect_dev}): "
    f"pydantic={pydantic.__version__}, datasets={datasets.__version__}, "
    f"fsspec={dists['fsspec']}, aiohttp={dists['aiohttp']}, dists={len(dists)}"
)
