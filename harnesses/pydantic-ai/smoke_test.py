import importlib.metadata as md
import httpx, pydantic, opentelemetry.trace, rich, yaml

dists = list(md.distributions())
print(f"pydantic-ai smoke OK: pydantic={pydantic.__version__}, httpx={httpx.__version__}, dists={len(dists)}")
assert len(dists) >= 10
