import os
import numpy, psutil
print(f"warp variants ({os.environ.get('EXPECT', 'default')}) OK: numpy={numpy.__version__}, psutil={psutil.__version__}")
