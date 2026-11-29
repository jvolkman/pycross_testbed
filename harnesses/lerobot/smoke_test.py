import importlib.metadata as md
import draccus, einops, gymnasium, huggingface_hub, numpy, safetensors, torch, torchvision

t = torch.tensor([1.0, 2.0, 3.0])
assert float(t.sum()) == 6.0
dists = list(md.distributions())
print(f"lerobot smoke OK: torch={torch.__version__}, numpy={numpy.__version__}, gymnasium={gymnasium.__version__}, dists={len(dists)}")
