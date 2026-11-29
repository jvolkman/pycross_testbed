import os
import numpy, onnx, sklearn

expect = os.environ.get("EXPECT", "default")
print(f"nemo-speech variants ({expect}) OK: numpy={numpy.__version__}, onnx={onnx.__version__}")
exp_np = os.environ.get("EXPECT_NUMPY")
if exp_np:
    assert numpy.__version__.startswith(exp_np), f"expected numpy {exp_np}*, got {numpy.__version__}"
