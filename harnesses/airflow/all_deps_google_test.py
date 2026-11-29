import importlib
import importlib.metadata

dists = sorted(
    (d.metadata["Name"], d.version)
    for d in importlib.metadata.distributions()
    if d.metadata["Name"]
)
print(f"airflow_google installed distributions: {len(dists)}")
assert len(dists) >= 100, f"expected >=100 distributions, got {len(dists)}"

# Heavily stresses PEP 420 / pkgutil / pkg_resources google.* namespace packages (#480)
MODULES = [
    "google.api_core",
    "google.auth",
    "google.cloud.bigquery",
    "google.cloud.bigtable",
    "google.cloud.compute_v1",
    "google.cloud.dataproc_v1",
    "google.cloud.kms_v1",
    "google.cloud.logging",
    "google.cloud.pubsub_v1",
    "google.cloud.secretmanager",
    "google.cloud.spanner_v1",
    "google.cloud.storage",
    "google.protobuf",
    "googleapiclient.discovery",
    "grpc",
    "proto",
]
for mod in MODULES:
    m = importlib.import_module(mod)
    print(f"  OK {mod}: {getattr(m, '__file__', '<ns>')}")
