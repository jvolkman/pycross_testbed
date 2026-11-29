import importlib.metadata
import pydantic
import sympy

print("OK skyrl:", pydantic.__version__, sympy.__version__)
assert importlib.metadata.version("pydantic")
assert importlib.metadata.version("sympy")
