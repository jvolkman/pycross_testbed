#!/usr/bin/env bash
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

usage() {
  cat <<'EOF'
Usage: ./run_all.sh [OPTIONS] [REPO...]

Re-run Bazel test suites across the external OSS testbed repositories.
With no REPO arguments, runs all repos marked "passing" in manifest.json.

Options:
  --all                 Include repos marked "blocked" in manifest.json
  --pycross PATH        Override rules_pycross module path via --override_module
                        (also passes --lockfile_mode=off)
  --nocache             Pass --nocache_test_results to Bazel
  --no-setup            Do not run ./setup.sh before testing
  --list                List repositories in manifest.json and exit
  -h, --help            Show this help
EOF
}

INCLUDE_ALL=0
PYCROSS_PATH=""
NOCACHE=0
NO_SETUP=0
SELECTED=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --all)
      INCLUDE_ALL=1
      shift
      ;;
    --pycross)
      if [[ $# -lt 2 ]]; then
        echo "error: --pycross requires a path" >&2
        exit 2
      fi
      PYCROSS_PATH="$(cd "$2" && pwd)"
      shift 2
      ;;
    --pycross=*)
      PYCROSS_PATH="$(cd "${1#*=}" && pwd)"
      shift
      ;;
    --nocache)
      NOCACHE=1
      shift
      ;;
    --no-setup)
      NO_SETUP=1
      shift
      ;;
    --list)
      exec "${SCRIPT_DIR}/setup.sh" --list
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    -*)
      echo "error: unknown option '$1'" >&2
      usage >&2
      exit 2
      ;;
    *)
      SELECTED+=("$1")
      shift
      ;;
  esac
done

python3 - "$SCRIPT_DIR" "$INCLUDE_ALL" "$PYCROSS_PATH" "$NOCACHE" "$NO_SETUP" "${SELECTED[@]}" <<'PY'
import json, pathlib, subprocess, sys, time

root = pathlib.Path(sys.argv[1])
include_all = sys.argv[2] == "1"
pycross_path = sys.argv[3]
nocache = sys.argv[4] == "1"
no_setup = sys.argv[5] == "1"
selected = sys.argv[6:]

manifest = json.loads((root / "manifest.json").read_text())
repos_by_name = {r["name"]: r for r in manifest["repos"]}

if selected:
    missing = [n for n in selected if n not in repos_by_name]
    if missing:
        sys.exit(f"error: unknown repo(s): {', '.join(missing)}")
    targets = [repos_by_name[n] for n in selected]
elif include_all:
    targets = manifest["repos"]
else:
    targets = [r for r in manifest["repos"] if r["status"] == "passing"]

if not no_setup:
    subprocess.run(
        [str(root / "setup.sh"), *[r["name"] for r in targets]],
        check=True,
    )

extra_flags = []
if pycross_path:
    extra_flags.extend([
        f"--override_module=rules_pycross={pycross_path}",
        "--lockfile_mode=off",
    ])
if nocache:
    extra_flags.append("--nocache_test_results")

results = []
failures = 0

for r in targets:
    name = r["name"]
    checkout_dir = root / "checkouts" / name
    print("")
    print("=" * 64)
    print(f"Running testbed: {name} ({r['format']}, py{r['python']})")
    if pycross_path:
        print(f"rules_pycross override: {pycross_path}")
    print("=" * 64, flush=True)

    t0 = time.monotonic()
    ok = True
    cmds = [["bazel", "test", "--config=venvs", *extra_flags, "//..."]]
    for extra in r.get("extra_tests", []):
        cmds.append(["bazel", "test", "--config=venvs", *extra_flags, *extra])

    for cmd in cmds:
        proc = subprocess.run(cmd, cwd=checkout_dir)
        if proc.returncode != 0:
            ok = False
            break

    elapsed = int(round(time.monotonic() - t0))
    status = "PASS" if ok else "FAIL"
    if not ok:
        failures += 1
    results.append((status, name, elapsed))

print("")
print("=" * 20 + " Testbed Summary " + "=" * 20)
for status, name, elapsed in results:
    print(f"  {status:4s} | {name:14s} | {elapsed}s")
print("=" * 57)
print(f"Total: {len(results)} | Failed: {failures}")
sys.exit(1 if failures else 0)
PY
