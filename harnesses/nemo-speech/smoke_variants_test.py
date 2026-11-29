import importlib.metadata as md
import os
import numpy, onnx, setuptools, torch

expect = os.environ.get("EXPECT", "default")
st_ver = md.version("setuptools")
print(f"nemo-speech variants ({expect}) OK: torch={torch.__version__}, setuptools={st_ver}, numpy={numpy.__version__}, onnx={onnx.__version__}")
exp_torch = os.environ.get("EXPECT_TORCH")
if exp_torch:
    assert exp_torch in torch.__version__, f"expected torch containing {exp_torch!r}, got {torch.__version__}"
exp_st = os.environ.get("EXPECT_SETUPTOOLS")
if exp_st:
    assert st_ver.startswith(exp_st), f"expected setuptools {exp_st}*, got {st_ver}"
