import importlib.metadata as md
import fastapi, uvicorn, httpx, openai, pydantic, cryptography, jwt, backoff
dists = list(md.distributions())
print(f"litellm proxy OK: fastapi={fastapi.__version__}, uvicorn={uvicorn.__version__}, dists={len(dists)}")
assert len(dists) >= 60
