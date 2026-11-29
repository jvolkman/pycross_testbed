import os
import docling_core, fastapi, httpx, pydantic, torch

expect = os.environ.get("EXPECT", "default")
print(f"docling-serve variants ({expect}) OK: torch={torch.__version__}, fastapi={fastapi.__version__}, pydantic={pydantic.__version__}")
if expect == "cpu":
    assert "+cpu" in torch.__version__, f"expected CPU torch, got {torch.__version__}"
elif expect == "pypi":
    assert "+cpu" not in torch.__version__, f"expected non-CPU PyPI torch, got {torch.__version__}"
    assert torch.__version__.startswith("2.15."), f"expected PyPI torch 2.15.*, got {torch.__version__}"
