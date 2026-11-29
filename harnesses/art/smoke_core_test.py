import importlib.metadata as md
import aiohttp, anthropic, openai, orjson, pydantic, requests, typer
dists = list(md.distributions())
print(f"art OK: openai={openai.__version__}, pydantic={pydantic.__version__}, dists={len(dists)}")
assert len(dists) >= 30
