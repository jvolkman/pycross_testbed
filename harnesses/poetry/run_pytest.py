import pathlib, sys, tempfile, pytest

# Provide minimal dist-info for first-party poetry_src (py_library has no .dist-info).
_tmp = tempfile.mkdtemp(prefix="poetry_dist_info_")
_di = pathlib.Path(_tmp) / "poetry-2.6.0.dev0.dist-info"
_di.mkdir()
(_di / "METADATA").write_text("Metadata-Version: 2.1\nName: poetry\nVersion: 2.6.0.dev0\n")
sys.path.append(_tmp)

sys.exit(pytest.main(sys.argv[1:]))
