#!/usr/bin/env python3
"""Rehearse a Tanqory v1 manifest upgrade against saved content v2. Read only."""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

SCHEMA = "https://tanqory.com/schemas/theme-manifest/v1"
SLOTS = ("header", "footer")
APP = re.compile(r"app:[a-z0-9][a-z0-9-]{0,63}/[a-z0-9][a-z0-9-]{0,63}")
PICKERS = {"product", "collection", "page", "blog", "article"}
ROUTES = {k: {k} for k in PICKERS | {"cart", "search", "policy"}}
ROUTES.update(article={"article", "blog"}, account={"customer"})


def require(ok, message="Invalid Tanqory content structure"):
    if not ok:
        raise ValueError(message)


def name(value):
    require(isinstance(value, str) and 0 < len(value) <= 256 and value.isprintable(),
            "Missing or invalid identifier")
    return value


def array(value):
    require(isinstance(value, list))
    return value


def obj(value):
    require(isinstance(value, dict))
    return value


def unique(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, "Duplicate JSON key")
        result[k] = v
    return result


def reject_number(_):
    raise ValueError("Non-finite JSON number")


def read(path):
    require(not path.is_symlink() and path.is_file(), "Expected a regular JSON file")
    with path.open("rb") as stream:
        data = stream.read(8_388_609)
    require(len(data) <= 8_388_608, "JSON exceeds 8 MiB")
    return obj(json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique,
                          parse_constant=reject_number))


def index(items, field):
    return unique((name(obj(item).get(field)), item) for item in items)


def manifest(root):
    require(root.is_dir() and not root.is_symlink(), "Expected a theme directory")
    doc = read(root / "theme.manifest.json")
    contract = obj(doc.get("contract"))
    require(doc.get("$schema") == SCHEMA and str(contract.get("version")).startswith("1.")
            and contract.get("contentVersion") == 2, "Need Tanqory manifest v1 and contentVersion 2")
    definitions = index(array(doc.get("sections")), "name")
    require(definitions, "Empty section catalog")
    fields = index((item for group in array(doc.get("settingsSchema", []))
                    for item in array(obj(group).get("items"))), "key")
    for definition in definitions.values():
        for spec in obj(definition.get("attributes", {})).values():
            name(obj(spec).get("type"))
        require(role(definition) in ("layout", "block", "section"), "Invalid role")
        for key in ("allowedBlocks", "requiresContext", "providesContext"):
            for entry in array(definition.get(key, [])):
                name(entry)
        placement = obj(definition.get("placement", {}))
        for key in ("areas", "parents", "templates"):
            for entry in array(placement.get(key, [])):
                name(entry)
    return name(obj(doc.get("theme")).get("name")), definitions, fields


def documents(root, folder):
    path = root / folder
    require(not path.is_symlink(), "Linked content directory")
    if not path.exists():
        return {}
    require(path.is_dir(), "Expected content directory")
    files = sorted(path.glob("*.json"))
    require(len(files) <= 512 and sum(f.lstat().st_size for f in files) <= 32_000_000,
            "Too many or oversized documents")
    return {name(f.stem): read(f) for f in files}


def resolve(page, doc, groups):
    """Resolve the visible page with binding precedence and original JSON pointers."""
    require(doc.get("contentVersion") == 2, "Need contentVersion 2 on every template")
    bindings = obj(doc.get("groups", {}))
    require(set(bindings) <= set(SLOTS), "Unsupported group slot")
    file = f"templates/{page}.json"
    for slot in SLOTS:
        binding = bindings.get(slot)
        if binding is None:
            continue
        if isinstance(binding, dict) and "override" in binding:
            nodes = binding["override"]
            source, pointer = file, f"/groups/{slot}/override"
        else:
            ref = name(binding if isinstance(binding, str) else obj(binding).get("ref"))
            require(ref in groups and groups[ref].get("type") == slot, "Missing or mistyped group")
            nodes = groups[ref].get("sections")
            source, pointer = f"groups/{ref}.json", "/sections"
        for i, node in enumerate(array(nodes)):
            yield obj(node), slot, source, f"{pointer}/{i}"
    for i, node in enumerate(array(doc.get("sections"))):
        kind = obj(node).get("type")
        area = node.get("area", kind if kind in SLOTS else "template")
        require(area in (*SLOTS, "template"))
        if bindings.get(area) is None:
            yield node, area, file, f"/sections/{i}"


def supplied(definition):
    if "providesContext" in definition:
        return set(definition["providesContext"])
    return {obj(s).get("type") for s in definition.get("attributes", {}).values()} & PICKERS


def role(definition):
    if definition.get("role"):
        return definition["role"]
    if definition.get("category") == "block":
        return "block"
    return "layout" if definition.get("area") in SLOTS or definition["name"] in SLOTS else "section"


def constraints(catalog, kind, parent, area, route, context):
    issues = set()
    app = APP.fullmatch(kind)
    if parent:
        allowed = catalog.get(parent, {}).get("allowedBlocks", [])
        if ("@app" if app else kind) not in allowed:
            issues.add("app_slot_removed" if app else "child_not_allowed")
    if app:
        require(parent, "App block needs a host")
        return issues
    if kind not in catalog:
        return {"component_removed"}
    definition = catalog[kind]
    placement = definition.get("placement", {})
    if parent:
        if role(definition) == "layout" or (placement.get("parents") and parent not in placement["parents"]):
            issues.add("host_incompatible")
    else:
        areas = placement.get("areas", [definition["area"]] if definition.get("area") else None)
        if role(definition) == "block" or (areas is not None and area not in areas):
            issues.add("slot_incompatible")
        if placement.get("templates") and route not in placement["templates"]:
            issues.add("template_excluded")
    for missing in set(definition.get("requiresContext", [])) - context:
        issues.add("missing_context:" + missing)
    return issues


def pointer(key):
    return key.replace("~", "~0").replace("/", "~1")


def in_options(spec, value):
    return any((opt.get("value") if isinstance(opt, dict) else opt) == value
               for opt in array(spec.get("options", [])))


def rehearse(saved, candidate, renames=None):
    theme, old, old_global = manifest(saved)
    target, new, new_global = manifest(candidate)
    require(theme == target, "Expected two builds of the same theme")
    pages = documents(saved, "templates")
    groups = documents(saved, "groups")
    require(pages, "No saved templates")
    aliases = {} if renames is None else read(renames)
    for kind, mapping in aliases.items():
        source, dest = ((old_global, new_global) if kind == "$theme" else
                        (old.get(kind, {}).get("attributes", {}), new.get(kind, {}).get("attributes", {})))
        for before, after in obj(mapping).items():
            require(name(before) in source and before not in dest and name(after) in dest,
                    "Rename must map a retired field to a declared destination")
        require(len(set(mapping.values())) == len(mapping), "Ambiguous rename destination")

    impact = defaultdict(set)
    moves = defaultdict(set)
    seen_nodes = set()
    visits = 0

    def settings(kind, values, before, after, file, path, node_id, affected):
        for key, value in obj(values).items():
            origin = path + "/" + pointer(name(key))
            to = aliases.get(kind, {}).get(key, key)
            code = None
            if key not in before:
                code = "unknown_baseline_field"
            elif to not in after:
                code = "field_removed"
            elif to != key and to in values:
                code = "rename_collision"
            elif name(obj(before[key]).get("type")) != name(obj(after[to]).get("type")):
                code = "field_type_changed"
            elif (before[key]["type"] in ("select", "radio") and value is not None
                  and in_options(before[key], value) and not in_options(after[to], value)):
                code = "choice_retired"
            if code:
                impact[file, origin, node_id, kind, code].update(affected)
            elif to != key:
                moves[file].add((origin, path + "/" + pointer(to)))

    def walk(node, parent, area, file, ptr, contexts, depth):
        nonlocal visits
        visits += 1
        require(visits <= 100000, "Too many resolved nodes")
        require(depth <= 32, "Content exceeds 32 levels")
        kind, ident = name(obj(node).get("type")), name(node.get("id"))
        require(ident not in ids, "Duplicate node id on a resolved page")
        ids.add(ident)
        seen_nodes.add((file, ptr))
        require(len(seen_nodes) <= 50000, "Too many nodes")
        app = APP.fullmatch(kind)
        require(app or kind in old, "Saved component missing from baseline manifest")
        baseline, proposed = (constraints(c, kind, parent, area, route, ctx)
                              for c, ctx in zip((old, new), contexts))
        for code in proposed - baseline:
            impact[file, ptr, ident, kind, code].add(page)
        children = array(node.get("blocks", []))
        if app:
            require(not children, "App block cannot own children")
            return
        if kind in new:
            settings(kind, node.get("settings", {}), old[kind].get("attributes", {}),
                     new[kind].get("attributes", {}), file, ptr + "/settings", ident, [page])
        next_contexts = [ctx | supplied(c.get(kind, {})) for c, ctx in zip((old, new), contexts)]
        for i, child in enumerate(children):
            walk(child, kind, area, file, f"{ptr}/blocks/{i}", next_contexts, depth + 1)

    for page, doc in pages.items():
        ids = set()
        route = page.split(".")[0]
        context = ROUTES.get(route, set())
        for entry, area, file, ptr in resolve(page, doc, groups):
            walk(entry, None, area, file, ptr, [context, context], 1)

    config = saved / "config"
    require(not config.is_symlink() and (not config.exists() or config.is_dir()), "Invalid config directory")
    config_path = config / "settings.json"
    require(not config_path.is_symlink(), "Linked settings file")
    if config_path.exists():
        settings("$theme", read(config_path), old_global, new_global, "config/settings.json", "", None, pages)
    findings = [dict(file=f, pointer=p, id=i, component=k, reason=r, pages=sorted(affected))
                for (f, p, i, k, r), affected in sorted(impact.items())]
    patches = {f: [{"op": "move", "from": src, "path": dst} for src, dst in sorted(ops)]
               for f, ops in sorted(moves.items())}
    return dict(templates=len(pages), saved_nodes=len(seen_nodes), global_settings_checked=config_path.exists(),
                status="blocked" if findings else "review_moves" if patches else "no_regressions_found",
                findings=findings, moves=patches)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("saved", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--renames", type=Path)
    args = parser.parse_args()
    try:
        report = rehearse(args.saved, args.candidate, args.renames)
    except (OSError, TypeError, ValueError, RecursionError) as error:
        message = str(error) if type(error) is ValueError and len(str(error)) < 100 else "Invalid or unreadable theme input"
        print(json.dumps({"status": "invalid_input", "error": message}))
        raise SystemExit(2)
    print(json.dumps(report, indent=2, sort_keys=True))
    raise SystemExit(int(report["status"] != "no_regressions_found"))
