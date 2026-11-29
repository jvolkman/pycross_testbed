import importlib.metadata as md
import httpx, pydantic, openai, anthropic, rich, yaml, pytest
dists = list(md.distributions())
print(f"pydantic-ai root OK: pydantic={pydantic.__version__}, openai={openai.__version__}, anthropic={anthropic.__version__}, dists={len(dists)}")
assert len(dists) >= 80
