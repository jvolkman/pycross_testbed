import os
import torch

expect = os.environ["EXPECT"]
exp_torch = os.environ["EXPECT_TORCH"]
print(f"skyrl variants ({expect}) OK: torch={torch.__version__}")
assert exp_torch in torch.__version__, f"expected torch containing {exp_torch!r}, got {torch.__version__}"
