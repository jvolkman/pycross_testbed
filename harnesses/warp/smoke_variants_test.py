import importlib.metadata as md
import os
import numpy, psutil, torch

expect = os.environ["EXPECT"]
exp_torch = os.environ["EXPECT_TORCH"]
exp_rmm = os.environ["EXPECT_RMM"]

dists = {d.metadata["Name"].lower(): d.version for d in md.distributions() if d.metadata["Name"]}
has_rmm = "rmm-cu13" in dists
print(
    f"warp variants ({expect}) OK: torch={torch.__version__}, "
    f"rmm-cu13={dists.get('rmm-cu13')}, numpy={numpy.__version__}, psutil={psutil.__version__}"
)
assert exp_torch in torch.__version__, f"expected torch containing {exp_torch!r}, got {torch.__version__}"
if exp_rmm == "present":
    assert has_rmm, f"expected rmm-cu13 present under group_tests-cu13, dists={sorted(dists)}"
elif exp_rmm == "absent":
    assert not has_rmm, f"expected rmm-cu13 absent under {expect}, got {dists.get('rmm-cu13')}"
else:
    raise AssertionError(f"invalid EXPECT_RMM={exp_rmm!r}")
