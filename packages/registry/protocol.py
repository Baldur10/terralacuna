"""Adapter boundary discovery calls. Names match the registry."""

METHODS = ("open", "records", "read_anchors", "public_view")


class AdapterProtocol:
    """Local adapter. Subclassing is optional; the four methods are required."""

    def open(self, config: dict) -> dict:
        """Verification report. Includes scientific_clearance, blockers, digests."""
        raise NotImplementedError

    def records(self, report: dict) -> list:
        """v1.0.0 Source, Layer, Observation, Coverage, Gap, and Run records."""
        raise NotImplementedError

    def read_anchors(self, layer_id: str, report: dict):
        """(anchor_key, value) pairs, or {'status': 'unavailable', 'reason': ...}."""
        raise NotImplementedError

    def public_view(self, report: dict) -> dict:
        """Browser payload. Must pass the shared sanitizer before it returns."""
        raise NotImplementedError


def implements(obj):
    return all(callable(getattr(obj, name, None)) for name in METHODS)


def resolve_adapter(module):
    """Return (implementation, reason, error). reason is None when it is usable."""
    candidate = getattr(module, "Adapter", None)
    if isinstance(candidate, type):
        try:
            candidate = candidate()
        except Exception as exc:
            return None, "import_error", exc
        if implements(candidate):
            return candidate, None, None
        return None, "missing_method", None
    if implements(module):
        return module, None, None
    return None, "missing_method", None
