import importlib.util
import os
import torch

expect = os.environ.get("EXPECT", "default")
has_fastapi = importlib.util.find_spec("fastapi") is not None
fastapi_ver = None
if has_fastapi:
    import fastapi
    fastapi_ver = fastapi.__version__
print(f"verl variants ({expect}) OK: torch={torch.__version__}, fastapi={fastapi_ver}")
exp_torch = os.environ.get("EXPECT_TORCH")
if exp_torch:
    assert exp_torch in torch.__version__, f"expected torch containing {exp_torch!r}, got {torch.__version__}"
exp_fastapi = os.environ.get("EXPECT_FASTAPI")
if exp_fastapi == "absent":
    assert not has_fastapi, f"expected fastapi absent, got {fastapi_ver}"
elif exp_fastapi:
    assert fastapi_ver and fastapi_ver.startswith(exp_fastapi), f"expected fastapi {exp_fastapi}*, got {fastapi_ver}"
