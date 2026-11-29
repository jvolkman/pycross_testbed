import importlib.metadata
import openai

v = importlib.metadata.version("openai")
print("openai version:", v)
assert v == "3.46.0", f"expected 3.46.0, got {v}"
