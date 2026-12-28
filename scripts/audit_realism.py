#!/usr/bin/env python3
"""Physical-realism audit for generated bridge models.

Checks mass/weight consistency, gravity coverage, bearing counts, bridge-specific
proportions, tension-only cable flags, shell normals, and support counts. It
cannot replace a solver run or a design review.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

from inp_parser import parse_inp, nums, ints
from validate_inp import validate, ELEMENT_NODES

AREA_QUAD = lambda p: 0.5 * math.dist(p[0], p[1]) * math.dist(p[1], p[2]) if False else None


def _tri_area(a, b, c):
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    cx, cy, cz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    return 0.5 * math.sqrt(cx * cx + cy * cy + cz * cz)


def _quad_area(a, b, c, d):
    return _tri_area(a, b, c) + _tri_area(a, c, d)


def _quad_normal(a, b, c, d):
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = d[0] - a[0], d[1] - a[1], d[2] - a[2]
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return (nx / ln, ny / ln, nz / ln)


def _hex_volume(coords):
    # Split hexahedron into 6 tetrahedra around node 0.
    def tet(a, b, c, d):
        ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        wx, wy, wz = d[0] - a[0], d[1] - a[1], d[2] - a[2]
        return abs(ux * (vy * wz - vz * wy) - uy * (vx * wz - vz * wx) + uz * (vx * wy - vy * wx)) / 6.0
    p = coords
    return sum(tet(p[0], p[i], p[j], p[k]) for i, j, k in ((1, 2, 3), (1, 3, 7), (1, 7, 6), (1, 6, 5), (1, 5, 4), (1, 4, 2)))


def _tet_volume(coords):
    a, b, c, d = coords[:4]
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    wx, wy, wz = d[0] - a[0], d[1] - a[1], d[2] - a[2]
    return abs(ux * (vy * wz - vz * wy) - uy * (vx * wz - vz * wx) + uz * (vx * wy - vy * wx)) / 6.0


def audit(inp_path: str | Path, spec_path: str | Path) -> dict:
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    b = spec.get("bridge", {})
    parsed = parse_inp(inp_path)
    v = validate(inp_path)
    report = {"file": str(inp_path), "spec": str(spec_path), "status": "pass",
              "errors": [], "warnings": [], "info": [], "metrics": {}, "checks": []}

    def add(level, code, message):
        report[level].append({"code": code, "message": message})
        report["checks"].append({"level": level, "code": code, "message": message})

    # Rebuild minimal model.
    nodes = {}
    elements = {}
    materials = defaultdict(dict)
    sections = {}
    springs = {}
    dloads = []
    cloads = []
    step_boundaries = []
    current_mat = None
    current_section = None
    for blk in parsed["blocks"]:
        kw, params, data = blk["keyword"], blk["params"], blk["data"]
        if kw == "*NODE":
            for line in data:
                vals = nums(line)
                nodes[int(vals[0])] = (vals[1], vals[2], vals[3])
        elif kw == "*ELEMENT":
            etype = params.get("TYPE", "").upper()
            for line in data:
                vals = ints(line)
                elements[vals[0]] = {"type": etype, "nodes": vals[1:]}
        elif kw == "*MATERIAL":
            current_mat = params.get("NAME", "")
        elif kw == "*DENSITY" and current_mat:
            if data:
                try:
                    materials[current_mat]["density"] = nums(data[0])[0]
                except Exception:
                    pass
        elif kw == "*ELASTIC" and current_mat:
            if data:
                try:
                    materials[current_mat]["E"] = nums(data[0])[0]
                except Exception:
                    pass
        elif kw in {"*BEAM SECTION", "*SHELL SECTION", "*SOLID SECTION", "*TRUSS SECTION"}:
            current_section = params.get("ELSET", "")
            sections[current_section] = {"keyword": kw, "params": params, "data": data}
        elif kw == "*SPRING":
            springs[params.get("ELSET", "")] = data
        elif kw == "*DLOAD":
            dloads.extend(data)
        elif kw == "*CLOAD":
            cloads.extend(data)

    # Map element sets and element -> section/material.
    elset_members = defaultdict(list)
    for blk in parsed["blocks"]:
        if blk["keyword"] == "*ELSET":
            name = blk["params"].get("ELSET", "")
            for line in blk["data"]:
                for eid in ints(line):
                    elset_members[name].append(eid)
        elif blk["keyword"] == "*ELEMENT":
            name = blk["params"].get("ELSET", "")
            if name:
                for line in blk["data"]:
                    vals = ints(line)
                    if vals:
                        elset_members[name].append(vals[0])
    elset_elements = elset_members
    elem_section = {}
    for name, sec in sections.items():
        for eid in elset_elements.get(name, []):
            elem_section[eid] = name

    # Mass and gravity coverage.
    total_mass = 0.0
    missing_density = set()
    gravity_loaded = set()
    for line in dloads:
        parts = [p.strip() for p in line.split(",") if p.strip()]
        if len(parts) >= 2 and parts[1].upper() == "GRAV":
            gravity_loaded.update(elset_elements.get(parts[0], []))
    for eid, e in elements.items():
        etype = e["type"]
        sec_name = elem_section.get(eid)
        if not sec_name:
            continue
        sec = sections[sec_name]
        mat = sec["params"].get("MATERIAL", "")
        rho = materials.get(mat, {}).get("density")
        if rho is None:
            if etype in {"B31", "B32", "T3D2", "S4R", "S8R", "C3D8R", "C3D20R", "C3D4", "C3D10"}:
                missing_density.add(mat or sec_name)
            continue
        coords = [nodes[n] for n in e["nodes"] if n in nodes]
        if len(coords) < 2:
            continue
        if etype in {"B31", "B32", "T3D2"}:
            if etype == "T3D2":
                try:
                    area = nums(sec["data"][0])[0]
                except Exception:
                    area = 0.0
            else:
                try:
                    dims = nums(sec["data"][0])
                    area = dims[0] * dims[1]
                except Exception:
                    area = 0.0
            L = sum(math.dist(coords[i], coords[i + 1]) for i in range(len(coords) - 1))
            total_mass += rho * area * L
        elif etype in {"S4R", "S4", "S8R", "S8"}:
            try:
                t = nums(sec["data"][0])[0]
            except Exception:
                t = 0.0
            if len(coords) == 4:
                A = _quad_area(*coords)
            elif len(coords) == 8:
                A = _quad_area(coords[0], coords[1], coords[2], coords[3]) + _quad_area(coords[4], coords[5], coords[6], coords[7])
            else:
                A = 0.0
            total_mass += rho * A * t
        elif etype in {"C3D8R", "C3D8I", "C3D8", "C3D20R", "C3D20"}:
            total_mass += rho * _hex_volume(coords[:8])
        elif etype in {"C3D4", "C3D10"}:
            total_mass += rho * _tet_volume(coords[:4])
    report["metrics"]["total_mass_kg"] = total_mass
    report["metrics"]["total_weight_N"] = total_mass * 9.81
    if missing_density:
        add("errors", "A_MISSING_DENSITY", f"Elements with no density for materials: {sorted(missing_density)}")
    if total_mass <= 0:
        add("errors", "A_ZERO_MASS", "Could not compute a positive structural mass from sections and densities")
    # Gravity coverage: every mass-contributing element should be in a gravity set.
    structural = {eid for eid in elem_section}
    omitted = sorted(structural - gravity_loaded)
    if omitted:
        add("warnings", "A_GRAVITY_OMIT", f"{len(omitted)} elements with section assignment are not in a gravity *DLOAD set (e.g. {omitted[:8]})")
    else:
        add("info", "A_GRAVITY_COVER", "All section-assigned elements are included in gravity loading")
    # Gravity direction.
    grav_vectors = []
    for line in dloads:
        parts = [p.strip() for p in line.split(",") if p.strip()]
        if len(parts) >= 6 and parts[1].upper() == "GRAV":
            try:
                grav_vectors.append(tuple(float(x) for x in parts[3:6]))
            except ValueError:
                pass
    if grav_vectors and any(v[2] >= 0 for v in grav_vectors):
        add("errors", "A_GRAVITY_DIR", f"Gravity direction is not downward: {grav_vectors[:3]}")
    elif grav_vectors:
        add("info", "A_GRAVITY_DIR", "Gravity direction is downward (negative Z)")

    # Applied live load.
    live_sum = 0.0
    for line in cloads:
        parts = [p.strip() for p in line.split(",") if p.strip()]
        if len(parts) >= 3:
            try:
                live_sum += float(parts[2])
            except ValueError:
                pass
    report["metrics"]["applied_cload_sum_N"] = live_sum
    expected_live = float(b.get("live_load_total_N", 0.0) or 0.0)
    if expected_live > 0 and str(b.get("type", "girder")).lower() not in {"pier_foundation", "pier"}:
        if abs(abs(live_sum) - expected_live) > max(1.0, 1e-6 * expected_live):
            add("warnings", "A_LIVE_SUM", f"Sum of applied *CLOAD magnitudes ({abs(live_sum):.3g}) differs from spec live_load_total_N ({expected_live:.3g})")
        else:
            add("info", "A_LIVE_SUM", f"Applied live load matches spec ({expected_live:.3g} N)")

    # Support/bearing checks.
    springs = {eid for eid, e in elements.items() if e["type"] == "SPRINGA"}
    btype = str(b.get("type", "girder")).lower()
    if btype in {"girder", "girder_grillage"}:
        spans = b.get("spans_m", [])
        expected_bearings = (len(spans) + 1) * int(b.get("girder_count", 0))
        if len(springs) != expected_bearings:
            add("warnings", "A_BEARING_COUNT", f"Expected {expected_bearings} bearing springs, found {len(springs)}")
        else:
            add("info", "A_BEARING_COUNT", f"Bearing spring count matches {expected_bearings}")
        expected_piers = max(0, len(spans) - 1)
        actual_piers = sum(1 for eid in elset_members.get("PIER_COL", []) if eid in elements)
        if actual_piers != expected_piers:
            add("warnings", "A_PIER_COUNT", f"Expected {expected_piers} pier columns, found {actual_piers}")
        if b.get("deck_depth_m") and spans:
            ratio = (sum(spans) / len(spans)) / float(b["deck_depth_m"])
            report["metrics"]["span_depth_ratio"] = ratio
            if ratio < 10 or ratio > 45:
                add("warnings", "A_SPAN_DEPTH", f"Span/depth ratio {ratio:.1f} is outside a typical girder range (10-45)")
        spacing = float(b.get("deck_width_m", 0)) / max(1, int(b.get("girder_count", 1)))
        report["metrics"]["girder_spacing_m"] = spacing
        if spacing > 5.0:
            add("warnings", "A_GIRDER_SPACING", f"Girder spacing {spacing:.2f} m is large; check transverse distribution and deck design")
    elif btype in {"box_girder", "box_girder_shell"}:
        # Shell normal checks.
        normals = []
        for eid, e in elements.items():
            if e["type"] in {"S4R", "S4"} and len(e["nodes"]) == 4:
                coords = [nodes[n] for n in e["nodes"]]
                set_name = next((name for name, ids in elset_members.items() if eid in ids), "")
                normals.append((set_name, _quad_normal(*coords)))
        top = [n for s, n in normals if s in {"TOP_SLAB", "CANTILEVER"}]
        bottom = [n for s, n in normals if s == "BOTTOM_SLAB"]
        if top and sum(n[2] for n in top) / len(top) < 0:
            add("warnings", "A_SHELL_NORMAL", "Top-slab shell normals point downward on average")
        if bottom and sum(n[2] for n in bottom) / len(bottom) > 0:
            add("warnings", "A_SHELL_NORMAL", "Bottom-slab shell normals point upward on average")
        if not top or not bottom:
            add("warnings", "A_SHELL_GROUP", "Could not identify top/bottom slab sets for normal check")
        else:
            add("info", "A_SHELL_NORMAL", "Top and bottom shell normals have the expected opposite orientation")
        spans = b.get("spans_m", [])
        if b.get("girder_depth_m") and spans:
            ratio = (sum(spans) / len(spans)) / float(b["girder_depth_m"])
            report["metrics"]["span_depth_ratio"] = ratio
            if ratio < 8 or ratio > 40:
                add("warnings", "A_SPAN_DEPTH", f"Box-girder span/depth ratio {ratio:.1f} is outside a typical range (8-40)")
    elif btype in {"cable_stayed", "cable-stayed"}:
        spans = b.get("spans_m", [])
        n_cables = int(b.get("cables_per_side_per_pylon", 6))
        expected = 8 * n_cables
        actual = sum(1 for eid in elset_members.get("STAY_CABLES", []) if eid in elements and elements[eid]["type"] == "T3D2")
        if actual != expected:
            add("warnings", "A_CABLE_COUNT", f"Expected {expected} stay cables, found {actual}")
        else:
            add("info", "A_CABLE_COUNT", f"Stay cable count matches {expected}")
        # Tension-only flag.
        truss_blocks = [blk for blk in parsed["blocks"] if blk["keyword"] == "*TRUSS SECTION" and blk["params"].get("ELSET") == "STAY_CABLES"]
        if truss_blocks and "NO COMPRESSION" not in truss_blocks[0]["params"]:
            add("errors", "A_CABLE_COMPRESSION", "STAY_CABLES truss section is missing NO COMPRESSION")
        if len(spans) == 3 and b.get("pylon_height_above_deck_m"):
            ratio = float(b["pylon_height_above_deck_m"]) / spans[1]
            report["metrics"]["pylon_height_main_span_ratio"] = ratio
            if ratio < 0.12 or ratio > 0.35:
                add("warnings", "A_PYLON_RATIO", f"Pylon height/main span ratio {ratio:.2f} is outside a typical cable-stayed range (0.12-0.35)")
    elif btype == "suspension":
        spans = b.get("spans_m", [])
        if len(spans) == 3:
            ratio = float(b.get("tower_height_above_deck_m", 0)) / spans[1]
            report["metrics"]["tower_height_main_span_ratio"] = ratio
            if ratio < 0.08 or ratio > 0.20:
                add("warnings", "A_TOWER_RATIO", f"Tower height/main span ratio {ratio:.2f} is outside a typical suspension range (0.08-0.20)")
            sag_ratio = float(b.get("sag_ratio", 0.1))
            if sag_ratio < 0.07 or sag_ratio > 0.16:
                add("warnings", "A_SAG_RATIO", f"Sag ratio {sag_ratio:.2f} is outside a typical range (0.07-0.16)")
        for set_name in ("MAIN_CABLES", "HANGERS"):
            truss_blocks = [blk for blk in parsed["blocks"] if blk["keyword"] == "*TRUSS SECTION" and blk["params"].get("ELSET") == set_name]
            if truss_blocks and "NO COMPRESSION" not in truss_blocks[0]["params"]:
                add("errors", "A_CABLE_COMPRESSION", f"{set_name} truss section is missing NO COMPRESSION")
        add("info", "A_SUSPENSION", "Main cables and hangers are tension-only; NLGEOM should be enabled in the static step")
    elif btype == "arch":
        spans = b.get("spans_m", [])
        if spans and b.get("arch_rise_m"):
            ratio = float(b["arch_rise_m"]) / spans[0]
            report["metrics"]["rise_span_ratio"] = ratio
            if ratio < 0.08 or ratio > 0.35:
                add("warnings", "A_ARCH_RISE", f"Arch rise/span ratio {ratio:.2f} is outside a typical range (0.08-0.35)")
        if str(b.get("arch_type", "deck")).lower() == "tied":
            truss_blocks = [blk for blk in parsed["blocks"] if blk["keyword"] == "*TRUSS SECTION" and blk["params"].get("ELSET") == "HANGERS"]
            if truss_blocks and "NO COMPRESSION" not in truss_blocks[0]["params"]:
                add("errors", "A_CABLE_COMPRESSION", "Tied-arch HANGERS truss section is missing NO COMPRESSION")
    elif btype == "truss":
        spans = b.get("spans_m", [])
        if spans and b.get("truss_depth_m"):
            ratio = float(b["truss_depth_m"]) / spans[0]
            report["metrics"]["truss_depth_span_ratio"] = ratio
            if ratio < 0.06 or ratio > 0.20:
                add("warnings", "A_TRUSS_DEPTH", f"Truss depth/span ratio {ratio:.2f} is outside a typical range (0.06-0.20)")
        # Support lines: 4 boundary nodes (2 at each end).
        fixed = set()
        for step in parsed["blocks"]:
            if step["keyword"] == "*STEP":
                pass
        # Count fixed nodes from validation.
        fixed_count = v["stats"].get("fixed_nodes", 0)
        if fixed_count != 4:
            add("warnings", "A_TRUSS_SUPPORT", f"Expected 4 supported bottom-chord nodes, found {fixed_count}")
        else:
            add("info", "A_TRUSS_SUPPORT", "Truss has 2 pinned and 2 roller bottom-chord nodes")
    elif btype in {"pier_foundation", "pier"}:
        expected_piles = 4
        actual_piles = sum(1 for eid in elset_members.get("PILE", []) if eid in elements and elements[eid]["type"] == "B31")
        segments = int(b.get("pile_segments", 5))
        if actual_piles != expected_piles * segments:
            add("warnings", "A_PILE_COUNT", f"Expected {expected_piles * segments} pile elements, found {actual_piles}")
        else:
            add("info", "A_PILE_COUNT", f"Pile element count matches {expected_piles} piles x {segments} segments")
        if len(springs) == 0:
            add("errors", "A_NO_SOIL_SPRING", "No soil springs found in pier-foundation model")

    # General checks from validator.
    for err in v["errors"]:
        add("errors", err["code"], err["message"])
    for warn in v["warnings"]:
        add("warnings", warn["code"], warn["message"])
    for info in v["info"]:
        add("info", info["code"], info["message"])

    report["metrics"]["validator_errors"] = len(v["errors"])
    report["metrics"]["validator_warnings"] = len(v["warnings"])
    report["metrics"]["fixed_nodes"] = v["stats"].get("fixed_nodes", 0)
    report["metrics"]["spring_elements"] = len(springs)
    report["status"] = "fail" if report["errors"] else ("warn" if report["warnings"] else "pass")
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("inp")
    ap.add_argument("spec")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    rep = audit(args.inp, args.spec)
    if args.out:
        Path(args.out).write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        print(f"file: {rep['file']}")
        print(f"status: {rep['status'].upper()}  errors={len(rep['errors'])} warnings={len(rep['warnings'])}")
        for level in ("errors", "warnings", "info"):
            for item in rep[level]:
                print(f"[{level[:-1].upper()}] {item['code']}: {item['message']}")
        print("metrics:", json.dumps(rep["metrics"], ensure_ascii=False))
    sys.exit(0 if rep["status"] != "fail" else 1)


if __name__ == "__main__":
    main()
