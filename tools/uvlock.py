"""Compute what `uv` installs from a `uv.lock` without installing anything.

Adapted from aignas/rules_python_testbed (Apache 2.0). Two independent sources are
cross-checked for every `(scenario, platform, python)` cell:

* `export()` runs `uv export --frozen` and evaluates the emitted markers for the
  target PEP 508 environment (ground truth for the exact `name==version` set).
* `Lock.walk()` walks `uv.lock` directly to extract per-package dependency edges,
  root distributions, and strongly connected components (cycles).

If `walk().dists() != export_dists()`, the cell is flagged as a `harness-error`
rather than a false parity diff.
"""

from __future__ import annotations

import dataclasses
import pathlib
import re
import shlex
import shutil
import subprocess
import tomllib

from packaging.markers import Marker
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name
from packaging.version import InvalidVersion, Version

# How uv encodes `[tool.uv] conflicts` items inside `uv.lock` dependency markers, e.g.
# `extra == 'extra-9-warp-lang-torch-cu12'` or `extra != 'group-13-docling-serve-cpu'`.
_CONFLICT_MARKER = re.compile(
    r"""extra\s*(==|!=)\s*['"]((?:extra|group|project)-\d+-[^'"]+)['"]"""
)


@dataclasses.dataclass(frozen=True)
class Selection:
    """Equivalent to `uv sync` / `uv export` selection flags."""

    packages: tuple[str, ...] = ()
    all_packages: bool = False
    extras: tuple[str, ...] = ()
    all_extras: bool = False
    groups: tuple[str, ...] = ()

    @classmethod
    def from_json(cls, scenario: dict) -> Selection:
        return cls(
            packages=tuple(scenario.get("packages", ())),
            all_packages=bool(scenario.get("all_packages", False)),
            extras=tuple(scenario.get("extras", ())),
            all_extras=bool(scenario.get("all_extras", False)),
            groups=tuple(scenario.get("groups", ())),
        )

    def uv_args(self) -> list[str]:
        args = ["--no-default-groups"]
        if self.all_packages:
            args.append("--all-packages")
        for package in self.packages:
            args += ["--package", package]
        if self.all_extras:
            args.append("--all-extras")
        for extra in self.extras:
            args += ["--extra", extra]
        for group in self.groups:
            args += ["--group", group]
        return args


def canonical_version(version: str) -> str:
    try:
        return str(Version(version))
    except InvalidVersion:
        return version


def resolve_uv_cmd(override: str | None = None) -> list[str]:
    """Return a command prefix capable of parsing modern `uv.lock` files (uv >= 0.10).

    Uses `uv` directly when available and >= 0.10; otherwise falls back to `uvx uv`
    if `uvx` is installed so older system `uv` binaries do not choke on newer lock syntax.
    """
    if override:
        return shlex.split(override)
    uv_bin = shutil.which("uv")
    if uv_bin:
        proc = subprocess.run([uv_bin, "--version"], capture_output=True, text=True, check=False)
        if proc.returncode == 0:
            m = re.search(r"uv\s+(\d+)\.(\d+)", proc.stdout)
            if m and (int(m.group(1)), int(m.group(2))) >= (0, 10):
                return [uv_bin]
    uvx_bin = shutil.which("uvx")
    if uvx_bin:
        # Resolve the cached uv binary once so each export invocation avoids uvx startup overhead.
        probe = subprocess.run(
            [uvx_bin, "--from", "uv", "python3", "-c", "import shutil; print(shutil.which('uv') or '')"],
            capture_output=True,
            text=True,
            check=False,
        )
        resolved = probe.stdout.strip().splitlines()[-1] if probe.stdout.strip() else ""
        if probe.returncode == 0 and resolved and pathlib.Path(resolved).is_file():
            return [resolved]
        return [uvx_bin, "uv"]
    if uv_bin:
        return [uv_bin]
    raise RuntimeError("Neither `uv` nor `uvx` found on PATH")


def evaluate(marker: str, env: dict[str, str], conflict_items: set[str] | tuple[str, ...] = ()) -> bool:
    """Evaluate a `uv.lock` marker string for a PEP 508 environment and conflict selection."""
    if not marker:
        return True

    def _conflict(match: re.Match[str]) -> str:
        enabled = match.group(2) in conflict_items
        if match.group(1) == "!=":
            enabled = not enabled
        return "python_version >= '0'" if enabled else "python_version < '0'"

    rewritten = _CONFLICT_MARKER.sub(_conflict, marker)
    return Marker(rewritten).evaluate(env | {"extra": ""})


class Lock:
    """A parsed `uv.lock`."""

    def __init__(self, path: pathlib.Path | str):
        self.path = pathlib.Path(path)
        self.data = tomllib.loads(self.path.read_text())
        self.packages = self.data["package"]
        self.by_name: dict[str, list[dict]] = {}
        for pkg in self.packages:
            self.by_name.setdefault(canonicalize_name(pkg["name"]), []).append(pkg)
        self.conflicts = self.data.get("conflicts", [])

    @staticmethod
    def is_member(pkg: dict) -> bool:
        """Workspace members and other local projects are not external distributions."""
        source = pkg.get("source", {})
        return bool({"editable", "virtual", "directory"} & set(source))

    def members(self) -> list[dict]:
        return [p for p in self.packages if self.is_member(p)]

    def root(self) -> dict | None:
        for pkg in self.members():
            source = pkg["source"]
            if source.get("editable", source.get("virtual")) == ".":
                return pkg
        return None

    def find(self, dep: dict) -> dict:
        candidates = self.by_name.get(canonicalize_name(dep["name"]), [])
        if "version" in dep:
            candidates = [p for p in candidates if p.get("version") == dep["version"]]
        if "source" in dep:
            candidates = [p for p in candidates if p.get("source") == dep["source"]]
        if len(candidates) != 1:
            raise ValueError(f"{self.path}: edge {dep} matched {len(candidates)} packages")
        return candidates[0]

    def _roots(self, selection: Selection) -> list[dict]:
        if selection.all_packages:
            return self.members()
        if selection.packages:
            wanted = {canonicalize_name(p) for p in selection.packages}
            return [p for p in self.members() if canonicalize_name(p["name"]) in wanted]
        root = self.root()
        if root is None:
            raise ValueError(f"{self.path}: no root project, specify `packages`")
        return [root]

    @staticmethod
    def _extras(pkg: dict, selection: Selection) -> list[str]:
        available = pkg.get("optional-dependencies", {})
        if selection.all_extras:
            return sorted(available)
        wanted = {canonicalize_name(e) for e in selection.extras}
        return [e for e in available if canonicalize_name(e) in wanted]

    @staticmethod
    def _groups(pkg: dict, selection: Selection) -> list[str]:
        available = pkg.get("dev-dependencies", {})
        wanted = {canonicalize_name(g) for g in selection.groups}
        return [g for g in available if canonicalize_name(g) in wanted]

    def conflict_items(self, selection: Selection) -> set[str]:
        roots = self._roots(selection)
        items: set[str] = set()
        for pkg in roots:
            name = pkg["name"]
            items.add(f"project-{len(name)}-{name}")
            for extra in self._extras(pkg, selection):
                items.add(f"extra-{len(name)}-{name}-{extra}")
            for group in self._groups(pkg, selection):
                items.add(f"group-{len(name)}-{name}-{group}")
        return items

    def walk(self, selection: Selection, env: dict[str, str]) -> Graph:
        """Walk the lockfile from `selection` under `env` and return a `Graph`."""
        conflict_items = self.conflict_items(selection)
        graph = Graph()
        seen: set[tuple[int, tuple[str, str] | None]] = set()
        queue: list[tuple[dict, tuple[str, str] | None]] = []

        def _visit(pkg: dict, table: tuple[str, str] | None) -> None:
            key = (id(pkg), table)
            if key not in seen:
                seen.add(key)
                queue.append((pkg, table))

        def _table(pkg: dict, table: tuple[str, str] | None) -> list[dict]:
            if table is None:
                return pkg.get("dependencies", [])
            kind, name = table
            if kind == "extra":
                return pkg.get("optional-dependencies", {}).get(name, [])
            return pkg.get("dev-dependencies", {}).get(name, [])

        for root in self._roots(selection):
            _visit(root, None)
            for extra in self._extras(root, selection):
                _visit(root, ("extra", extra))
            for group in self._groups(root, selection):
                _visit(root, ("group", group))

        while queue:
            pkg, table = queue.pop()
            graph.add_node(pkg)
            for dep in _table(pkg, table):
                if not evaluate(dep.get("marker", ""), env, conflict_items):
                    continue
                target = self.find(dep)
                _visit(target, None)
                for extra in dep.get("extra", []):
                    # Match canonicalized extra name against target's optional-dependencies.
                    target_opt = target.get("optional-dependencies", {})
                    if extra in target_opt:
                        _visit(target, ("extra", extra))
                    else:
                        canon_extra = canonicalize_name(extra)
                        for avail in target_opt:
                            if canonicalize_name(avail) == canon_extra:
                                _visit(target, ("extra", avail))
                                break
                graph.add_edge(pkg, target)
        return graph


def dist_id(pkg: dict) -> str:
    return f"{canonicalize_name(pkg['name'])}=={canonical_version(pkg['version'])}"


class Graph:
    """Distributions and edges reachable from a selection (expanding through workspace members)."""

    def __init__(self) -> None:
        self._edges: dict[int, set[int]] = {}
        self._pkgs: dict[int, dict] = {}

    def add_node(self, pkg: dict) -> None:
        self._pkgs[id(pkg)] = pkg

    def add_edge(self, src: dict, dst: dict) -> None:
        self.add_node(src)
        self.add_node(dst)
        self._edges.setdefault(id(src), set()).add(id(dst))

    def _expand(self, pkg_id: int) -> set[str]:
        result: set[str] = set()
        seen: set[int] = set()
        stack = [pkg_id]
        while stack:
            current = stack.pop()
            for dst in self._edges.get(current, ()):
                if dst in seen:
                    continue
                seen.add(dst)
                if Lock.is_member(self._pkgs[dst]):
                    stack.append(dst)
                else:
                    result.add(dist_id(self._pkgs[dst]))
        return result

    def dists(self) -> set[str]:
        return {dist_id(p) for p in self._pkgs.values() if not Lock.is_member(p)}

    def roots(self) -> set[str]:
        result: set[str] = set()
        for pkg_id, pkg in self._pkgs.items():
            if Lock.is_member(pkg):
                result |= self._expand(pkg_id)
        return result

    def edges(self) -> dict[str, set[str]]:
        """Direct dist -> dist edges.

        Edges from a third-party distribution back to a local workspace member
        (e.g. `lerobot-lancedb -> lerobot`) are not expanded because workspace
        members are first-party Bazel targets, not third-party packages.
        """
        result: dict[str, set[str]] = {}
        for pkg_id, pkg in self._pkgs.items():
            if Lock.is_member(pkg):
                continue
            d = dist_id(pkg)
            direct = {
                dist_id(self._pkgs[dst])
                for dst in self._edges.get(pkg_id, ())
                if not Lock.is_member(self._pkgs[dst])
            } - {d}
            result.setdefault(d, set()).update(direct)
        return result

    def sccs(self) -> list[set[str]]:
        """Return strongly connected components with >= 2 distributions (cycles)."""
        adj = self.edges()
        index: dict[str, int] = {}
        low: dict[str, int] = {}
        on_stack: set[str] = set()
        stack: list[str] = []
        result: list[set[str]] = []

        for start in sorted(adj):
            if start in index:
                continue
            work = [(start, iter(sorted(adj[start])))]
            index[start] = low[start] = len(index)
            stack.append(start)
            on_stack.add(start)
            while work:
                node, it = work[-1]
                for dep in it:
                    if dep not in adj:
                        continue
                    if dep not in index:
                        index[dep] = low[dep] = len(index)
                        stack.append(dep)
                        on_stack.add(dep)
                        work.append((dep, iter(sorted(adj[dep]))))
                        break
                    if dep in on_stack:
                        low[node] = min(low[node], index[dep])
                else:
                    work.pop()
                    if work:
                        parent = work[-1][0]
                        low[parent] = min(low[parent], low[node])
                    if low[node] == index[node]:
                        comp: set[str] = set()
                        while True:
                            member = stack.pop()
                            on_stack.discard(member)
                            comp.add(member)
                            if member == node:
                                break
                        if len(comp) > 1:
                            result.append(comp)
        return result


def export(
    project_dir: pathlib.Path | str,
    selection: Selection,
    uv_cmd: list[str],
) -> list[tuple[str, str | None, Marker | None]]:
    """Run `uv export --frozen` and parse `(canonical_name, version_or_None, marker_or_None)`."""
    cmd = [
        *uv_cmd,
        "export",
        "--frozen",
        "--no-hashes",
        "--no-header",
        "--no-annotate",
        "--no-emit-workspace",
        "--format=requirements.txt",
        *selection.uv_args(),
    ]
    proc = subprocess.run(cmd, cwd=project_dir, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd)} failed:\n{proc.stderr.strip()}")

    result: list[tuple[str, str | None, Marker | None]] = []
    for line in proc.stdout.splitlines():
        line = line.strip()
        if not line or line.startswith(("#", "-e ", "--")):
            continue
        if not re.match(r"[A-Za-z0-9]", line):
            continue
        req = Requirement(line)
        version: str | None = None
        specs = list(req.specifier)
        if len(specs) == 1 and specs[0].operator == "==":
            version = canonical_version(specs[0].version)
        result.append((canonicalize_name(req.name), version, req.marker))
    return result


def export_dists(
    lock: Lock,
    exported: list[tuple[str, str | None, Marker | None]],
    env: dict[str, str],
) -> set[str]:
    """Evaluate `export()` requirements against `env` to produce the exact `name==version` set."""
    result: set[str] = set()
    for name, version, marker in exported:
        if marker is not None and not marker.evaluate(env | {"extra": ""}):
            continue
        if version is None:
            candidates = [p for p in lock.by_name[name] if "version" in p and not Lock.is_member(p)]
            versions = {canonical_version(p["version"]) for p in candidates}
            version = versions.pop() if len(versions) == 1 else "unknown"
        result.add(f"{name}=={version}")
    return result
