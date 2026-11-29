import importlib.metadata as md
import antlr4, langdetect, pylatexenc

EXPECTED_SDISTS = [
    "antlr4-python3-runtime",
    "ibm-cos-sdk",
    "ibm-cos-sdk-core",
    "ibm-cos-sdk-s3transfer",
    "langdetect",
    "openai-whisper",
    "pylatexenc",
    "pysher",
]

versions = {pkg: md.version(pkg) for pkg in EXPECTED_SDISTS}
print(f"crewAI 8/8 sdists OK: {versions}")
