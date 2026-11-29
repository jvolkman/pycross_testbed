import importlib.metadata
import hdfs

assert importlib.metadata.version("hdfs")
print("OK sdist hdfs:", importlib.metadata.version("hdfs"), hdfs.__file__)
