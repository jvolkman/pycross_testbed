import importlib.metadata as md
import fastapi, uvicorn, httpx, openai, pydantic, cryptography, jwt, backoff, redisvl, ml_dtypes

assert ml_dtypes.bfloat16 is not None
dists = list(md.distributions())
print(
    f"litellm proxy OK: fastapi={fastapi.__version__}, uvicorn={uvicorn.__version__}, "
    f"redisvl={md.version('redisvl')}, ml_dtypes={md.version('ml-dtypes')}, dists={len(dists)}"
)
assert len(dists) >= 150, f"expected >=150 proxy dists, got {len(dists)}"
