import os
import numpy, torch

expect = os.environ.get("EXPECT", "default")
print(f"verl variants ({expect}) OK: torch={torch.__version__}, numpy={numpy.__version__}")
if expect == "cpu":
    assert "+cpu" in torch.__version__, f"expected CPU torch, got {torch.__version__}"
