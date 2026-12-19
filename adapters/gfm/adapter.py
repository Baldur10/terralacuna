"""B2 · GFM adapter over the reviewed Beki manifest.

Reads tables already on disk. Never opens a remote asset and never turns a
missing code into zero.
"""
from pathlib import Path

from cases.beki.case import ROOT, CaseError, verify


def open_case():
    report = verify()
    if not report["consistent"] or report["scientific_clearance"]:
        raise CaseError("refusing an inconsistent or self-cleared case")
    return report


def describe(report=None):
    report = report or open_case()
    return {
        "publisher": "Copernicus Emergency Management Service",
        "product_version": "unconfirmed for ensemble flood; reference filenames include V04",
        "retrieved_at": report["retrieved_at"],
        "layers": ("exclusion", "flood", "obswater", "reference_water"),
        "nodata": report["window"]["nodata"],
        "grid_status": grid_status(report),
        "live_fetch": False,
    }


def grid_status(report):
    """Reviewed layers have no affine origin, so pixel shift stays untested."""
    return same_grid(_bare_layers(report))


def _bare_layers(report):
    meta = {
        "crs": report["window"]["crs"],
        "shape": [report["window"]["rows"], report["window"]["cols"]],
        "dtype": report["window"]["dtype"],
        "nodata": report["window"]["nodata"],
    }
    return [dict(meta) for _ in range(report["layer_entries"])]


def same_grid(layers):
    """Reject a changed shape or a shifted origin. Missing origins stay missing."""
    if not layers:
        raise ValueError("incompatible_grid")
    norm = []
    for layer in layers:
        nodata = layer["nodata"]
        if isinstance(nodata, float) and nodata == int(nodata):
            nodata = int(nodata)
        norm.append((
            layer["crs"], tuple(layer["shape"]), layer["dtype"], nodata, layer.get("transform"),
        ))
    if len({row[:-1] for row in norm}) != 1:
        raise ValueError("incompatible_grid")
    origins = {row[-1] for row in norm}
    if len(origins) != 1:
        raise ValueError("half_cell_shift")
    if origins.pop() is None:
        return "origin_unrecorded"
    return "aligned"


def compose_tuples(slices):
    """Rank complete same-slice tuples. Never fill E, F and W from different slices."""
    ordered = sorted(slices, key=lambda row: (row["time"], row["item"]))
    complete = []
    partial = []
    for row in ordered:
        values = (row["e"], row["f"], row["w"])
        if any(value not in (0, 1, 255) for value in values):
            return {"state": None, "reason": "invalid_code", "winner": None, "values": None}
        if all(value in (0, 1) for value in values):
            complete.append(row)
        elif any(value in (0, 1) for value in values):
            partial.append(row)
    if len(complete) > 1 and len({(row["e"], row["f"], row["w"]) for row in complete}) > 1:
        return {"state": None, "reason": "overlap_conflict", "winner": None, "values": None}
    if not complete:
        reason = "partial_only" if partial else "not_acquired"
        return {"state": None, "reason": reason, "winner": None, "values": None}
    winner = complete[0]
    from pipeline.observations.science import classify
    state, reason = classify(winner["e"], winner["f"], winner["w"])
    return {
        "state": state,
        "reason": reason,
        "winner": winner["item"],
        "values": [winner["e"], winner["f"], winner["w"]],
    }


class Adapter:
    """Registry protocol over the reviewed GFM tables. Clearance stays false."""

    def open(self, config):
        if not isinstance(config, dict):
            raise CaseError("adapter config must be an object")
        root = config.get("artifact_root")
        if isinstance(root, str):
            token = root.strip().lower()
            if token.startswith("http://") or token.startswith("https://"):
                raise CaseError("remote artifact root")
            if Path(root).resolve() != ROOT.resolve():
                raise CaseError("artifact root mismatch")
        elif root is not None:
            raise CaseError("artifact root missing")
        return open_case()

    def records(self, report):
        from pipeline.observations.beki import records as archival_records
        return archival_records(report)

    def read_anchors(self, layer_id, report):
        """Uncleared cell grids are not anchors. A missing grid is not zero."""
        del layer_id
        # Checked so a changed grid cannot silently become a set of cells.
        grid_status(report)
        return {"status": "unavailable", "reason": "cell_grid_not_cleared"}

    def public_view(self, report):
        from pipeline.observations.beki import public_counts
        return public_counts(report)


def read_batches(report=None):
    """One batch per pass. Counts stay archival; cell grids are not attached."""
    report = report or open_case()
    if grid_status(report) != "origin_unrecorded":
        raise CaseError("reviewed grid status changed")
    batches = []
    for row in report["passes"]:
        batches.append({
            "pass": row,
            "cells": None,
            "warnings": [item["id"] for item in report["blockers"]],
            "reference_used": False,
        })
    return batches
