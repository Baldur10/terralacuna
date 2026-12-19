"""Synthetic second adapter. Five local cells, not a river and not a survey."""
import hashlib
from pathlib import Path

from packages.contracts.contracts import check
from packages.registry.sanitize import assert_public

CORRIDOR = Path("examples/corridor.json")
DATE = "2024-06-29T11:56:51Z"
CELLS = ("mapped_flood", "excluded", "excluded", "no_mapped_water", "unresolved")
LAYERS = ("fixture-transect.state", "fixture-transect.repeat")


def _digest():
    return hashlib.sha256(CORRIDOR.read_bytes()).hexdigest()


def _remote(config):
    root = config.get("artifact_root") if isinstance(config, dict) else None
    if not isinstance(root, str):
        return False
    token = root.strip().lower()
    return token.startswith("http://") or token.startswith("https://")


def _record(record_type, key, **fields):
    return {"type": record_type, "id": key, "revision": "1", "version": "1.0.0", **fields}


def _layer(key, phenomenon):
    return _record(
        "Layer", key,
        sourceRef="fixture-transect.source",
        description="Five generated cells on a local grid",
        kind="raster",
        phenomenon=phenomenon,
        extent="local grid 5x1",
        crs="LOCAL:metres",
        start=DATE,
        end=DATE,
        resolution=20,
        units="class",
        method="generated",
        nodata="null unknown",
        quality="illustration",
        provenance="examples/corridor.json",
        licence="MIT",
        sensitivity="public",
        operations=["aligned"],
    )


class Adapter:
    """Fixture protocol. It does not name a place, a species, or a trip."""

    def open(self, config):
        if not isinstance(config, dict):
            raise ValueError("adapter config must be an object")
        if _remote(config):
            raise ValueError("remote artifact root")
        if not CORRIDOR.is_file():
            raise ValueError("fixture cells missing")
        return {
            "scientific_clearance": False,
            "consistent": True,
            "blockers": ["synthetic_fixture"],
            "digests": {"corridor": _digest()},
            "cells": len(CELLS),
        }

    def records(self, report):
        digest = report["digests"]["corridor"]
        rows = [
            _record(
                "Source", "fixture-transect.source",
                publisher="TerraLacuna fixture",
                url="examples/corridor.json",
                retrievedAt=DATE,
                validity="synthetic fixture; not a measurement",
                licence="MIT",
                notice="Illustrative local cells. MIT.",
                checksum=digest,
                access="public",
                contact="none",
                productVersion="1.0.0",
            ),
            _layer("fixture-transect.state", "state"),
            _layer("fixture-transect.repeat", "repeat"),
            _record(
                "Coverage", "fixture-transect.coverage",
                targetRef="fixture-transect.state",
                scope="five synthetic cells",
                method="generated local cells",
                opportunity=None,
                numerator=5,
                denominator=5,
                exclusions=[],
                reason="Every cell in the fixture was generated. This is not a field count.",
            ),
            _record(
                "Gap", "fixture-transect.gap.grid",
                subjectRef="fixture-transect.state",
                facet="provenance",
                status="limited",
                reason="The fixture has no surveyed origin.",
                evidence=["fixture-transect.run"],
                next="Keep this transect separate from archival counts.",
                time=DATE,
                where="local grid",
                supported="five generated cells",
                prohibited="A fixture cell is not a flood measurement, a dry reading, or a species count.",
                impact="The synthetic transect stays readable beside other adapters.",
            ),
            _record(
                "Run", "fixture-transect.run",
                code="adapters.fixture-transect.adapter",
                environment="local fixture",
                inputsHash=digest,
                parameters="five cells from examples/corridor.json",
                rules=["fixture-transect.align"],
                outputHash=digest,
                warnings=["synthetic_fixture"],
                time=DATE,
            ),
        ]
        failed = check(rows)
        if failed:
            raise ValueError(f"invalid_record:{failed['index']}")
        return rows

    def read_anchors(self, layer_id, report):
        del report
        if layer_id not in LAYERS:
            return {"status": "unavailable", "reason": "unknown_layer"}
        return tuple((str(index), value) for index, value in enumerate(CELLS))

    def public_view(self, report):
        del report
        view = {
            "kind": "synthetic-transect",
            "synthetic": True,
            "contract": "1.0.0",
            "case": "fixture-transect",
            "licence": "MIT",
            "scientificClearance": False,
            "cells": len(CELLS),
            "lengthPerCell": 20,
            "unit": "m",
            "notice": "Illustrative local cells. MIT. Not a measurement.",
            "tags": {
                "Data": "Five generated cells with a denominator of five.",
                "Interpretation": "A fixture is not a river measurement and is not a dry reading.",
                "Situated knowledge": "None collected.",
                "Speculation": "None collected.",
            },
        }
        assert_public(view)
        return view
