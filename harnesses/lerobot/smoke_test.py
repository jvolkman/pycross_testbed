import importlib.metadata as md
import numpy, torch, huggingface_hub, datasets, einops

t = torch.tensor([1.0, 2.0, 3.0])
assert float(t.sum()) == 6.0
dists = list(md.distributions())
print(f"lerobot smoke OK: torch={torch.__version__}, numpy={numpy.__version__}, datasets={datasets.__version__}, dists={len(dists)}")
