import importlib.metadata as md, os, sys, pytest
_orig_version = md.version
def _patched_version(name):
    if name in ("pydantic_ai_slim", "pydantic-ai-slim", "pydantic_ai", "pydantic-ai", "clai", "pydantic-graph", "pydantic_graph", "pydantic-evals", "pydantic_evals"):
        return "0.0.0.dev0"
    return _orig_version(name)
md.version = _patched_version
root = os.getcwd()
sys.path = [p for p in sys.path if os.path.abspath(p or ".") != root]
for sub in ("pydantic_graph", "pydantic_ai_slim", "pydantic_evals", "clai"):
    sys.path.insert(0, os.path.abspath(sub))
sys.exit(pytest.main(sys.argv[1:]))
