import importlib
import importlib.metadata

dists = sorted(
    (d.metadata["Name"], d.version)
    for d in importlib.metadata.distributions()
    if d.metadata["Name"]
)
print(f"airflow_amazon installed distributions: {len(dists)}")
assert len(dists) >= 50, f"expected >=50 distributions, got {len(dists)}"

MODULES = [
    "boto3",
    "botocore",
    "jmespath",
    "watchtower",
    "redshift_connector",
    "inflection",
    "jsonpath_ng",
]
for mod in MODULES:
    m = importlib.import_module(mod)
    print(f"  OK {mod}: {getattr(m, '__file__', '<ns>')}")
