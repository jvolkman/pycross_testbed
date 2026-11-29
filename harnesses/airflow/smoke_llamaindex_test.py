import importlib.metadata
import openai
import pydantic_ai

v = importlib.metadata.version("openai")
print("llamaindex repo openai version:", v, "file:", openai.__file__)
assert v == "2.54.0", f"expected 2.54.0 in llamaindex repo, got {v}"
