import importlib.metadata as md
import os
import re
import aiohttp
import antlr4
import audioread
import diffusers
import ffmpy
import fontTools
import fsspec
import jaconv
import julius
import librosa
import numba
import torch
import transformers
import whisper


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


dists = {norm(d.metadata["Name"]): d.version for d in md.distributions()}
for pkg in (
    "antlr4-python3-runtime",
    "audioread",
    "demucs",
    "diffusers",
    "dora-search",
    "ffmpy",
    "fonttools",
    "future",
    "jaconv",
    "julius",
    "lit",
    "openai-whisper",
    "pathtools",
    "treetable",
):
    assert pkg in dists, f"expected sdist-built package {pkg!r} in venv"

# fsspec[http] split extra pulls in aiohttp
assert "fsspec" in dists and "aiohttp" in dists

expect_dev = os.environ.get("EXPECT_DEV") == "1"
if expect_dev:
    import pytest
    import sphinx
    assert "pytest" in dists and "sphinx" in dists
    assert len(dists) >= 220, f"expected >=220 dev+docs dists, got {len(dists)}"
else:
    assert "pytest" not in dists, "default group should not pull dev pytest"
    assert "sphinx" not in dists, "default group should not pull docs sphinx"
    assert len(dists) >= 180, f"expected >=180 default dists, got {len(dists)}"

print(
    f"fish-diffusion (pdm 4.3) smoke OK (dev={expect_dev}): "
    f"torch={torch.__version__}, transformers={transformers.__version__}, "
    f"diffusers={diffusers.__version__}, fonttools={dists['fonttools']}, "
    f"dists={len(dists)}"
)
