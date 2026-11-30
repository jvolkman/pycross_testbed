import importlib.util
import os
import torch

expect = os.environ["EXPECT"]
exp_torch = os.environ["EXPECT_TORCH"]
exp_fastapi = os.environ["EXPECT_FASTAPI"]

has_fastapi = importlib.util.find_spec("fastapi") is not None
fastapi_ver = None
if has_fastapi:
    import fastapi
    fastapi_ver = fastapi.__version__
print(f"verl variants ({expect}) OK: torch={torch.__version__}, fastapi={fastapi_ver}")
assert torch.__version__ == exp_torch, f"expected torch=={exp_torch!r}, got {torch.__version__!r}"
if exp_fastapi == "absent":
    assert not has_fastapi, f"expected fastapi absent, got {fastapi_ver}"
else:
    assert fastapi_ver and fastapi_ver.startswith(exp_fastapi), (
        f"expected fastapi {exp_fastapi}*, got {fastapi_ver}"
    )
