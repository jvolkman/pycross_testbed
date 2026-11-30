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
import json, pathlib, subprocess, sys, tempfile, time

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


def check_bep(bep_path: pathlib.Path) -> tuple[bool, str]:
    """Verify BEP events: >=1 passed test, 0 non-passing tests, 0 skipped targets."""
    if not bep_path.exists():
        return False, "missing BEP JSON output"
    passed = 0
    bad_tests = []
    skipped_targets = []
    for line in bep_path.read_text().splitlines():
        if not line.strip():
            continue
        ev = json.loads(line)
        if "testSummary" in ev:
            label = ev.get("id", {}).get("testSummary", {}).get("label", "<unknown>")
            status = ev["testSummary"].get("overallStatus", "")
            if status == "PASSED":
                passed += 1
            else:
                bad_tests.append(f"{label}={status}")
        if "aborted" in ev and ev["aborted"].get("reason") == "SKIPPED":
            tid = ev.get("id", {})
            label = (
                tid.get("targetCompleted", {}).get("label")
                or tid.get("targetConfigured", {}).get("label")
                or str(tid)
            )
            skipped_targets.append(label)
    if skipped_targets:
        return False, f"skipped target(s): {', '.join(skipped_targets)}"
    if bad_tests:
        return False, f"non-passing test(s): {', '.join(bad_tests)}"
    if passed == 0:
        return False, "0 tests ran"
    return True, f"{passed} passed"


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
    cmds = [
        ("base", ["bazel", "test", "--config=venvs", "--config=fail_exec", *extra_flags, "//..."]),
    ]
    for i, extra in enumerate(r.get("extra_tests", []), 1):
        cmds.append((
            f"extra[{i}]",
            ["bazel", "test", "--config=venvs", "--config=fail_exec", *extra_flags, *extra],
        ))

    failed_legs = []
    total_passed = 0
    for leg, cmd in cmds:
        with tempfile.NamedTemporaryFile(suffix=".bep.json", delete=False) as tf:
            bep_path = pathlib.Path(tf.name)
        try:
            full_cmd = [*cmd[:2], f"--build_event_json_file={bep_path}", *cmd[2:]]
            proc = subprocess.run(full_cmd, cwd=checkout_dir)
            bep_ok, bep_msg = check_bep(bep_path)
            if proc.returncode != 0:
                failed_legs.append(f"{leg} (rc={proc.returncode})")
            elif not bep_ok:
                print(f"ERROR [{name} {leg}]: {bep_msg}", file=sys.stderr, flush=True)
                failed_legs.append(f"{leg} ({bep_msg})")
            else:
                total_passed += int(bep_msg.split()[0])
        finally:
            bep_path.unlink(missing_ok=True)

    elapsed = int(round(time.monotonic() - t0))
    ok = not failed_legs
    status = "PASS" if ok else "FAIL"
    detail = f"{total_passed} tests" if ok else "; ".join(failed_legs)
    if not ok:
        failures += 1
    results.append((status, name, elapsed, detail))

print("")
print("=" * 20 + " Testbed Summary " + "=" * 20)
for status, name, elapsed, detail in results:
    print(f"  {status:4s} | {name:24s} | {elapsed:4d}s | {detail}")
print("=" * 57)
print(f"Total: {len(results)} | Failed: {failures}")
sys.exit(1 if failures else 0)
PY
