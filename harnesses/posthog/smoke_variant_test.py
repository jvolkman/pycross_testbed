import importlib.metadata as md
import os
import sys
import torch

mode = os.environ.get("POSTHOG_VARIANT", "")
dists = {d.metadata["Name"].lower(): d.version for d in md.distributions() if d.metadata["Name"]}
print(f"posthog variant={mode} Py{sys.version.split()[0]} torch={torch.__version__} onnxruntime={dists.get('onnxruntime')} dists={len(dists)}")
assert sys.version_info[:2] == (3, 14)
assert "django" in dists
expect_cpu = os.environ.get("EXPECT_TORCH_CPU")
if expect_cpu == "1":
    assert "+cpu" in torch.__version__, f"expected CPU torch, got {torch.__version__}"
    assert "onnxruntime" in dists, "expected onnxruntime in inbox-ranking"
elif expect_cpu == "0":
    assert "+cpu" not in torch.__version__, f"expected non-CPU torch, got {torch.__version__}"
