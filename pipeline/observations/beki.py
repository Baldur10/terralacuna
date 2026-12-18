"""B3 · v1.0.0 records for the reviewed Beki counts.

Synthetic classification stays in science.py. These records describe the
archival tables and the gates that still block a raster rebuild.
"""
import hashlib
import json

from packages.contracts.contracts import FIELDS, check
from pipeline.observations.science import classify
from adapters.gfm.adapter import describe, open_case, read_batches

REVISION = "2026-12-17"
CAVEATS = (
    "These counts are archival derived tables from the reviewed 17 Dec 2026 run. They are not the synthetic grid and they are not a new raster reading.",
    "The study area is a rectangle, not a basin boundary. A large unreadable share does not mean hidden flooding.",
    "Codes 0, 1 and 255 are inferred. The product manual was not obtained. Unexpected codes were not rescanned because the raw rasters are not in this checkout.",
    "The demo state labels are not the conservative truth table. A missing flood or water code under exclusion 0 can be labelled observed dry. That label does not establish dry ground or safety.",
    "Reference water masks are recorded as separate vintages and were not used in the state counts. Water-layer only is not a reference-mask count.",
    "No independent coverage and no field check are included.",
    "The provider viewer default for the exclusion mask is unknown.",
    "Raster digests were not recomputed. Affine origin is unrecorded, so a half-cell shift cannot be ruled out from these tables.",
    "Water-layer overlap conflicts were not recorded. Do not read that gap as zero.",
    "The July remainder uses mixed denominators and is unexplained. It is not the excluded-among-unflooded count.",
    "Situated knowledge and speculation were not collected. Their absence is not a zero measurement.",
    "Nominal square-cell areas assume 20 m cells. They are not a surveyed area.",
    "Contains modified Copernicus Emergency Management Service information 2022, 2024 and 2025.",
)
BANNED = ("latitude", "longitude", "authorization", "password", "https://")


def archival_state(e, f, w):
    """Demo labels only. Unexpected codes stay unresolved and are not dry."""
    if any(value not in (0, 1, 255) for value in (e, f, w)):
        return "unresolved", "invalid_code"
    if e == 1:
        return "unreadable_or_masked", "excluded"
    if e == 255:
        return "not_acquired", "exclusion_nodata"
    if f == 1 or w == 1:
        return "observed_water", "flood" if f == 1 else "water_layer"
    if 255 in (f, w):
        return "observed_dry", "demo_labels_missing_as_dry"
    return "observed_dry", "no_mapped_water"


def public_counts(report=None):
    """Browser payload. No remote addresses and no cell grid."""
    report = report or open_case()
    described = describe(report)
    view = {
        "kind": "archival-derived",
        "synthetic": False,
        "case": "beki",
        "contract": "1.0.0",
        "source": "Copernicus Emergency Management Service Global Flood Monitoring",
        "notice": report["rights"]["notice"],
        "retrieved": report["retrieved_at"],
        "focus": report["focus_pass"],
        "scientificClearance": False,
        "viewerDefaults": report["viewer_defaults"],
        "codebook": report["codebook"],
        "gridStatus": described["grid_status"],
        "ensembleProductVersion": "unconfirmed",
        "rectangle": report["rectangle"],
        "grid": report["window"],
        "items": report["items"],
        "layerEntries": report["layer_entries"],
        "uniqueReferenceFiles": report["unique_reference_files"],
        "rastersPresent": False,
        "figurePublished": False,
        "digests": report["digests"],
        "julyResidual": report["july_residual"],
        "blockers": report["blockers"],
        "passes": report["passes"],
        "tags": {
            "Data": "Archival cell counts with denominators from the reviewed 17 Dec 2026 run.",
            "Interpretation": "Exclusion together with flood code 0 is a product intersection. It does not establish dry ground, safety or an error rate.",
            "Situated knowledge": "None collected.",
            "Speculation": "None collected.",
        },
        "caveats": list(CAVEATS),
    }
    _assert_public(view)
    return view


def _assert_public(view):
    blob = json.dumps(view, sort_keys=True).lower()
    for token in BANNED:
        if token in blob:
            raise ValueError("public_view_" + token)
    if ".tif" in blob or "href" in blob:
        raise ValueError("public_view_asset")


def _rec(record_type, key, **fields):
    need = ("type id revision version " + FIELDS[record_type]).split()
    row = {"type": record_type, "id": key, "revision": REVISION, "version": "1.0.0"}
    row.update(fields)
    missing = [name for name in need if name not in row]
    if missing:
        raise KeyError(record_type + ":" + ",".join(missing))
    return row


def records(report=None):
    """Validated contract records. Aggregate counts only; value stays null."""
    report = report or open_case()
    view = public_counts(report)
    described = describe(report)
    focus = next(row for row in report["passes"] if row["id"] == report["focus_pass"])
    layer_ids = {
        "exclusion": "beki.layer.exclusion",
        "flood": "beki.layer.flood",
        "obswater": "beki.layer.water",
        "reference_water": "beki.layer.reference",
    }
    rows = [
        _rec(
            "Case", "beki.case",
            title="Beki study rectangle archival counts",
            area="EPSG:4326 rectangle west 90.5 south 26.2 east 91.4 north 26.95",
            selection="six reviewed passes; focus 2024-06-29",
            context="archival derived counts, separate from the synthetic grid",
            passes=[row["date"] for row in report["passes"]],
            layers=list(layer_ids.values()),
            rules=["beki.rule.exclusion"],
            view="archival table beside the synthetic grid",
            limitations="Scientific clearance is not granted. " + " ".join(CAVEATS),
            rights=report["rights"]["notice"],
            owner="not-signed-off",
        ),
        _rec(
            "Source", "beki.source.gfm",
            publisher=described["publisher"],
            url=report["source_url"],
            retrievedAt=report["retrieved_at"],
            validity="tables reviewed 2026-12-17; rasters absent from this checkout",
            licence="Copernicus CEMS terms; raster redistribution is not cleared here",
            notice=report["rights"]["notice"],
            checksum=report["digests"]["manifest"],
            access="aggregates-in-repo; rasters-not-redistributed",
            contact="none-recorded",
            productVersion=described["product_version"],
        ),
    ]
    descriptions = {
        "exclusion": "GFM exclusion mask. 255 is missing and is not zero.",
        "flood": "GFM ensemble flood extent. Code 0 is the published unflooded code, not dry ground.",
        "obswater": "GFM ensemble water extent. Not a substitute for the reference mask.",
        "reference_water": "GFM reference water mask. Recorded per vintage and unused by the state counts.",
    }
    for name, layer_id in layer_ids.items():
        rows.append(_rec(
            "Layer", layer_id,
            sourceRef="beki.source.gfm",
            description=descriptions[name],
            kind="categorical raster",
            phenomenon=name.replace("_", " "),
            extent="4312 by 4702 cells",
            crs="EPSG:27703",
            start="per-pass",
            end="per-pass",
            resolution=20,
            units="class",
            method="reviewed archival aggregate; not recomputed",
            nodata="255 is missing and is not zero",
            quality="codebook inferred; affine origin unrecorded",
            provenance="cases/beki/reviewed/output/observation_states.csv",
            licence="Copernicus CEMS; see case rights",
            sensitivity="derived-counts",
            operations=["count"],
        ))
    rows.append(_rec(
        "Rule", "beki.rule.exclusion",
        inputs=["exclusion", "flood"],
        constraints="same reviewed window; no cross-slice fill in this adapter",
        assumptions="archival demo counts, not a reread of the rasters",
        method="count exclusion 1 and flood 0 over flood 0",
        output="numerator and denominator",
        limits="Product coding intersection only. No mortality, closure, safety or causation. Not an error rate.",
        failures=["invalid_code", "missing_raster", "cross_slice_fill"],
        provenance="cases/beki/reviewed",
    ))
    for row in report["passes"]:
        stamp = row["date"]
        rows.append(_rec(
            "Observation", f"beki.obs.{stamp}.data",
            layerRef="beki.layer.flood",
            featureRef=row["id"],
            time=f"{row['start']}/{row['end']}",
            geometryRef="epsg27703-window",
            raw={
                "excludedAmongUnflooded": row["excludedAmongUnflooded"],
                "publishedUnflooded": row["publishedUnflooded"],
            },
            unit="cells",
            value=None,
            flags=["archival", "not-recomputed"],
            reason="archival intersection of exclusion 1 and flood 0 over flood 0; not an error rate",
            uncertainty="codebook inferred; rasters not reread; nominal 20 m cells",
            lineage=["beki.run", "beki.source.gfm"],
            access="derived-counts",
            tag="Data",
        ))
        rows.append(_rec(
            "Coverage", f"beki.coverage.{stamp}",
            targetRef="beki.case",
            scope=row["id"],
            method="valid exclusion cells over the rectangular window",
            opportunity=None,
            numerator=row["inFootprint"],
            denominator=row["window"],
            exclusions=["unreadable-or-masked", "nodata-255"],
            reason="Independent coverage is absent. A zero valid slice is an empty overlap, not a dry count.",
        ))
        rows.append(_rec(
            "Edge", f"beki.edge.{stamp}",
            ruleRef="beki.rule.exclusion",
            endpoints=["beki.layer.exclusion", "beki.layer.flood"],
            anchor=row["id"],
            status="archival",
            metrics={"excludedAmongUnflooded": row["excludedAmongUnflooded"]},
            numerator=row["excludedAmongUnflooded"],
            denominator=row["publishedUnflooded"],
            reason="archived ratio; not recomputed from rasters",
            evidence=[f"beki.obs.{stamp}.data"],
            runRef="beki.run",
            limits="Product coding intersection only. No mortality, closure, safety or causation.",
        ))
    rows.extend((
        _rec(
            "Observation", "beki.obs.interpretation",
            layerRef="beki.layer.flood",
            featureRef=focus["id"],
            time=f"{focus['start']}/{focus['end']}",
            geometryRef="epsg27703-window",
            raw="Flood code 0 under exclusion is not a dry-ground measurement.",
            unit="statement",
            value=None,
            flags=["interpretation"],
            reason="reading of the archived intersection; not a sensor value",
            uncertainty="codebook inferred",
            lineage=["beki.run"],
            access="derived-counts",
            tag="Interpretation",
        ),
        _rec(
            "Observation", "beki.obs.situated",
            layerRef="beki.layer.exclusion",
            featureRef="case",
            time="unknown",
            geometryRef="unlocated",
            raw=None,
            unit="not applicable",
            value=None,
            flags=["not_collected"],
            reason="not_collected",
            uncertainty="absence of this tag is not a count of zero",
            lineage=["beki.run"],
            access="none",
            tag="Situated knowledge",
        ),
        _rec(
            "Observation", "beki.obs.speculation",
            layerRef="beki.layer.exclusion",
            featureRef="case",
            time="unknown",
            geometryRef="unlocated",
            raw=None,
            unit="not applicable",
            value=None,
            flags=["not_collected"],
            reason="not_collected",
            uncertainty="absence of this tag is not a count of zero",
            lineage=["beki.run"],
            access="none",
            tag="Speculation",
        ),
    ))
    gaps = (
        ("codes", "instrument quality", "limited", "Codes are inferred and were not rescanned.", "What does the product manual say each code means?"),
        ("coverage", "spatial coverage", "limited", "The window is a rectangle and independent coverage is absent.", "Which dated independent observation covers this rectangle?"),
        ("viewer", "representation", "unknown", "Provider viewer defaults are unknown.", "Does the provider viewer show the exclusion mask by default?"),
        ("july", "resolving power", "limited", "The July remainder is unexplained without a cross-tab.", "Which E, F and W cells make up the July remainder?"),
        ("affine", "resolving power", "limited", "Affine origin was not recorded, so a half-cell shift is untested.", "What origin and pixel convention did the clip use?"),
        ("situated", "representation", "unknown", "Situated knowledge and speculation were not collected.", "What would a participant record that these sensors cannot show?"),
    )
    for key, facet, status, reason, nxt in gaps:
        rows.append(_rec(
            "Gap", f"beki.gap.{key}",
            subjectRef="beki.case",
            facet=facet,
            status=status,
            reason=reason,
            evidence=["beki.run"],
            next=nxt,
            time=report["retrieved_at"],
            where="study rectangle",
            supported="archival integer counts with denominators",
            prohibited="dry-ground, safety, accuracy and flood-advice claims",
            impact="counts stay labelled archival and the synthetic grid stays separate",
        ))
    payload = json.dumps(view, sort_keys=True, separators=(",", ":")).encode()
    rows.append(_rec(
        "Run", "beki.run",
        code="pipeline.observations.beki",
        environment="tables only; gdal was not rerun",
        inputsHash=report["digests"]["manifest"],
        parameters="no live download; no raster reread; archival tables only",
        rules=["beki.rule.exclusion"],
        outputHash=hashlib.sha256(payload).hexdigest(),
        warnings=[item["id"] for item in report["blockers"]],
        time=report["retrieved_at"],
    ))
    failed = check(rows)
    if failed:
        raise ValueError(f"invalid_record:{failed['index']}")
    return rows


def divergent_from_truth_table():
    """The demo can call a missing input dry. The conservative table does not."""
    demo = archival_state(0, 255, 0)
    conservative = classify(0, 255, 0)
    return {"demo": demo, "conservative": conservative, "disagrees": demo[0] != conservative[0]}
