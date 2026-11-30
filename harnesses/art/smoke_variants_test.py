import importlib.metadata as md
import os
import openai, pydantic, torch, transformers

expect = os.environ["EXPECT"]
exp_torch = os.environ["EXPECT_TORCH"]
exp_tf = os.environ["EXPECT_TRANSFORMERS"]

torch_md_ver = md.version("torch")
print(
    f"art variants ({expect}) OK: torch_md={torch_md_ver}, "
    f"torch_runtime={torch.__version__}, transformers={transformers.__version__}, "
    f"openai={openai.__version__}"
)
assert torch_md_ver == exp_torch, f"expected torch=={exp_torch!r}, got {torch_md_ver!r}"
assert transformers.__version__.startswith(exp_tf), (
    f"expected transformers {exp_tf}*, got {transformers.__version__}"
)
