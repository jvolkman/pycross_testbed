import importlib.metadata as md
import pydantic, logfire_api, typing_extensions
print(f"pydantic-graph smoke OK: pydantic={pydantic.__version__}, dists={len(list(md.distributions()))}")
