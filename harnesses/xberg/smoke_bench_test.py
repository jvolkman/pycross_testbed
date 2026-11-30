import importlib
import importlib.metadata as md
import os

mod_name = os.environ["EXPECT_MODULE"]
mod = importlib.import_module(mod_name)
dists = list(md.distributions())
print(f"xberg bench ({mod_name}) OK: module={mod.__file__}, dists={len(dists)}")
assert len(dists) >= 10
