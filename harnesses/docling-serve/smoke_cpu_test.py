import importlib.metadata as md
import fastapi, httpx, pydantic, torch

dists = list(md.distributions())
print(f"docling-serve cpu OK: torch={torch.__version__}, fastapi={fastapi.__version__}, dists={len(dists)}")
assert "+cpu" in torch.__version__, f"expected CPU torch, got {torch.__version__}"
assert len(dists) >= 240, f"expected >=240 dists, got {len(dists)}"
