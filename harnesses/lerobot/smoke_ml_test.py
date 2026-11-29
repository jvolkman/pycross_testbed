import importlib.metadata as md
import datasets, lancedb, pyarrow, torch, transformers

dists = list(md.distributions())
lb_ver = md.version("lerobot-lancedb")
print(
    f"lerobot ml OK: torch={torch.__version__}, transformers={transformers.__version__}, "
    f"datasets={datasets.__version__}, lancedb={lancedb.__version__}, lerobot-lancedb={lb_ver}, dists={len(dists)}"
)
assert len(dists) >= 80
