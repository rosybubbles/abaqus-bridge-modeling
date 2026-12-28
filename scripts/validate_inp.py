#!/usr/bin/env python3
"""Static validator for Abaqus bridge input decks.

This is a syntax, reference, and modelling-consistency checker. It does not
replace the Abaqus solver and cannot prove convergence or physical accuracy.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

from inp_parser import parse_inp, nums, ints, is_number

ELEMENT_NODES = {
    "B31": 2, "B32": 3, "B33": 3, "T3D2": 2, "T3D3": 3,
    "SPRINGA": 2, "SPRING1": 1, "SPRING2": 2, "CONN3D2": 2,
    "C3D4": 4, "C3D8R": 8, "C3D8I": 8, "C3D8": 8, "C3D20R": 20, "C3D20": 20,
    "C3D10": 10, "C3D6": 6, "C3D15": 15,
    "S4R": 4, "S4": 4, "S8R": 8, "S8": 8, "S3": 3, "S3R": 3, "SC8R": 8, "SC6R": 6,
    "MASS": 1, "R3D4": 4, "R3D3": 3, "COH3D8": 8, "COH3D6": 6,
    "CIN3D8": 8, "DASHPOTA": 2,
}
SHELL_TYPES = {"S4R", "S4", "S8R", "S8", "S3", "S3R", "SC8R", "SC6R"}
SOLID_TYPES = {"C3D4", "C3D8R", "C3D8I", "C3D8", "C3D20R", "C3D20", "C3D10", "C3D6", "C3D15", "CIN3D8"}
BEAM_TYPES = {"B31", "B32", "B33"}
TRUSS_TYPES = {"T3D2", "T3D3"}
COHESIVE_TYPES = {"COH3D8", "COH3D6"}
SPRING_TYPES = {"SPRINGA", "SPRING1", "SPRING2"}
CONNECTOR_TYPES = {"CONN3D2"}

KNOWN_KEYWORDS = {
    "*HEADING", "*NODE", "*ELEMENT", "*NSET", "*ELSET", "*MATERIAL", "*ELASTIC", "*DENSITY",
    "*EXPANSION", "*PLASTIC", "*CONCRETE DAMAGED PLASTICITY", "*CONCRETE COMPRESSION HARDENING",
    "*CONCRETE TENSION STIFFENING", "*CONCRETE COMPRESSION DAMAGE", "*CONCRETE TENSION DAMAGE",
    "*MOHR COULOMB", "*MOHR COULOMB HARDENING", "*DRUCKER PRAGER", "*DRUCKER PRAGER HARDENING",
    "*BEAM SECTION", "*BEAM GENERAL SECTION", "*SHELL SECTION", "*SOLID SECTION", "*TRUSS SECTION",
    "*SPRING", "*CONNECTOR SECTION", "*CONNECTOR BEHAVIOR", "*CONNECTOR ELASTICITY",
    "*CONNECTOR DAMPING", "*COHESIVE SECTION", "*REBAR LAYER", "*EQUATION", "*TIE", "*COUPLING",
    "*RIGID BODY", "*MPC", "*SURFACE", "*SURFACE INTERACTION", "*FRICTION", "*CONTACT PAIR",
    "*EMBEDDED REGION", "*STEP", "*END STEP", "*STATIC", "*DYNAMIC", "*FREQUENCY", "*BUCKLE",
    "*HEAT TRANSFER", "*COUPLED TEMPERATURE-DISPLACEMENT", "*SOILS", "*STEADY STATE DYNAMICS",
    "*MODAL DYNAMIC", "*DIRECT CYCLIC", "*ACOUSTIC", "*BOUNDARY", "*CLOAD", "*DLOAD", "*TEMPERATURE",
    "*INITIAL CONDITIONS", "*OUTPUT", "*NODE OUTPUT", "*ELEMENT OUTPUT", "*ENERGY OUTPUT",
    "*AMPLITUDE", "*RESTART", "*MODEL CHANGE", "*MASS", "*SECTION CONTROLS", "*PERMEABILITY",
    "*CONDUCTIVITY", "*SPECIFIC HEAT", "*FILM", "*RADIATE", "*DFLUX", "*USER MATERIAL", "*DEPVAR",
    "*VISCOELASTIC", "*CREEP", "*HYPERELASTIC", "*USER ELEMENT", "*SUBSTRUCTURE",
}
PROCEDURES = {
    "*STATIC", "*DYNAMIC", "*FREQUENCY", "*BUCKLE", "*HEAT TRANSFER",
    "*COUPLED TEMPERATURE-DISPLACEMENT", "*SOILS", "*STEADY STATE DYNAMICS",
    "*MODAL DYNAMIC", "*DIRECT CYCLIC", "*ACOUSTIC",
}


def _add(result: dict, level: str, code: str, message: str) -> None:
    result[level].append({"code": code, "message": message})


def validate(path: str | Path) -> dict:
    parsed = parse_inp(path)
    blocks = parsed["blocks"]
    result = {"file": str(path), "errors": [], "warnings": [], "info": [], "stats": {}, "units": None}
    nodes: dict[int, tuple[float, float, float]] = {}
    elements: dict[int, dict] = {}
    nsets: dict[str, list[int]] = {}
    elsets: dict[str, list[int]] = {}
    materials: dict[str, set[str]] = defaultdict(set)
    material_data: dict[str, dict] = defaultdict(dict)
    sections = []
    springs = []
    connectors = []
    equations = []
    ties = []
    steps = []
    boundaries = []
    cloads = []
    dloads = []
    outputs = 0
    current_material = None
    current_section = None
    current_behavior = None
    in_step = None
    current_output = None
    unit_comment = None
    for c in parsed["comments"]:
        if "UNITS:" in c.upper():
            unit_comment = c.split(":", 1)[1].strip()
            break
    result["units"] = unit_comment

    for idx, b in enumerate(blocks):
        kw, params, data = b["keyword"], b["params"], b["data"]
        if kw not in KNOWN_KEYWORDS:
            _add(result, "warnings", "W_UNKNOWN_KEYWORD", f"Unrecognized keyword {kw}; verify against the target Abaqus release.")
        if kw == "*NODE":
            for line in data:
                vals = nums(line)
                if len(vals) < 4:
                    _add(result, "errors", "E_NODE_DATA", f"*NODE line needs id, x, y, z: {line!r}")
                    continue
                nid = int(vals[0])
                if nid in nodes:
                    _add(result, "errors", "E_DUP_NODE", f"Duplicate node id {nid}")
                nodes[nid] = (vals[1], vals[2], vals[3])
        elif kw == "*ELEMENT":
            etype = params.get("TYPE", "").upper()
            if not etype:
                _add(result, "errors", "E_ELEMENT_TYPE", "*ELEMENT is missing TYPE")
                continue
            if etype not in ELEMENT_NODES:
                _add(result, "warnings", "W_ELEMENT_TYPE", f"Unknown element type {etype}; connectivity not checked.")
            need = ELEMENT_NODES.get(etype)
            elset_param = params.get("ELSET")
            for line in data:
                vals = ints(line)
                if len(vals) < 2:
                    _add(result, "errors", "E_ELEMENT_DATA", f"*ELEMENT line too short: {line!r}")
                    continue
                eid = vals[0]
                conn = vals[1:]
                if eid in elements:
                    _add(result, "errors", "E_DUP_ELEMENT", f"Duplicate element id {eid}")
                if need is not None and len(conn) != need:
                    _add(result, "errors", "E_CONNECTIVITY", f"{etype} element {eid} has {len(conn)} nodes; expected {need}")
                elements[eid] = {"type": etype, "nodes": conn, "elset": elset_param}
                if elset_param:
                    elsets.setdefault(elset_param, []).append(eid)
        elif kw == "*NSET":
            name = params.get("NSET", "")
            if not name:
                _add(result, "errors", "E_NSET_NAME", "*NSET is missing NSET")
                continue
            if params.get("GENERATE") == "TRUE":
                for line in data:
                    vals = ints(line)
                    if len(vals) >= 3:
                        nsets.setdefault(name, []).extend(range(vals[0], vals[1] + 1, vals[2]))
            else:
                for line in data:
                    for v in ints(line):
                        nsets.setdefault(name, []).append(v)
        elif kw == "*ELSET":
            name = params.get("ELSET", "")
            if not name:
                _add(result, "errors", "E_ELSET_NAME", "*ELSET is missing ELSET")
                continue
            if params.get("GENERATE") == "TRUE":
                for line in data:
                    vals = ints(line)
                    if len(vals) >= 3:
                        elsets.setdefault(name, []).extend(range(vals[0], vals[1] + 1, vals[2]))
            else:
                for line in data:
                    for v in ints(line):
                        elsets.setdefault(name, []).append(v)
        elif kw == "*MATERIAL":
            current_material = params.get("NAME", "")
            if not current_material:
                _add(result, "errors", "E_MAT_NAME", "*MATERIAL is missing NAME")
        elif current_material and kw in {
            "*ELASTIC", "*DENSITY", "*EXPANSION", "*PLASTIC", "*CONCRETE DAMAGED PLASTICITY",
            "*CONCRETE COMPRESSION HARDENING", "*CONCRETE TENSION STIFFENING",
            "*CONCRETE COMPRESSION DAMAGE", "*CONCRETE TENSION DAMAGE", "*MOHR COULOMB",
            "*MOHR COULOMB HARDENING", "*DRUCKER PRAGER", "*DRUCKER PRAGER HARDENING",
            "*CONDUCTIVITY", "*SPECIFIC HEAT", "*VISCOELASTIC", "*CREEP", "*HYPERELASTIC",
            "*USER MATERIAL", "*DEPVAR", "*FAIL STRESS", "*DAMAGE INITIATION",
        }:
            materials[current_material].add(kw)
            material_data[current_material][kw] = data
        elif kw in {"*BEAM SECTION", "*BEAM GENERAL SECTION", "*SHELL SECTION", "*SOLID SECTION",
                    "*TRUSS SECTION", "*COHESIVE SECTION"}:
            current_section = {"keyword": kw, "params": params, "data": data}
            sections.append(current_section)
        elif kw == "*SPRING":
            springs.append({"params": params, "data": data})
        elif kw == "*CONNECTOR SECTION":
            connectors.append({"params": params, "data": data})
        elif kw == "*CONNECTOR BEHAVIOR":
            current_behavior = params.get("NAME", "")
        elif kw == "*EQUATION":
            try:
                nterms = ints(data[0])[0]
            except Exception:
                _add(result, "errors", "E_EQUATION", f"*EQUATION missing term count near block {idx}")
                continue
            terms = []
            for line in data[1:1 + nterms]:
                vals = nums(line)
                if len(vals) < 3:
                    _add(result, "errors", "E_EQUATION", f"*EQUATION term needs node, dof, coeff: {line!r}")
                    continue
                terms.append((int(vals[0]), int(vals[1]), vals[2]))
            if len(terms) != nterms:
                _add(result, "errors", "E_EQUATION", f"*EQUATION declares {nterms} terms but has {len(terms)}")
            equations.append(terms)
        elif kw == "*TIE":
            ties.append({"params": params, "data": data})
        elif kw == "*STEP":
            in_step = {"name": params.get("NAME", f"Step-{len(steps)+1}"), "params": params,
                       "procedures": [], "boundaries": [], "cloads": [], "dloads": [], "outputs": 0}
            steps.append(in_step)
        elif kw == "*END STEP":
            in_step = None
        elif in_step is not None:
            if kw in PROCEDURES:
                in_step["procedures"].append((kw, params, data))
            elif kw == "*BOUNDARY":
                in_step["boundaries"].extend(data)
            elif kw == "*CLOAD":
                in_step["cloads"].extend(data)
            elif kw == "*DLOAD":
                in_step["dloads"].extend(data)
            elif kw == "*OUTPUT":
                in_step["outputs"] += 1
                outputs += 1
        elif kw == "*OUTPUT":
            outputs += 1

    # ------------------------------------------------------------ basic checks
    if not nodes:
        _add(result, "errors", "E_NO_NODES", "No nodes were parsed")
    if not elements:
        _add(result, "errors", "E_NO_ELEMENTS", "No elements were parsed")
    if not steps:
        _add(result, "errors", "E_NO_STEPS", "No *STEP blocks were parsed")
    if outputs == 0:
        _add(result, "warnings", "W_NO_OUTPUT", "No *OUTPUT request found; the ODB may not contain needed results")

    # Nodes and sets.
    for name, ids in nsets.items():
        for nid in ids:
            if nid not in nodes:
                _add(result, "errors", "E_NSET_REF", f"Node set {name} references missing node {nid}")
    for name, ids in elsets.items():
        for eid in ids:
            if eid not in elements:
                _add(result, "errors", "E_ELSET_REF", f"Element set {name} references missing element {eid}")
    for eid, e in elements.items():
        for nid in e["nodes"]:
            if nid not in nodes:
                _add(result, "errors", "E_ELEMENT_NODE", f"Element {eid} references missing node {nid}")

    # Materials and sections.
    section_assigned: dict[int, list[str]] = defaultdict(list)
    element_material: dict[int, str] = {}
    for sec in sections:
        kw, params, data = sec["keyword"], sec["params"], sec["data"]
        elset = params.get("ELSET", "")
        mat = params.get("MATERIAL", "")
        if not elset:
            _add(result, "errors", "E_SECTION_ELSET", f"{kw} is missing ELSET")
            continue
        if elset not in elsets:
            _add(result, "errors", "E_SECTION_SET", f"{kw} references missing element set {elset}")
            continue
        ids = elsets[elset]
        if not ids:
            _add(result, "errors", "E_SECTION_EMPTY", f"{kw} references empty element set {elset}")
        if mat and mat not in materials:
            _add(result, "errors", "E_SECTION_MAT", f"{kw} references missing material {mat}")
        if mat:
            for eid in ids:
                element_material[eid] = mat
        for eid in ids:
            section_assigned[eid].append(kw)
        if kw in {"*BEAM SECTION", "*SHELL SECTION", "*SOLID SECTION", "*TRUSS SECTION", "*COHESIVE SECTION"}:
            if not mat:
                _add(result, "errors", "E_SECTION_MAT", f"{kw} is missing MATERIAL")
        if kw == "*BEAM SECTION":
            if not params.get("SECTION"):
                _add(result, "errors", "E_BEAM_SECTION", "*BEAM SECTION is missing SECTION=type")
            if len(data) < 2:
                _add(result, "errors", "E_BEAM_DATA", "*BEAM SECTION needs a section data line and an orientation line")
            else:
                try:
                    dims = nums(data[0])
                    if len(dims) < 2 or any(v <= 0 for v in dims[:2]):
                        _add(result, "errors", "E_BEAM_DIMS", f"*BEAM SECTION dimensions must be positive: {data[0]!r}")
                except ValueError as exc:
                    _add(result, "errors", "E_BEAM_DIMS", str(exc))
                try:
                    ori = nums(data[1])
                    if len(ori) < 3 or all(abs(v) < 1e-12 for v in ori[:3]):
                        _add(result, "errors", "E_BEAM_ORI", f"*BEAM SECTION orientation vector invalid: {data[1]!r}")
                except ValueError as exc:
                    _add(result, "errors", "E_BEAM_ORI", str(exc))
            for eid in ids:
                if elements[eid]["type"] not in BEAM_TYPES:
                    _add(result, "errors", "E_BEAM_TYPE", f"Beam section {elset} assigned to non-beam element {eid} ({elements[eid]['type']})")
        elif kw == "*SHELL SECTION":
            if not data:
                _add(result, "errors", "E_SHELL_DATA", "*SHELL SECTION is missing thickness data")
            else:
                try:
                    vals = nums(data[0])
                    if not vals or vals[0] <= 0:
                        _add(result, "errors", "E_SHELL_THICK", f"*SHELL SECTION thickness must be positive: {data[0]!r}")
                except ValueError as exc:
                    _add(result, "errors", "E_SHELL_THICK", str(exc))
            for eid in ids:
                if elements[eid]["type"] not in SHELL_TYPES:
                    _add(result, "errors", "E_SHELL_TYPE", f"Shell section {elset} assigned to non-shell element {eid} ({elements[eid]['type']})")
        elif kw == "*SOLID SECTION":
            for eid in ids:
                if elements[eid]["type"] not in SOLID_TYPES:
                    _add(result, "warnings", "W_SOLID_TYPE", f"Solid section {elset} assigned to {elements[eid]['type']} element {eid}")
        elif kw == "*TRUSS SECTION":
            if not data:
                _add(result, "errors", "E_TRUSS_DATA", "*TRUSS SECTION is missing area")
            else:
                try:
                    area = nums(data[0])[0]
                    if area <= 0:
                        _add(result, "errors", "E_TRUSS_AREA", f"*TRUSS SECTION area must be positive: {data[0]!r}")
                except Exception:
                    _add(result, "errors", "E_TRUSS_AREA", f"*TRUSS SECTION area invalid: {data[0]!r}")
            for eid in ids:
                if elements[eid]["type"] not in TRUSS_TYPES:
                    _add(result, "errors", "E_TRUSS_TYPE", f"Truss section {elset} assigned to non-truss element {eid} ({elements[eid]['type']})")
        elif kw == "*COHESIVE SECTION":
            for eid in ids:
                if elements[eid]["type"] not in COHESIVE_TYPES:
                    _add(result, "errors", "E_COH_TYPE", f"Cohesive section {elset} assigned to {elements[eid]['type']} element {eid}")

    for sp in springs:
        elset = sp["params"].get("ELSET", "")
        if not elset:
            _add(result, "errors", "E_SPRING_ELSET", "*SPRING is missing ELSET")
            continue
        if elset not in elsets:
            _add(result, "errors", "E_SPRING_SET", f"*SPRING references missing element set {elset}")
            continue
        if not sp["data"]:
            _add(result, "errors", "E_SPRING_DATA", f"*SPRING {elset} is missing stiffness")
        else:
            try:
                k = nums(sp["data"][0])[0]
                if k <= 0:
                    _add(result, "errors", "E_SPRING_K", f"*SPRING {elset} stiffness must be positive")
            except Exception:
                _add(result, "errors", "E_SPRING_K", f"*SPRING {elset} stiffness is not numeric")
        for eid in elsets[elset]:
            section_assigned[eid].append("*SPRING")
            if elements[eid]["type"] not in SPRING_TYPES:
                _add(result, "errors", "E_SPRING_TYPE", f"*SPRING {elset} assigned to non-spring element {eid} ({elements[eid]['type']})")

    for con in connectors:
        elset = con["params"].get("ELSET", "")
        if not elset or elset not in elsets:
            _add(result, "errors", "E_CONNECTOR_SET", f"*CONNECTOR SECTION references missing/empty ELSET {elset!r}")
            continue
        for eid in elsets[elset]:
            section_assigned[eid].append("*CONNECTOR SECTION")
            if elements[eid]["type"] not in CONNECTOR_TYPES:
                _add(result, "errors", "E_CONNECTOR_TYPE", f"Connector section {elset} assigned to {elements[eid]['type']} element {eid}")

    # Every element should have a section/spring/connector assignment.
    for eid, e in elements.items():
        etype = e["type"]
        if etype in {"B31", "B32", "B33", "T3D2", "T3D3", "C3D4", "C3D8R", "C3D8I", "C3D8", "C3D20R",
                     "C3D20", "C3D10", "S4R", "S4", "S8R", "S8", "S3", "S3R", "SC8R", "COH3D8", "CIN3D8"}:
            if not section_assigned.get(eid):
                _add(result, "errors", "E_NO_SECTION", f"Element {eid} ({etype}) has no section/spring/connector assignment")
            elif len(section_assigned[eid]) > 1:
                _add(result, "warnings", "W_MULTI_SECTION", f"Element {eid} has multiple section assignments: {section_assigned[eid]}")
        elif etype in SPRING_TYPES:
            if not section_assigned.get(eid):
                _add(result, "errors", "E_NO_SPRING", f"Spring element {eid} has no *SPRING definition")
        elif etype in CONNECTOR_TYPES:
            if not section_assigned.get(eid):
                _add(result, "errors", "E_NO_CONNECTOR", f"Connector element {eid} has no *CONNECTOR SECTION")
        elif etype in {"R3D4", "R3D3"}:
            pass
        elif etype == "MASS":
            pass

    # Material completeness.
    for mat, kws in materials.items():
        if "*ELASTIC" not in kws and "*HYPERELASTIC" not in kws and "*USER MATERIAL" not in kws and "*MOHR COULOMB" not in kws and "*DRUCKER PRAGER" not in kws:
            _add(result, "warnings", "W_MAT_STIFF", f"Material {mat} has no elastic/hyperelastic/user stiffness definition")
        if "*CONCRETE DAMAGED PLASTICITY" in kws:
            if "*CONCRETE COMPRESSION HARDENING" not in kws:
                _add(result, "warnings", "W_CDP_HARD", f"Material {mat} uses CDP without *CONCRETE COMPRESSION HARDENING")
            if "*CONCRETE TENSION STIFFENING" not in kws:
                _add(result, "warnings", "W_CDP_TENS", f"Material {mat} uses CDP without *CONCRETE TENSION STIFFENING")
        if "*DENSITY" not in kws:
            # Only warn if the material is used by an element in a gravity/modal/dynamic step; checked below.
            pass

    # Equations.
    constrained: dict[tuple[int, int], int] = Counter()
    for terms in equations:
        for nid, dof, coeff in terms:
            if nid not in nodes:
                _add(result, "errors", "E_EQUATION_NODE", f"*EQUATION references missing node {nid}")
            if not (1 <= dof <= 6):
                _add(result, "errors", "E_EQUATION_DOF", f"*EQUATION DOF {dof} outside 1..6")
            if not math.isfinite(coeff):
                _add(result, "errors", "E_EQUATION_COEFF", f"*EQUATION coefficient is not finite")
            constrained[(nid, dof)] += 1
    for (nid, dof), count in constrained.items():
        if count > 1:
            _add(result, "warnings", "W_EQUATION_DUP", f"Node {nid} DOF {dof} appears in {count} equation terms; check for redundant constraints")

    # Steps, boundaries, loads.
    fixed_nodes: set[int] = set()
    referenced_nodes: set[int] = set()
    for step in steps:
        if not step["procedures"]:
            _add(result, "errors", "E_STEP_PROC", f"Step {step['name']} has no analysis procedure")
        if step["outputs"] == 0:
            _add(result, "warnings", "W_STEP_OUTPUT", f"Step {step['name']} has no *OUTPUT request")
        for kw, params, data in step["procedures"]:
            if kw == "*FREQUENCY":
                try:
                    nmodes = ints(data[0])[0] if data else 0
                    if nmodes <= 0:
                        _add(result, "errors", "E_FREQ_MODES", f"Step {step['name']}: *FREQUENCY needs positive mode count")
                except Exception:
                    _add(result, "errors", "E_FREQ_MODES", f"Step {step['name']}: invalid *FREQUENCY data")
            elif kw == "*STATIC":
                if not data:
                    _add(result, "errors", "E_STATIC_DATA", f"Step {step['name']}: *STATIC missing increment data")
                else:
                    try:
                        vals = nums(data[0])
                        if len(vals) < 4:
                            _add(result, "warnings", "W_STATIC_DATA", f"Step {step['name']}: *STATIC has fewer than 4 increment controls")
                    except ValueError as exc:
                        _add(result, "errors", "E_STATIC_DATA", str(exc))
            elif kw == "*DYNAMIC":
                if not data:
                    _add(result, "errors", "E_DYNAMIC_DATA", f"Step {step['name']}: *DYNAMIC missing time data")
        for line in step["boundaries"]:
            parts = [p.strip() for p in line.split(",") if p.strip()]
            if not parts:
                continue
            target = parts[0]
            if is_number(target):
                nid = int(float(target))
                if nid not in nodes:
                    _add(result, "errors", "E_BOUNDARY_NODE", f"Boundary references missing node {nid}")
                else:
                    fixed_nodes.add(nid)
                    referenced_nodes.add(nid)
                if len(parts) >= 2 and parts[1].upper() in {"ENCASTRE", "PINNED", "XSYMM", "YSYMM", "ZSYMM", "XASYMM", "YASYMM", "ZASYMM"}:
                    continue
                if len(parts) >= 3:
                    try:
                        d1, d2 = int(float(parts[1])), int(float(parts[2]))
                        if not (1 <= d1 <= d2 <= 6):
                            _add(result, "errors", "E_BOUNDARY_DOF", f"Boundary DOFs invalid in {line!r}")
                    except ValueError:
                        _add(result, "errors", "E_BOUNDARY_DOF", f"Boundary DOF not integer in {line!r}")
            else:
                if target not in nsets:
                    _add(result, "errors", "E_BOUNDARY_SET", f"Boundary references missing node set {target}")
                else:
                    fixed_nodes.update(nsets[target])
                    referenced_nodes.update(nsets[target])
        for line in step["cloads"]:
            parts = [p.strip() for p in line.split(",") if p.strip()]
            if len(parts) < 3:
                _add(result, "errors", "E_CLOAD", f"*CLOAD line needs node, dof, magnitude: {line!r}")
                continue
            target = parts[0]
            if is_number(target):
                nid = int(float(target))
                if nid not in nodes:
                    _add(result, "errors", "E_CLOAD_NODE", f"*CLOAD references missing node {nid}")
                else:
                    referenced_nodes.add(nid)
            elif target in nsets:
                referenced_nodes.update(nsets[target])
            else:
                _add(result, "errors", "E_CLOAD_SET", f"*CLOAD references missing node/set {target}")
            try:
                dof = int(float(parts[1]))
                mag = float(parts[2])
                if not (1 <= dof <= 6):
                    _add(result, "errors", "E_CLOAD_DOF", f"*CLOAD DOF invalid in {line!r}")
                if not math.isfinite(mag):
                    _add(result, "errors", "E_CLOAD_MAG", f"*CLOAD magnitude not finite in {line!r}")
            except ValueError:
                _add(result, "errors", "E_CLOAD_VALUE", f"*CLOAD values invalid in {line!r}")
        for line in step["dloads"]:
            parts = [p.strip() for p in line.split(",") if p.strip()]
            if len(parts) < 3:
                _add(result, "errors", "E_DLOAD", f"*DLOAD line needs elset, type, magnitude: {line!r}")
                continue
            target, dtype = parts[0], parts[1].upper()
            if target not in elsets:
                _add(result, "errors", "E_DLOAD_SET", f"*DLOAD references missing element set {target}")
                continue
            if dtype == "GRAV":
                if len(parts) < 6:
                    _add(result, "errors", "E_DLOAD_GRAV", f"Gravity needs magnitude and direction: {line!r}")
                else:
                    try:
                        mag = float(parts[2]); vec = [float(x) for x in parts[3:6]]
                        if mag == 0 or all(abs(x) < 1e-12 for x in vec):
                            _add(result, "errors", "E_DLOAD_GRAV", f"Gravity magnitude/direction is zero: {line!r}")
                    except ValueError:
                        _add(result, "errors", "E_DLOAD_GRAV", f"Gravity values invalid: {line!r}")
                for eid in elsets[target]:
                    mat = element_material.get(eid)
                    if mat and "*DENSITY" not in materials.get(mat, set()):
                        _add(result, "errors", "E_GRAV_DENSITY", f"Gravity on set {target} includes material {mat} with no *DENSITY")
                        break
            elif dtype == "P":
                try:
                    float(parts[2])
                except ValueError:
                    _add(result, "errors", "E_DLOAD_P", f"Pressure magnitude invalid: {line!r}")

    # Zero-length springs, orphan nodes, duplicate coordinates.
    for eid, e in elements.items():
        if e["type"] == "SPRINGA" and len(e["nodes"]) == 2:
            n0, n1 = e["nodes"]
            if n0 in nodes and n1 in nodes:
                p0, p1 = nodes[n0], nodes[n1]
                dist = math.dist(p0, p1)
                if dist < 1e-9:
                    _add(result, "errors", "E_ZERO_SPRING", f"SPRINGA element {eid} has zero length between nodes {n0} and {n1}")
                elif dist < 1e-6:
                    _add(result, "warnings", "W_SHORT_SPRING", f"SPRINGA element {eid} is very short ({dist:.3g})")
        if e["type"] in {"MASS", "R3D4"}:
            referenced_nodes.update(e["nodes"])
    used_nodes = set()
    for e in elements.values():
        used_nodes.update(e["nodes"])
    for terms in equations:
        for nid, _, _ in terms:
            referenced_nodes.add(nid)
            used_nodes.add(nid)
    for nid in nodes:
        if nid not in used_nodes and nid not in referenced_nodes:
            _add(result, "warnings", "W_ORPHAN_NODE", f"Node {nid} is not used by any element, boundary, load, or equation")
    coords: dict[tuple[int, int, int], list[int]] = defaultdict(list)
    for nid, (x, y, z) in nodes.items():
        coords[(round(x * 1e6), round(y * 1e6), round(z * 1e6))].append(nid)
    for key, ids in coords.items():
        if len(ids) > 1:
            _add(result, "warnings", "W_DUP_COORD", f"Nodes {ids[:6]} share coordinates {tuple(v / 1e6 for v in key)}; verify whether they should be merged")

    # Connected components and support.
    parent = {nid: nid for nid in nodes}

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for e in elements.values():
        ns = [n for n in e["nodes"] if n in parent]
        for n in ns[1:]:
            union(ns[0], n)
    for terms in equations:
        ns = [n for n, _, _ in terms if n in parent]
        for n in ns[1:]:
            union(ns[0], n)
    comps = defaultdict(list)
    for nid in nodes:
        comps[find(nid)].append(nid)
    if len(comps) > 1:
        for root, ids in comps.items():
            if not any(n in fixed_nodes for n in ids):
                _add(result, "warnings", "W_FREE_COMPONENT", f"Component with {len(ids)} nodes (e.g. {ids[:4]}) has no boundary support; check connectivity")

    # Unit heuristics.
    all_E = []
    for mat, kws in materials.items():
        if "*ELASTIC" in kws:
            data = material_data[mat].get("*ELASTIC", [])
            if data:
                try:
                    all_E.append(nums(data[0])[0])
                except Exception:
                    pass
    if all_E:
        max_E = max(all_E)
        densities = []
        for mat, kws in materials.items():
            if "*DENSITY" in kws:
                data = material_data[mat].get("*DENSITY", [])
                if data:
                    try:
                        densities.append(nums(data[0])[0])
                    except Exception:
                        pass
        if unit_comment:
            if "SI" in unit_comment.upper() and "M" in unit_comment.upper() and "PA" in unit_comment.upper():
                if max_E < 1e7:
                    _add(result, "errors", "E_UNIT_E", f"SI units declared but max E={max_E:.3g} is too small for Pa")
                if densities and max(densities) < 1.0:
                    _add(result, "errors", "E_UNIT_RHO", f"SI units declared but density={max(densities):.3g} is too small for kg/m3")
        elif max_E < 1e6 and densities and max(densities) < 1e-3:
            _add(result, "info", "I_UNIT_MM", "Likely mm-t-s-N-MPa unit system (E in MPa, density in t/mm3); confirm the unit comment.")
        elif max_E > 1e7 and densities and max(densities) > 100:
            _add(result, "info", "I_UNIT_SI", "Likely SI m-kg-s-N-Pa unit system; confirm the unit comment.")
        else:
            _add(result, "warnings", "W_UNIT_AMBIGUOUS", "Could not infer a coherent unit system from E and density; add a ** UNITS comment and verify.")

    # Spring stiffness units heuristic (very rough).
    for sp in springs:
        if sp["data"]:
            try:
                k = nums(sp["data"][0])[0]
                if k > 1e15 or k < 1e-6:
                    _add(result, "warnings", "W_SPRING_MAG", f"Spring stiffness {k:.3g} is extreme; verify units")
            except Exception:
                pass

    result["stats"] = {
        "nodes": len(nodes), "elements": len(elements),
        "element_types": dict(Counter(e["type"] for e in elements.values())),
        "materials": len(materials), "sections": len(sections), "springs": len(springs),
        "equations": len(equations), "steps": len(steps),
        "node_sets": len(nsets), "element_sets": len(elsets),
        "fixed_nodes": len(fixed_nodes), "components": len(comps),
        "element_sets_used": sorted(elsets.keys()),
    }
    result["ok"] = len(result["errors"]) == 0
    return result


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("inp")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = validate(args.inp)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"file: {res['file']}")
        print(f"status: {'PASS' if res['ok'] else 'FAIL'}  errors={len(res['errors'])} warnings={len(res['warnings'])}")
        for level in ("errors", "warnings", "info"):
            for item in res[level]:
                print(f"[{level[:-1].upper()}] {item['code']}: {item['message']}")
        print("stats:", json.dumps(res["stats"], ensure_ascii=False))
    sys.exit(0 if res["ok"] else 1)


if __name__ == "__main__":
    main()
