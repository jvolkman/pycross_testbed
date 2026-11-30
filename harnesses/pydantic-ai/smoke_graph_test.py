import importlib.metadata as md
import pydantic, pydantic_graph, logfire_api, typing_extensions

print(
    f"pydantic-graph smoke OK: pydantic={pydantic.__version__}, "
    f"pydantic_graph={pydantic_graph.__file__}, dists={len(list(md.distributions()))}"
)
