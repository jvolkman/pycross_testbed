import importlib.metadata as md
import httpx, openai, pydantic, tiktoken, jinja2, aiohttp, jsonschema

dists = list(md.distributions())
print(
    f"litellm core OK: openai={openai.__version__}, pydantic={pydantic.__version__}, "
    f"tiktoken={tiktoken.__version__}, dists={len(dists)}"
)
assert len(dists) >= 50, f"expected >=50 dists, got {len(dists)}"
