import importlib.metadata as md
import os
import openai

v = md.version("openai")
print(f"airflow common-ai variants openai={v} file={openai.__file__}")
exp = os.environ.get("EXPECT_OPENAI")
if exp:
    assert v == exp, f"expected openai=={exp}, got {v}"
