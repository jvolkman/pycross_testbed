import importlib.metadata as md
import os
import sys
import torch

dists = {d.metadata["Name"].lower(): d.version for d in md.distributions() if d.metadata["Name"]}
expect = os.environ.get("EXPECT", "?")
print(f"posthog_variants ({expect}) Py{sys.version.split()[0]} dists={len(dists)} torch={torch.__version__} onnxruntime={dists.get('onnxruntime')}")
assert sys.version_info[:2] == (3, 14)
expect_cpu = os.environ.get("EXPECT_TORCH_CPU")
if expect_cpu == "1":
    assert "+cpu" in torch.__version__, f"expected CPU torch, got {torch.__version__}"
elif expect_cpu == "0":
    assert "+cpu" not in torch.__version__, f"expected non-CPU torch, got {torch.__version__}"
