import sys, types, pytest
m = types.ModuleType("pdm.__version__")
m.__version__ = "2.24.0.dev0"
sys.modules["pdm.__version__"] = m
sys.exit(pytest.main(sys.argv[1:]))
