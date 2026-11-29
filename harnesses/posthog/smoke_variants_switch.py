import importlib.metadata as md, os, sys
dists = {d.metadata["Name"].lower(): d.version for d in md.distributions() if d.metadata["Name"]}
print(f"posthog_variants ({os.environ.get('EXPECT','?')}) Py{sys.version.split()[0]} dists={len(dists)} torch={dists.get('torch')} onnxruntime={dists.get('onnxruntime')}")
assert sys.version_info[:2] == (3, 14)
