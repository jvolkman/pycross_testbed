import importlib.metadata as md
import pycosat
from word2number import w2n

EXPECTED_SDISTS = [
    "cellpylib",
    "csscompressor",
    "jsmin",
    "pycosat",
    "rouge-score",
    "sqlitedict",
    "word2number",
    "zss",
]

versions = {pkg: md.version(pkg) for pkg in EXPECTED_SDISTS}
assert pycosat.solve([[1, -5, 4], [-1, 5, 3, 4], [-3, -4]]) is not None
assert w2n.word_to_num("forty two") == 42
print(f"marin 8/8 PyPI sdists OK: {versions}")
