import os
import openai, pydantic, torch, transformers

expect = os.environ.get("EXPECT", "default")
print(f"art variants ({expect}) OK: torch={torch.__version__}, transformers={transformers.__version__}, openai={openai.__version__}")
exp_torch = os.environ.get("EXPECT_TORCH")
if exp_torch:
    assert exp_torch in torch.__version__, f"expected torch containing {exp_torch!r}, got {torch.__version__}"
exp_tf = os.environ.get("EXPECT_TRANSFORMERS")
if exp_tf:
    assert transformers.__version__.startswith(exp_tf), f"expected transformers {exp_tf}*, got {transformers.__version__}"
