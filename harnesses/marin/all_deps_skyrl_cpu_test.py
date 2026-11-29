import importlib
import importlib.metadata

dists = sorted(
    (d.metadata["Name"], d.version)
    for d in importlib.metadata.distributions()
    if d.metadata["Name"]
)
print(f"skyrl_cpu installed distributions: {len(dists)}")
assert len(dists) >= 80, f"expected >=80 distributions, got {len(dists)}"

MODULES = [
    "numpy",
    "pydantic",
    "sympy",
    "torch",
    "transformers",
    "datasets",
    "yaml",
    "tokenizers",
    "huggingface_hub",
    "fsspec",
]
for mod in MODULES:
    m = importlib.import_module(mod)
    print(f"  OK {mod}: {getattr(m, '__version__', getattr(m, '__file__', '<ns>'))}")

t = importlib.import_module("torch")
x = t.tensor([1.0, 2.0, 3.0])
assert float(x.sum()) == 6.0
print("  OK torch CPU tensor sum:", float(x.sum()))
