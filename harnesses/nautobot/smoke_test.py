import importlib.metadata as md
import django, rest_framework, celery, jinja2, netaddr, yaml, cryptography
dists = list(md.distributions())
print(f"nautobot (poetry) smoke OK: django={django.__version__}, celery={celery.__version__}, dists={len(dists)}")
assert len(dists) >= 15
