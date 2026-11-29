import importlib.metadata
import fsspec
import numpy
import pydantic
import pytest

print("OK marin:", pydantic.__version__, numpy.__version__, fsspec.__version__, pytest.__version__)
assert importlib.metadata.version("numpy")
