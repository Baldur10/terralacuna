"""Adapter manifest.json shape. This file is a plugin descriptor, not a v1.0.0 record."""
import re

ID_RE = re.compile(r"^[a-z][a-z0-9._-]*$")
VERSION_RE = re.compile(r"^1\.[0-9]+\.[0-9]+$")
REQUIRED = ("id", "version", "contract", "kind", "capabilities", "needs", "access")
ACCESS = ("public", "derived-counts", "disabled")

MANIFEST_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "TerraLacuna adapter manifest",
    "type": "object",
    "additionalProperties": True,
    "required": list(REQUIRED),
    "properties": {
        "id": {"type": "string", "pattern": ID_RE.pattern},
        "version": {"type": "string", "pattern": VERSION_RE.pattern},
        "contract": {"const": "1.0.0"},
        "kind": {"const": "adapter"},
        "capabilities": {"type": "array", "items": {"type": "string", "minLength": 1}},
        "needs": {"type": "array", "items": {"type": "string", "minLength": 1}},
        "access": {"enum": list(ACCESS)},
    },
}


def _strings(value):
    return isinstance(value, list) and all(isinstance(item, str) and item for item in value)


def classify_manifest(data):
    """Return a quarantine reason, or None when the manifest may be loaded.

    Duplicate ids, cycles and missing needs are decided by the registry after
    every manifest in the directory has been classified.
    """
    if not isinstance(data, dict) or any(key not in data for key in REQUIRED):
        return "invalid_manifest"
    if not isinstance(data["id"], str) or ID_RE.fullmatch(data["id"]) is None:
        return "invalid_manifest"
    if not isinstance(data["version"], str) or VERSION_RE.fullmatch(data["version"]) is None:
        return "invalid_manifest"
    if not isinstance(data["contract"], str) or not isinstance(data["kind"], str):
        return "invalid_manifest"
    if not isinstance(data["access"], str) or not _strings(data["capabilities"]) or not _strings(data["needs"]):
        return "invalid_manifest"
    if data["kind"] != "adapter" or data["contract"] != "1.0.0":
        return "incompatible_contract"
    if data["access"] == "disabled":
        return "disabled"
    if data["access"] not in ("public", "derived-counts"):
        return "invalid_manifest"
    return None
