import importlib
import importlib.metadata

dists = sorted(
    (d.metadata["Name"], d.version)
    for d in importlib.metadata.distributions()
    if d.metadata["Name"]
)
print(f"marin_iris_test installed distributions: {len(dists)}")
assert len(dists) >= 80, f"expected >=80 distributions, got {len(dists)}"

MODULES = [
    "click",
    "cloudpickle",
    "cryptography",
    "fsspec",
    "gcsfs",
    "google.auth",
    "google.cloud.tpu_v2",
    "grpc",
    "httpx",
    "jax",
    "jwt",
    "kubernetes",
    "numpy",
    "pydantic",
    "pytest",
    "s3fs",
    "sqlalchemy",
    "starlette",
    "uvicorn",
    "yaml",
    "zstandard",
]
for mod in MODULES:
    m = importlib.import_module(mod)
    print(f"  OK {mod}: {getattr(m, '__file__', '<namespace>')}")
