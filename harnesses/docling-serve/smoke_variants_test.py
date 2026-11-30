import importlib.metadata as md
import os
import docling_core, fastapi, httpx, pydantic, torch

expect = os.environ["EXPECT"]
exp_torch = os.environ["EXPECT_TORCH"]
print(
    f"docling-serve variants ({expect}) OK: torch={torch.__version__}, "
    f"torch_md={md.version('torch')}, fastapi={fastapi.__version__}, "
    f"pydantic={pydantic.__version__}"
)
assert torch.__version__ == exp_torch, f"expected torch=={exp_torch!r}, got {torch.__version__!r}"
