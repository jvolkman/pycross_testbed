import os
import numpy

expect = os.environ["EXPECT"]
exp_np = os.environ["EXPECT_NUMPY"]
print(f"xberg bench variants ({expect}) OK: numpy={numpy.__version__}")
assert numpy.__version__.startswith(exp_np), f"expected numpy {exp_np}*, got {numpy.__version__}"
