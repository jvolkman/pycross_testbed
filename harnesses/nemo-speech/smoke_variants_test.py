import importlib.metadata as md
import os
import numpy, onnx, setuptools, torch

expect = os.environ["EXPECT"]
exp_torch = os.environ["EXPECT_TORCH"]
exp_st = os.environ["EXPECT_SETUPTOOLS"]

st_ver = md.version("setuptools")
print(
    f"nemo-speech variants ({expect}) OK: torch={torch.__version__}, "
    f"setuptools={st_ver}, numpy={numpy.__version__}, onnx={onnx.__version__}"
)
assert exp_torch in torch.__version__, f"expected torch containing {exp_torch!r}, got {torch.__version__}"
assert st_ver.startswith(exp_st), f"expected setuptools {exp_st}*, got {st_ver}"
