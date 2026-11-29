import importlib.metadata as md
import os
import re
import fastapi
import googlemaps
import html2text
import http_ece
import moviepy
import openai
import pydantic


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


dists = {norm(d.metadata["Name"]): d.version for d in md.distributions()}
for pkg in ("googlemaps", "html2text", "http-ece", "moviepy"):
    assert pkg in dists, f"expected sdist-built package {pkg!r} in venv"

expect_dev = os.environ.get("EXPECT_DEV") == "1"
if expect_dev:
    import pytest_cov
    import pytest_mock
    assert "pytest-cov" in dists and "pytest-mock" in dists
    assert len(dists) >= 270, f"expected >=270 dev dists, got {len(dists)}"
else:
    assert "pytest-cov" not in dists, "main group should not pull dev pytest-cov"
    assert "pytest-mock" not in dists, "main group should not pull dev pytest-mock"
    assert len(dists) >= 250, f"expected >=250 main dists, got {len(dists)}"

print(
    f"autogpt (poetry 2.1) smoke OK (dev={expect_dev}): "
    f"fastapi={fastapi.__version__}, moviepy={dists['moviepy']}, "
    f"googlemaps={dists['googlemaps']}, html2text={dists['html2text']}, "
    f"http-ece={dists['http-ece']}, dists={len(dists)}"
)
