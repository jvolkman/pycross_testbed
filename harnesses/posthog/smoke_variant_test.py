import importlib.metadata as md
import os
import sys
import torch

mode = os.environ["POSTHOG_VARIANT"]
expect_cpu = os.environ["EXPECT_TORCH_CPU"]
expect_onnx = os.environ["EXPECT_ONNX"]

dists = {d.metadata["Name"].lower(): d.version for d in md.distributions() if d.metadata["Name"]}
print(
    f"posthog variant={mode} Py{sys.version.split()[0]} "
    f"torch={torch.__version__} onnx={dists.get('onnx')} dists={len(dists)}"
)
assert sys.version_info[:2] == (3, 14)
assert "django" in dists
if expect_cpu == "1":
    assert "+cpu" in torch.__version__, f"expected CPU torch, got {torch.__version__}"
elif expect_cpu == "0":
    assert "+cpu" not in torch.__version__, f"expected non-CPU torch, got {torch.__version__}"
else:
    raise AssertionError(f"invalid EXPECT_TORCH_CPU={expect_cpu!r}")

if expect_onnx == "1":
    assert "onnx" in dists, "expected inbox-ranking-only onnx package"
elif expect_onnx == "0":
    assert "onnx" not in dists, f"did not expect onnx in {mode}"
else:
    raise AssertionError(f"invalid EXPECT_ONNX={expect_onnx!r}")
