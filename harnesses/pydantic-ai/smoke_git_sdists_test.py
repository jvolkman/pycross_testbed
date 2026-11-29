import importlib.metadata as md
import forbiddenfruit

print(
    f"pydantic-ai sdists OK: "
    f"forbiddenfruit={md.version('forbiddenfruit')}, "
    f"strict-no-cover={md.version('strict-no-cover')}"
)
