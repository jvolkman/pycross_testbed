import importlib.metadata as md
import os
import openai

exp = os.environ["EXPECT_OPENAI"]
v = md.version("openai")
print(f"airflow common-ai variants openai={v} file={openai.__file__}")
assert v == exp, f"expected openai=={exp}, got {v}"
