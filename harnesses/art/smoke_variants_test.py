import os
import openai, pydantic, requests
print(f"art variants ({os.environ.get('EXPECT', 'default')}) OK: openai={openai.__version__}, pydantic={pydantic.__version__}")
