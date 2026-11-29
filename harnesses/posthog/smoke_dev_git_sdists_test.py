import importlib.metadata as md
import flameprof
import infi.clickhouse_orm
import lzstring

print(
    f"posthog 4/5 sdists OK: "
    f"bingads={md.version('bingads')}, "
    f"flameprof={md.version('flameprof')}, "
    f"infi.clickhouse_orm={md.version('infi.clickhouse_orm')}, "
    f"lzstring={md.version('lzstring')}"
)
