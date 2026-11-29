import importlib.metadata as md
import hdfs

EXPECTED_SDISTS = [
    "alibabacloud-credentials",
    "alibabacloud-endpoint-util",
    "alibabacloud-tea",
    "alibabacloud-tea-openapi",
    "atlasclient",
    "docopt",
    "google-apitools",
    "hdfs",
    "kylinpy",
    "pure-sasl",
    "pydruid",
    "pyhive",
    "pyspark",
    "pyspark-client",
    "pytest-timeouts",
]

versions = {pkg: md.version(pkg) for pkg in EXPECTED_SDISTS}
print(f"OK airflow 15 sdists: {versions} hdfs={hdfs.__file__}")
