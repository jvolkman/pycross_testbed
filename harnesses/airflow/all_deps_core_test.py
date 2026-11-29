import importlib
import importlib.metadata

dists = sorted(
    (d.metadata["Name"], d.version)
    for d in importlib.metadata.distributions()
    if d.metadata["Name"]
)
print(f"airflow_core installed distributions: {len(dists)}")
assert len(dists) >= 60, f"expected >=60 distributions, got {len(dists)}"

MODULES = [
    "alembic",
    "anyio",
    "attrs",
    "cryptography",
    "fastapi",
    "httpx",
    "jinja2",
    "jsonschema",
    "opentelemetry.trace",
    "packaging",
    "pendulum",
    "psutil",
    "pydantic",
    "rich",
    "sqlalchemy",
    "structlog",
    "tenacity",
    "uvicorn",
    "yaml",
]
for mod in MODULES:
    m = importlib.import_module(mod)
    print(f"  OK {mod}: {getattr(m, '__file__', '<ns>')}")
