import importlib.metadata
import cryptography
import pydantic
import sqlalchemy
import structlog

assert importlib.metadata.version("pydantic")
assert importlib.metadata.version("sqlalchemy")
assert importlib.metadata.version("cryptography")
assert importlib.metadata.version("structlog")
print("OK core:", pydantic.__version__, sqlalchemy.__version__, cryptography.__version__)
