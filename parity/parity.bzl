"""Report the PyPI distributions and dependency edges in a rules_pycross target closure.

Adapted from the parity aspect approach in aignas/rules_python_testbed (Apache 2.0)
for rules_pycross providers (`PycrossPackageInfo` / `PycrossUnsupportedWheelInfo`)
and proxy/cycle targets.

Building a `parity_report` target only runs Bazel analysis plus a trivial file-write
action: wheels for unselected platforms are never fetched, no wheels are installed,
and no sdists are compiled.
"""

# buildifier: disable=bzl-visibility
load(
    "@rules_pycross//pycross/private:providers.bzl",
    "PycrossPackageInfo",
    "PycrossUnsupportedWheelInfo",
)

ParityInfo = provider(
    doc = "PyPI distributions and directed dependency edges in the closure of a target.",
    fields = {
        "dists": "list[str]: `name==version` of this target, or pass-through direct deps when not a package.",
        "nodes": "depset[str]: JSON lines `{id, deps}` for every package in the closure.",
        "unsupported": "depset[str]: Package identifiers that resolved to PycrossUnsupportedWheelInfo.",
    },
)

def _as_list(val):
    if val == None:
        return []
    if type(val) == "list":
        return val
    return [val]

def _parity_aspect_impl(target, ctx):
    if PycrossUnsupportedWheelInfo in target:
        pkg = target[PycrossUnsupportedWheelInfo].package or str(target.label)
        return [ParityInfo(
            dists = [],
            nodes = depset(),
            unsupported = depset([pkg]),
        )]

    actual_targets = _as_list(getattr(ctx.rule.attr, "actual", None))
    dep_targets = _as_list(getattr(ctx.rule.attr, "deps", None))

    transitive_nodes = []
    transitive_unsupported = []
    dep_dists = {}

    for child in actual_targets + dep_targets:
        if ParityInfo not in child:
            continue
        info = child[ParityInfo]
        transitive_nodes.append(info.nodes)
        transitive_unsupported.append(info.unsupported)
        for d in info.dists:
            dep_dists[d] = True

    if PycrossPackageInfo not in target:
        # Empty library (`_empty_library`), alias wrapper, or synthetic proxy with actual = None.
        return [ParityInfo(
            dists = sorted(dep_dists.keys()),
            nodes = depset(transitive = transitive_nodes),
            unsupported = depset(transitive = transitive_unsupported),
        )]

    pkg_info = target[PycrossPackageInfo]
    dist = "{}=={}".format(pkg_info.package_name, pkg_info.package_version)

    # Drop self-reference forwarded through `actual` (e.g. thin proxy -> spoke proxy
    # -> dep-free wheel install, extra target -> base target, or cycle :pkg -> :raw).
    own_deps = sorted([d for d in dep_dists.keys() if d != dist])
    node = json.encode({
        "id": dist,
        "deps": own_deps,
    })
    return [ParityInfo(
        dists = [dist],
        nodes = depset([node], transitive = transitive_nodes),
        unsupported = depset(transitive = transitive_unsupported),
    )]

parity_aspect = aspect(
    implementation = _parity_aspect_impl,
    attr_aspects = ["actual", "deps"],
)

def _parity_report_impl(ctx):
    out = ctx.actions.declare_file(ctx.label.name + ".parity.json")
    roots = {}
    node_sets = []
    unsupported_sets = []
    for dep in ctx.attr.deps:
        if ParityInfo not in dep:
            continue
        info = dep[ParityInfo]
        for d in info.dists:
            roots[d] = True
        node_sets.append(info.nodes)
        unsupported_sets.append(info.unsupported)

    header = json.encode({
        "__meta__": True,
        "roots": sorted(roots.keys()),
        "unsupported": sorted(depset(transitive = unsupported_sets).to_list()),
    })
    args = ctx.actions.args()
    args.set_param_file_format("multiline")
    args.add(header)
    args.add_all(depset(transitive = node_sets))
    ctx.actions.write(out, args)
    return [DefaultInfo(files = depset([out]))]

parity_report = rule(
    implementation = _parity_report_impl,
    doc = "Writes JSON lines describing root distributions, closure edges, and unsupported packages.",
    attrs = {
        "deps": attr.label_list(aspects = [parity_aspect]),
    },
)
