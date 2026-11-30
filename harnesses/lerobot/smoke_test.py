import importlib.metadata as md
import draccus, einops, gymnasium, huggingface_hub, numpy, safetensors, torch, torchvision

assert torch.__version__ == "2.15.0+cu132", f"expected torch 2.15.0+cu132, got {torch.__version__}"
t = torch.tensor([1.0, 2.0, 3.0])
assert float(t.sum()) == 6.0
dists = list(md.distributions())
print(f"lerobot smoke OK: torch={torch.__version__}, numpy={numpy.__version__}, gymnasium={gymnasium.__version__}, dists={len(dists)}")
assert len(dists) >= 55, f"expected >=55 dists, got {len(dists)}"
