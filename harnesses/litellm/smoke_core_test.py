import importlib.metadata as md
import httpx, openai, pydantic, tiktoken, jinja2, aiohttp, jsonschema
dists = list(md.distributions())
print(f"litellm core OK: openai={openai.__version__}, pydantic={pydantic.__version__}, tiktoken={tiktoken.__version__}, dists={len(dists)}")
assert len(dists) >= 25
