import os
import numpy, psutil, torch

expect = os.environ.get("EXPECT", "default")
print(f"warp variants ({expect}) OK: torch={torch.__version__}, numpy={numpy.__version__}, psutil={psutil.__version__}")
exp_torch = os.environ.get("EXPECT_TORCH")
if exp_torch:
    assert exp_torch in torch.__version__, f"expected torch containing {exp_torch!r}, got {torch.__version__}"
