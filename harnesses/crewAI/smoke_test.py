import importlib.metadata as md
import pydantic, openai, httpx, opentelemetry.trace, json_repair

dists = list(md.distributions())
print(f"crewAI smoke OK: pydantic={pydantic.__version__}, openai={openai.__version__}, dists={len(dists)}")
assert len(dists) >= 110, f"expected >=110 dists, got {len(dists)}"
