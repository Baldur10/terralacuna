"""Discover local adapters. One bad plugin is quarantined; the others stay installed."""
import importlib.util
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from packages.contracts.contracts import check
from packages.registry.manifest import ID_RE, classify_manifest
from packages.registry.protocol import resolve_adapter
from packages.registry.sanitize import assert_public

_PROHIBITED = "A quarantined layer is not a zero, a dry reading, or an absence in the world."
_IMPACT = "This adapter's layers and views are dropped and other adapters stay active."
_NEXT = "Repair or remove the adapter and rerun discovery."
_SUPPORTED = "Local manifest inspection only. No measurement was taken."
_ACCEPTED = {"public", "derived-counts"}


def _interrupt(exc):
    """Let a person stop discovery. Every other failure stays inside one adapter."""
    if isinstance(exc, KeyboardInterrupt):
        raise exc


def _is_clearance_key(key):
    """Match clearance fields after case-folding and dropping separators."""
    if not isinstance(key, str):
        return False
    compact = "".join(ch for ch in key.lower() if ch.isalnum())
    return compact == "scientificclearance"


def _clearance_values(payload):
    """Yield every clearance field, including nested report and view objects."""
    if isinstance(payload, dict):
        for key, value in payload.items():
            if _is_clearance_key(key):
                yield value
            yield from _clearance_values(value)
    elif isinstance(payload, (list, tuple)):
        for item in payload:
            yield from _clearance_values(item)


def _grants_clearance(payload):
    """True when a report or browser view claims scientific clearance.

    Both spellings are a self-clearance. Clearance is an external decision.
    Only the boolean False is accepted. A present camelCase or snake_case
    field that is "true", 1, 0, None, or any nested non-False value is a claim.
    """
    if not isinstance(payload, dict):
        return False
    return any(value is not False for value in _clearance_values(payload))


class Registry:
    def __init__(self):
        self.modules = {}
        self.history = []
        self.quarantined = {}
        self._active = {}
        self.discovered_at = None

    def install(self, record, handler, needs=()):
        if check([record]) or record["id"] in self.modules:
            raise ValueError("invalid_or_duplicate")
        if any(key not in self.modules for key in needs):
            raise ValueError("missing_dependency")
        if record["type"] == "Layer" and record["sensitivity"] not in _ACCEPTED:
            raise ValueError("restricted")
        self.modules[record["id"]] = (record, handler, tuple(needs))

    def remove(self, key):
        if any(key in deps for _, _, deps in self.modules.values()):
            raise ValueError("in_use")
        del self.modules[key]

    def active_adapters(self):
        """Adapters that finished discovery. Quarantined ids are absent."""
        return {
            key: {
                "protocol": entry["protocol"],
                "manifest": entry["manifest"],
                "report": entry["report"],
                "path": entry["path"],
                "records": entry["records"],
                "view": entry["view"],
            }
            for key, entry in self._active.items()
        }

    @classmethod
    def discover(cls, root="adapters/", config=None):
        """Scan one directory level for manifest.json. A bad sibling does not raise."""
        reg = cls()
        reg.discovered_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        reg._discover(root, dict(config or {}))
        return reg

    def _discover(self, root, config):
        directory = Path(root)
        if not directory.is_dir():
            return
        found = []
        for folder in sorted((path for path in directory.iterdir() if path.is_dir()), key=lambda path: path.name):
            manifest_path = folder / "manifest.json"
            if not manifest_path.is_file():
                continue
            data = _read_json(manifest_path)
            reason = "invalid_manifest" if data is None else classify_manifest(data)
            found.append({
                "directory": folder.name,
                "folder": folder,
                "path": f"{directory.as_posix().rstrip('/')}/{folder.name}",
                "manifest": data if isinstance(data, dict) else None,
                "reason": reason,
            })
        eligible = [item for item in found if item["reason"] is None]
        counts = Counter(item["manifest"]["id"] for item in eligible)
        for item in eligible:
            declared = item["manifest"]["id"]
            if counts[declared] > 1:
                item["reason"] = "duplicate_id"
            elif declared != item["directory"]:
                item["reason"] = "invalid_manifest"
        for item in found:
            if item["reason"]:
                self._quarantine(item, item["reason"])
        pending = [item for item in found if item["reason"] is None]
        by_id = {item["manifest"]["id"]: item for item in pending}
        needs = {item["manifest"]["id"]: list(item["manifest"]["needs"]) for item in pending}
        for ident in _cycles(set(by_id), needs):
            by_id[ident]["reason"] = "dependency_cycle"
        remaining = {ident for ident, item in by_id.items() if item["reason"] is None}
        changed = True
        while changed:
            changed = False
            for ident in sorted(remaining):
                if any(dep not in remaining for dep in needs[ident]):
                    by_id[ident]["reason"] = "missing_dependency"
                    remaining.remove(ident)
                    changed = True
                    break
        for item in by_id.values():
            if item["reason"]:
                self._quarantine(item, item["reason"])
        order = _topo(remaining, needs)
        for ident in sorted(remaining - set(order)):
            self._quarantine(by_id[ident], "dependency_cycle")
        for ident in order:
            item = by_id[ident]
            if any(dep not in self._active for dep in needs[ident]):
                self._quarantine(item, "missing_dependency")
                continue
            try:
                self._activate(item, config)
            except BaseException as exc:
                _interrupt(exc)
                self._rollback_layers(item.get("added") or ())
                self._quarantine(item, "import_error", detail=type(exc).__name__)

    def _activate(self, item, config):
        adapter_path = _adapter_file(item["folder"])
        if adapter_path is None:
            self._quarantine(item, "import_error", detail="adapter.py")
            return
        module, reason, exc = _load_module(item["directory"], adapter_path)
        if reason:
            self._quarantine(item, reason, detail=type(exc).__name__ if exc else None)
            return
        impl, reason, exc = resolve_adapter(module)
        if reason:
            self._quarantine(item, reason, detail=type(exc).__name__ if exc else None)
            return
        if _remote(config):
            self._quarantine(item, "open_failed", detail="remote_artifact_root")
            return
        try:
            report = impl.open(dict(config))
        except BaseException as exc:
            _interrupt(exc)
            self._quarantine(item, "open_failed", detail=type(exc).__name__)
            return
        if (
            not isinstance(report, dict)
            or report.get("scientific_clearance") is not False
            or _grants_clearance(report)
        ):
            self._quarantine(item, "open_failed", detail="scientific_clearance")
            return
        try:
            batch = list(impl.records(report))
        except BaseException as exc:
            _interrupt(exc)
            self._quarantine(item, "invalid_records", detail=type(exc).__name__)
            return
        layers = [row for row in batch if isinstance(row, dict) and row.get("type") == "Layer"]
        layer_ids = [row["id"] for row in layers if isinstance(row.get("id"), str)]
        if check(batch):
            self._quarantine(item, "invalid_records", layers=layer_ids)
            return
        try:
            view = impl.public_view(report)
            if not isinstance(view, dict):
                raise ValueError("public_view")
            if _grants_clearance(view):
                raise ValueError("scientificClearance")
            assert_public(view)
        except BaseException as exc:
            _interrupt(exc)
            self._quarantine(item, "public_view", layers=layer_ids, detail=type(exc).__name__)
            return
        added = []
        item["added"] = added
        try:
            for record in layers:
                self.install(record, _reader(impl, record["id"], report))
                added.append(record["id"])
        except BaseException as exc:
            _interrupt(exc)
            self._rollback_layers(added)
            known = str(exc) if str(exc) in {"restricted", "invalid_or_duplicate", "missing_dependency"} else "invalid_records"
            self._quarantine(item, known, layers=layer_ids, detail=str(exc))
            return
        self._active[item["manifest"]["id"]] = {
            "protocol": impl,
            "manifest": item["manifest"],
            "report": report,
            "path": item["path"],
            "records": batch,
            "view": view,
        }

    def _rollback_layers(self, ids):
        for key in ids:
            self.modules.pop(key, None)

    def _quarantine(self, item, reason, layers=None, detail=None):
        manifest = item.get("manifest")
        declared = manifest.get("id") if isinstance(manifest, dict) else None
        if not isinstance(declared, str):
            declared = item["directory"]
        key = _quarantine_key(declared, item["directory"], self.quarantined, self._active)
        record = _gap(key, declared, reason, item["path"], self.discovered_at)
        if check([record] + self.history):
            record["id"] = f"gap.quarantine.{len(self.history)}"
        entry = {"id": declared, "reason": reason, "path": item["path"], "gap": record}
        if layers is not None:
            entry["layers"] = list(layers)
        if detail:
            entry["detail"] = detail
        self.quarantined[key] = entry
        if check([record] + self.history) is None:
            self.history.append(record)


def _quarantine_key(declared, directory, quarantined, active):
    """One entry per directory. The manifest id is the key when it names that directory."""
    taken = set(quarantined) | set(active)
    if declared == directory and isinstance(declared, str) and ID_RE.fullmatch(declared) and declared not in taken:
        return declared
    if isinstance(directory, str) and ID_RE.fullmatch(directory) and directory not in taken:
        return directory
    if isinstance(declared, str) and ID_RE.fullmatch(declared) and declared not in taken:
        if not any(entry.get("id") == declared for entry in quarantined.values()):
            return declared
    index = 0
    while f"quarantine.{index}" in taken:
        index += 1
    return f"quarantine.{index}"


def _gap(key, declared, reason, path, clock):
    subject = f"adapter.{declared}" if isinstance(declared, str) and ID_RE.fullmatch(f"adapter.{declared}") else "adapter.quarantine"
    gap_id = f"gap.adapter.{key}"
    if ID_RE.fullmatch(gap_id) is None:
        gap_id = f"gap.quarantine.{key}"
    return {
        "id": gap_id,
        "version": "1.0.0",
        "revision": "1",
        "type": "Gap",
        "subjectRef": subject,
        "facet": "provenance",
        "status": "unavailable",
        "reason": reason,
        "evidence": ["registry.discover"],
        "next": _NEXT,
        "time": clock or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "where": path,
        "supported": _SUPPORTED,
        "prohibited": _PROHIBITED,
        "impact": _IMPACT,
    }


def _read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return None


def _adapter_file(folder):
    path = folder / "adapter.py"
    if not path.is_file():
        return None
    if folder.resolve() not in path.resolve().parents:
        return None
    return path


def _remote(config):
    root = config.get("artifact_root") if isinstance(config, dict) else None
    if not isinstance(root, str):
        return False
    token = root.strip().lower()
    return token.startswith("http://") or token.startswith("https://")


def _reader(adapter, layer_id, report):
    def read(adapter=adapter, layer_id=layer_id, report=report):
        return adapter.read_anchors(layer_id, report)
    return read


def _load_module(directory, path):
    qualified = f"adapters.{directory}.adapter"
    previous = sys.modules.get(qualified)
    spec = importlib.util.spec_from_file_location(qualified, path)
    if spec is None or spec.loader is None:
        return None, "import_error", None
    module = importlib.util.module_from_spec(spec)
    sys.modules[qualified] = module
    try:
        spec.loader.exec_module(module)
    except BaseException as exc:
        _restore_module(qualified, previous)
        _interrupt(exc)
        return None, "import_error", exc
    _restore_module(qualified, previous)
    return module, None, None


def _restore_module(qualified, previous):
    if previous is None:
        sys.modules.pop(qualified, None)
    else:
        sys.modules[qualified] = previous


def _cycles(nodes, needs):
    color = {node: 0 for node in nodes}
    cyclic = set()

    def walk(node, stack):
        color[node] = 1
        stack.append(node)
        for dep in needs.get(node, ()):
            if dep not in nodes:
                continue
            if color[dep] == 1:
                cyclic.update(stack[stack.index(dep):])
            elif color[dep] == 0:
                walk(dep, stack)
        stack.pop()
        color[node] = 2

    for node in sorted(nodes):
        if color[node] == 0:
            walk(node, [])
    return cyclic


def _topo(nodes, needs):
    remaining = set(nodes)
    incoming = {node: sum(1 for dep in needs[node] if dep in remaining) for node in remaining}
    ready = sorted(node for node in remaining if incoming[node] == 0)
    order = []
    while ready:
        node = ready.pop(0)
        order.append(node)
        for other in sorted(remaining):
            if node in needs[other]:
                incoming[other] -= 1
                if incoming[other] == 0:
                    ready.append(other)
        ready.sort()
    return order
