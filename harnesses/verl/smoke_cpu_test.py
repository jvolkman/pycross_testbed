import importlib.metadata as md
import antlr4, numpy, pylatexenc, torch

dists = list(md.distributions())
megatron_ver = md.version("megatron-core")
print(f"verl cpu OK: torch={torch.__version__}, numpy={numpy.__version__}, megatron-core={megatron_ver}, dists={len(dists)}")
assert "+cpu" in torch.__version__, f"expected CPU torch, got {torch.__version__}"
assert len(dists) >= 100
