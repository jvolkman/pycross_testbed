import importlib.metadata as md
import mkdocstrings
import mkdocstrings_handlers.python

dists = {d.metadata["Name"].lower(): d.version for d in md.distributions() if d.metadata["Name"]}
assert "mkdocstrings" in dists and "mkdocstrings-python" in dists, (
    f"expected mkdocstrings+mkdocstrings-python, got {sorted(dists)}"
)
assert "datasets" not in dists, "isolated mkdocstrings[python] test should not pull datasets"
print(
    f"argilla mkdocstrings[python] isolated OK: "
    f"mkdocstrings={dists['mkdocstrings']}, mkdocstrings-python={dists['mkdocstrings-python']}, "
    f"dists={len(dists)}"
)
