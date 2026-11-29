import importlib.metadata as md
import braceexpand, einops, librosa, numpy, sacrebleu, scipy

dists = list(md.distributions())
print(f"nemo-speech asr-only OK: librosa={librosa.__version__}, numpy={numpy.__version__}, dists={len(dists)}")
assert len(dists) >= 60
