import importlib.metadata as md, os
import black, isort, pydantic

bv = md.version("black")
iv = md.version("isort")
print(f"dcg OK: black={bv}, isort={iv}, pydantic={pydantic.__version__}")
exp_b = os.environ.get("EXPECT_BLACK")
exp_i = os.environ.get("EXPECT_ISORT")
assert exp_b or exp_i, "at least one of EXPECT_BLACK or EXPECT_ISORT must be set"
if exp_b:
    assert bv.startswith(exp_b), f"expected black {exp_b}*, got {bv}"
if exp_i:
    assert iv.startswith(exp_i), f"expected isort {exp_i}*, got {iv}"
