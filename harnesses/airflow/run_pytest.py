import sys
import pytest

sys.exit(pytest.main(["-q", "--tb=short"] + sys.argv[1:]))
