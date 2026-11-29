import os
import docling_core, fastapi, httpx, pydantic

expect = os.environ.get("EXPECT", "default")
print(f"docling-serve variants ({expect}) OK: fastapi={fastapi.__version__}, pydantic={pydantic.__version__}")
