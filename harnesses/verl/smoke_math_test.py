import importlib.metadata as md
import antlr4, pylatexenc, torch

dists = sorted(d.metadata["Name"].lower() for d in md.distributions() if d.metadata["Name"])
print(f"verl math OK: torch={torch.__version__}, dists={len(dists)} sample={dists[:10]}")
assert "+cu130" in torch.__version__, f"expected cu130 torch, got {torch.__version__}"
assert len(dists) >= 100
