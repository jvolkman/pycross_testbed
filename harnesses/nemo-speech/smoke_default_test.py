import importlib.metadata as md
import huggingface_hub, numpy, onnx, sklearn, tensorboard, torch

dists = list(md.distributions())
print(f"nemo-speech default OK: torch={torch.__version__}, numpy={numpy.__version__}, dists={len(dists)}")
assert numpy.__version__.startswith("2.4."), f"expected numpy 2.4.*, got {numpy.__version__}"
assert len(dists) >= 35
