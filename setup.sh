#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

usage() {
  cat <<'EOF'
Usage: ./setup.sh [OPTIONS] [REPO...]

Shallow-clone pinned upstream repositories into checkouts/<repo>/ and overlay
the Bazel harness files from harnesses/<repo>/.

With no REPO arguments, sets up all repositories listed in manifest.json.

Options:
  --overlay-only   Skip git fetch/checkout; only sync harnesses/ into existing checkouts/
  --reset          Reset existing checkout to its pinned commit before overlaying
  --list           List repositories in manifest.json and exit
  -h, --help       Show this help
EOF
}

OVERLAY_ONLY=0
RESET=0
LIST_ONLY=0
SELECTED=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --overlay-only)
      OVERLAY_ONLY=1
      shift
      ;;
    --reset)
      RESET=1
      shift
      ;;
    --list)
      LIST_ONLY=1
      shift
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

python3 - "$SCRIPT_DIR" "$OVERLAY_ONLY" "$RESET" "$LIST_ONLY" "${SELECTED[@]}" <<'PY'
import json, pathlib, shutil, subprocess, sys

root = pathlib.Path(sys.argv[1])
overlay_only = sys.argv[2] == "1"
reset = sys.argv[3] == "1"
list_only = sys.argv[4] == "1"
selected = sys.argv[5:]

manifest = json.loads((root / "manifest.json").read_text())
repos_by_name = {r["name"]: r for r in manifest["repos"]}

if list_only:
    for r in manifest["repos"]:
        print(f"{r['name']:24s} [{r['status']:7s}] {r['format']:6s} py{r['python']} {r['url']} @ {r['commit'][:10]}")
    sys.exit(0)

if selected:
    missing = [n for n in selected if n not in repos_by_name]
    if missing:
        sys.exit(f"error: unknown repo(s): {', '.join(missing)}")
    targets = [repos_by_name[n] for n in selected]
else:
    targets = manifest["repos"]

checkouts = root / "checkouts"
harnesses = root / "harnesses"
checkouts.mkdir(exist_ok=True)
OVERLAY_MANIFEST = ".pycross_testbed_overlay"


def run(cmd, cwd=None):
    subprocess.run(cmd, cwd=cwd, check=True)


def clean_stale_overlays(checkout_dir: pathlib.Path, new_relpaths: set[str]) -> int:
    manifest_file = checkout_dir / OVERLAY_MANIFEST
    if not manifest_file.is_file():
        return 0
    old_relpaths = {line.strip() for line in manifest_file.read_text().splitlines() if line.strip()}
    removed = 0
    for rel in sorted(old_relpaths - new_relpaths):
        p = checkout_dir / rel
        if p.is_file() or p.is_symlink():
            p.unlink()
            removed += 1
            # Prune empty parent directories created only for stale overlays.
            parent = p.parent
            while parent != checkout_dir and parent.is_dir():
                try:
                    parent.rmdir()
                except OSError:
                    break
                parent = parent.parent
    return removed


for r in targets:
    name = r["name"]
    url = r["url"]
    commit = r["commit"]
    checkout_dir = checkouts / name
    harness_dir = harnesses / name

    if not overlay_only:
        if not (checkout_dir / ".git").exists():
            print(f"[{name}] cloning {url} @ {commit[:10]}...")
            checkout_dir.mkdir(parents=True, exist_ok=True)
            run(["git", "init", "-q"], cwd=checkout_dir)
            run(["git", "remote", "add", "origin", url], cwd=checkout_dir)
            run(["git", "fetch", "--depth", "1", "origin", commit], cwd=checkout_dir)
            run(["git", "checkout", "-q", "FETCH_HEAD"], cwd=checkout_dir)
        else:
            head = subprocess.check_output(
                ["git", "-C", str(checkout_dir), "rev-parse", "HEAD"], text=True
            ).strip()
            if head != commit or reset:
                print(f"[{name}] syncing checkout to {commit[:10]}...")
                run(["git", "fetch", "--depth", "1", "origin", commit], cwd=checkout_dir)
                run(["git", "checkout", "-q", "--force", "FETCH_HEAD"], cwd=checkout_dir)
                run(["git", "clean", "-fdx", "-q"], cwd=checkout_dir)
            else:
                print(f"[{name}] checkout already at {commit[:10]}")
    else:
        if not checkout_dir.is_dir():
            sys.exit(f"error: checkout missing for '{name}' (run ./setup.sh {name} first)")

    # Overlay harness files and track overlaid paths to prune stale ones later.
    overlaid: set[str] = set()
    count = 0
    for src in sorted(harness_dir.rglob("*")):
        if not src.is_file():
            continue
        rel = src.relative_to(harness_dir)
        dst = checkout_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        overlaid.add(rel.as_posix())
        count += 1

    # Overlay shared parity helpers into checkouts/<repo>/_parity/ for uv repos.
    parity_dir = root / "parity"
    if r.get("format") == "uv" and parity_dir.is_dir():
        for src in sorted(parity_dir.rglob("*")):
            if not src.is_file():
                continue
            rel = pathlib.Path("_parity") / src.relative_to(parity_dir)
            dst = checkout_dir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            overlaid.add(rel.as_posix())
            count += 1

    # Apply any intra-repo copies declared in manifest.json
    for cp in r.get("copies", []):
        src = checkout_dir / cp["from"]
        dst = checkout_dir / cp["to"]
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        overlaid.add(pathlib.Path(cp["to"]).as_posix())

    removed = clean_stale_overlays(checkout_dir, overlaid)
    (checkout_dir / OVERLAY_MANIFEST).write_text("\n".join(sorted(overlaid)) + "\n")

    msg = f"[{name}] overlaid {count} harness file(s)"
    if removed:
        msg += f" (removed {removed} stale)"
    print(msg)
PY
