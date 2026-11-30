import importlib.metadata as md
import os
import re
import django, rest_framework, celery, jinja2, netaddr, yaml, cryptography


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


dists = {norm(d.metadata["Name"]): d.version for d in md.distributions() if d.metadata["Name"]}
expect_dev = os.environ["EXPECT_DEV"] == "1"

if expect_dev:
    import coverage, factory, faker
    assert "factory-boy" in dists and "coverage" in dists and "faker" in dists
    assert len(dists) >= 155, f"expected >=155 dev dists, got {len(dists)}"
else:
    assert "factory-boy" not in dists, "main group should not pull dev factory-boy"
    assert "coverage" not in dists, "main group should not pull testing coverage"
    assert len(dists) >= 120, f"expected >=120 main dists, got {len(dists)}"

print(
    f"nautobot (poetry) smoke OK (dev={expect_dev}): "
    f"django={django.__version__}, celery={celery.__version__}, dists={len(dists)}"
)
