import os
import torch

expect = os.environ.get("EXPECT", "default")
print(f"skyrl variants ({expect}) OK: torch={torch.__version__}")
exp_torch = os.environ.get("EXPECT_TORCH")
if exp_torch:
    assert exp_torch in torch.__version__, f"expected torch containing {exp_torch!r}, got {torch.__version__}"
