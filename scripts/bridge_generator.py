"""Parametric, deterministic Abaqus bridge generators.

The generators produce a physically structured starter deck, not a black-box
surrogate. Every assumption is written to the model card and audited by
validate_inp.py / audit_realism.py.
"""
from __future__ import annotations

import copy
import math
from typing import Any

from inp_model import InpModel, fmt

DEFAULT_SPEC: dict[str, Any] = {
    "project": {"name": "ABAQUS bridge model", "description": ""},
    "bridge": {
        "type": "girder",
        "spans_m": [30.0],
        "deck_width_m": 12.0,
        "deck_depth_m": 1.5,
        "girder_count": 4,
        "girder_width_m": 0.8,
        "transverse_beam_width_m": 0.35,
        "transverse_beam_depth_m": 1.3,
        "transverse_spacing_m": 5.0,
        "pier_height_m": 8.0,
        "pier_width_m": 1.6,
        "pier_depth_m": 1.2,
        "pier_cap_depth_m": 1.2,
        "pier_cap_width_m": 1.8,
        "bearing_height_m": 0.2,
        "bearing_vertical_stiffness_N_per_m": 2.0e9,
        "elements_per_span": 10,
        "material_type": "concrete",
        "material_name": "C50",
        "E_Pa": 3.45e10,
        "nu": 0.2,
        "density_kg_m3": 2500.0,
        "alpha_per_K": 1.0e-5,
        "zero_temperature_K": 20.0,
        "live_load_total_N": 500000.0,
        "material_model": "elastic",
        "fc_Pa": 40.0e6,
        "ft_Pa": 2.6e6,
    },
    "analysis": {
        "types": ["static", "modal"],
        "modal_modes": 10,
        "moving_load": False,
    },
}


def deep_merge(base: dict, override: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in (override or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def positive(value: Any, name: str) -> float:
    try:
        v = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be numeric, got {value!r}")
    if not math.isfinite(v) or v <= 0:
        raise ValueError(f"{name} must be positive and finite, got {value!r}")
    return v


def nonnegative(value: Any, name: str) -> float:
    try:
        v = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be numeric, got {value!r}")
    if not math.isfinite(v) or v < 0:
        raise ValueError(f"{name} must be non-negative and finite, got {value!r}")
    return v


def add_structural_material(m: InpModel, name: str, E: float, nu: float, rho: float,
                            alpha: float, zero_temp: float, cdp: bool = False,
                            fc: float = 40e6, ft: float = 2.6e6) -> None:
    lines = [
        f"*MATERIAL, NAME={name}",
        "*ELASTIC, TYPE=ISOTROPIC",
        f"{fmt(E)}, {fmt(nu)}",
        "*DENSITY",
        fmt(rho),
        f"*EXPANSION, ZERO={fmt(zero_temp)}",
        fmt(alpha),
    ]
    if cdp:
        lines += [
            "*CONCRETE DAMAGED PLASTICITY",
            "30., 0.1, 1.16, 0.6667, 0.0005",
            "*CONCRETE COMPRESSION HARDENING",
            f"{fmt(fc)}, 0.",
            f"{fmt(0.75 * fc)}, 0.0015",
            f"{fmt(0.50 * fc)}, 0.0035",
            "*CONCRETE TENSION STIFFENING, TYPE=STRAIN",
            f"{fmt(ft)}, 0.",
            f"{fmt(0.40 * ft)}, 0.0002",
            f"{fmt(0.08 * ft)}, 0.001",
            "*CONCRETE COMPRESSION DAMAGE",
            "0., 0.",
            "0.35, 0.0015",
            "0.65, 0.0035",
            "*CONCRETE TENSION DAMAGE",
            "0., 0.",
            "0.55, 0.0002",
            "0.85, 0.001",
        ]
    m.add_material(name, lines)


def add_rect_beam_section(m: InpModel, elset: str, material: str, depth: float, width: float,
                          orientation: tuple[float, float, float]) -> None:
    m.add_block("section", [
        f"*BEAM SECTION, ELSET={elset}, MATERIAL={material}, SECTION=RECT",
        f"{fmt(depth)}, {fmt(width)}",
        f"{fmt(orientation[0])}, {fmt(orientation[1])}, {fmt(orientation[2])}",
    ])


def add_shell_section(m: InpModel, elset: str, material: str, thickness: float,
                      integration_points: int = 5) -> None:
    m.add_block("section", [
        f"*SHELL SECTION, ELSET={elset}, MATERIAL={material}",
        f"{fmt(thickness)}, {int(integration_points)}",
    ])


def add_truss_section(m: InpModel, elset: str, material: str, area: float,
                      no_compression: bool = False) -> None:
    param = ", NO COMPRESSION" if no_compression else ""
    m.add_block("section", [
        f"*TRUSS SECTION, ELSET={elset}, MATERIAL={material}{param}",
        fmt(area),
    ])


def add_spring(m: InpModel, elset: str, stiffness: float) -> None:
    m.add_block("spring", [
        f"*SPRING, ELSET={elset}",
        fmt(stiffness),
    ])


def add_equation(m: InpModel, node_a: int, node_b: int, dof: int) -> None:
    m.add_equation([(node_a, dof, 1.0), (node_b, dof, -1.0)])


def add_step_static(m: InpModel, name: str, fixed_nset: str | None, dload_sets: list[str],
                    gravity: float = 9.81, cloads: list[tuple[int, int, float]] | None = None,
                    nlgeom: bool = False, first_step: bool = True,
                    cdp: bool = False, cload_new: bool = False,
                    boundary_lines: list[str] | None = None) -> None:
    loads: list[str] = []
    if dload_sets:
        lines = ["*DLOAD"] + [f"{s}, GRAV, {fmt(gravity)}, 0., 0., -1." for s in dload_sets]
        loads.append("\n".join(lines))
    if cloads:
        lines = ["*CLOAD" + (", OP=NEW" if cload_new else "")]
        for nid, dof, val in cloads:
            lines.append(f"{nid}, {dof}, {fmt(val)}")
        loads.append("\n".join(lines))
    if boundary_lines is not None:
        boundaries = list(boundary_lines) if first_step else []
    else:
        boundaries = [f"{fixed_nset}, ENCASTRE"] if (fixed_nset and first_step) else []
    output = ["*OUTPUT, FIELD, VARIABLE=PRESELECT", "*OUTPUT, HISTORY, VARIABLE=PRESELECT"]
    if cdp:
        output.append("*ELEMENT OUTPUT")
        output.append("SDEG, DAMAGET, DAMAGEC")
    m.add_step(
        name,
        ["*STATIC", "0.1, 1.0, 1.0E-06, 0.1"],
        nlgeom=nlgeom, boundaries=boundaries, loads=loads, output=output,
    )


def add_step_modal(m: InpModel, name: str, fixed_nset: str | None, modes: int,
                   first_step: bool, nlgeom: bool = False,
                   boundary_lines: list[str] | None = None) -> None:
    if boundary_lines is not None:
        boundaries = list(boundary_lines) if first_step else []
    else:
        boundaries = [f"{fixed_nset}, ENCASTRE"] if (fixed_nset and first_step) else []
    m.add_step(
        name,
        ["*FREQUENCY, EIGENSOLVER=LANCZOS", f"{int(modes)},"],
        nlgeom=False, perturbation=not first_step,
        boundaries=boundaries,
        output=["*OUTPUT, FIELD, VARIABLE=PRESELECT"],
    )


def _node_key(x: float, y: float, z: float) -> tuple[int, int, int]:
    return (round(x * 1e6), round(y * 1e6), round(z * 1e6))


def _add_shared_node(m: InpModel, cache: dict, x: float, y: float, z: float) -> int:
    key = _node_key(x, y, z)
    if key not in cache:
        cache[key] = m.add_node(x, y, z)
    return cache[key]


# --------------------------------------------------------------------- girder
def generate_girder(spec: dict) -> tuple[InpModel, dict]:
    b = spec["bridge"]
    a = spec["analysis"]
    spans = [positive(x, "spans_m") for x in b["spans_m"]]
    if len(spans) == 0:
        raise ValueError("spans_m must contain at least one span")
    B = positive(b["deck_width_m"], "deck_width_m")
    H = positive(b["deck_depth_m"], "deck_depth_m")
    n_g = int(b["girder_count"])
    if n_g < 1:
        raise ValueError("girder_count must be >= 1")
    gw = positive(b["girder_width_m"], "girder_width_m")
    tw = positive(b["transverse_beam_width_m"], "transverse_beam_width_m")
    td = positive(b["transverse_beam_depth_m"], "transverse_beam_depth_m")
    t_spacing = positive(b["transverse_spacing_m"], "transverse_spacing_m")
    pier_h = positive(b["pier_height_m"], "pier_height_m")
    pier_w = positive(b["pier_width_m"], "pier_width_m")
    pier_d = positive(b["pier_depth_m"], "pier_depth_m")
    cap_d = positive(b["pier_cap_depth_m"], "pier_cap_depth_m")
    cap_w = positive(b["pier_cap_width_m"], "pier_cap_width_m")
    bearing_h = positive(b["bearing_height_m"], "bearing_height_m")
    k_bearing = positive(b["bearing_vertical_stiffness_N_per_m"], "bearing_vertical_stiffness_N_per_m")
    n_per_span = int(b["elements_per_span"])
    if n_per_span < 2:
        raise ValueError("elements_per_span must be >= 2")
    E = positive(b["E_Pa"], "E_Pa")
    nu = float(b["nu"])
    rho = positive(b["density_kg_m3"], "density_kg_m3")
    alpha = float(b["alpha_per_K"])
    zero_t = float(b["zero_temperature_K"])
    mat_name = str(b["material_name"])
    cdp = str(b.get("material_model", "elastic")).lower() == "cdp"
    if cdp and str(b.get("material_type", "concrete")).lower() != "concrete":
        raise ValueError("CDP is only valid for a concrete material")
    live_total = nonnegative(b.get("live_load_total_N", 0.0), "live_load_total_N")

    total = sum(spans)
    support_x = [0.0]
    for L in spans:
        support_x.append(support_x[-1] + L)

    stations: set[float] = set()
    for i, L in enumerate(spans):
        x0 = support_x[i]
        for j in range(n_per_span + 1):
            stations.add(round(x0 + L * j / n_per_span, 6))
    for x in support_x:
        stations.add(round(x, 6))
    transverse_x: set[float] = set(support_x)
    for i, L in enumerate(spans):
        transverse_x.add(round(support_x[i] + L / 2.0, 6))
        n_t = max(1, int(math.ceil(L / t_spacing)))
        for j in range(1, n_t):
            transverse_x.add(round(support_x[i] + L * j / n_t, 6))
    stations |= transverse_x
    stations = sorted(stations)
    if len(spans) > 1 and str(b.get("continuity", "continuous")).lower() == "simple":
        raise ValueError("simple continuity is only implemented for a single span; use continuous for multi-span")

    y_girders = [-B / 2.0 + (j + 0.5) * B / n_g for j in range(n_g)]
    m = InpModel(str(spec["project"].get("name", "Girder bridge")) + " - beam grillage")
    add_structural_material(m, mat_name, E, nu, rho, alpha, zero_t, cdp=cdp,
                            fc=float(b.get("fc_Pa", 40e6)), ft=float(b.get("ft_Pa", 2.6e6)))

    node_cache: dict = {}
    deck_nodes: dict[tuple[float, float], int] = {}
    for x in stations:
        for y in y_girders:
            deck_nodes[(round(x, 6), round(y, 6))] = _add_shared_node(m, node_cache, x, y, 0.0)

    # Longitudinal and transverse deck grillage.
    for x0, x1 in zip(stations[:-1], stations[1:]):
        for y in y_girders:
            n0 = deck_nodes[(round(x0, 6), round(y, 6))]
            n1 = deck_nodes[(round(x1, 6), round(y, 6))]
            m.add_element("B31", [n0, n1], "DECK_LONG")
    for x in sorted(transverse_x):
        for y0, y1 in zip(y_girders[:-1], y_girders[1:]):
            n0 = deck_nodes[(round(x, 6), round(y0, 6))]
            n1 = deck_nodes[(round(x, 6), round(y1, 6))]
            m.add_element("B31", [n0, n1], "DECK_TRANS")

    # Supports, bearings, pier caps and pier columns.
    fixed_base: list[int] = []
    support_rows = []
    for si, x in enumerate(support_x):
        is_end = si in (0, len(support_x) - 1)
        z_bearing = -H / 2.0 - bearing_h
        if is_end:
            p_nodes = []
            for y in y_girders:
                p = m.add_node(x, y, z_bearing)
                p_nodes.append(p)
                fixed_base.append(p)
                d = deck_nodes[(round(x, 6), round(y, 6))]
                m.add_element("SPRINGA", [d, p], "BEARING_SPRINGS")
                add_equation(m, d, p, 2)
                if si == 0:
                    add_equation(m, d, p, 1)
            support_rows.append({"x": x, "kind": "abutment", "nodes": p_nodes})
        else:
            y_cap = sorted(set([round(y, 6) for y in y_girders] + [0.0]))
            cap_nodes = {}
            for y in y_cap:
                cap_nodes[y] = m.add_node(x, y, z_bearing)
            for y0, y1 in zip(y_cap[:-1], y_cap[1:]):
                m.add_element("B31", [cap_nodes[y0], cap_nodes[y1]], "PIER_CAP")
            p_nodes = []
            for y in y_girders:
                p = cap_nodes[round(y, 6)]
                p_nodes.append(p)
                d = deck_nodes[(round(x, 6), round(y, 6))]
                m.add_element("SPRINGA", [d, p], "BEARING_SPRINGS")
                add_equation(m, d, p, 2)
            # One column at the cap centre; base fixed.
            centre = cap_nodes[0.0]
            base = m.add_node(x, 0.0, z_bearing - pier_h)
            fixed_base.append(base)
            m.add_element("B31", [base, centre], "PIER_COL")
            support_rows.append({"x": x, "kind": "pier", "nodes": p_nodes, "base": base})

    if not fixed_base:
        raise ValueError("No fixed support nodes were generated")
    m.add_nset("FIXED_BASE", fixed_base)

    # Sections.
    add_rect_beam_section(m, "DECK_LONG", mat_name, H, gw, (0.0, 0.0, 1.0))
    add_rect_beam_section(m, "DECK_TRANS", mat_name, td, tw, (0.0, 0.0, 1.0))
    if "PIER_CAP" in m.elsets:
        add_rect_beam_section(m, "PIER_CAP", mat_name, cap_d, cap_w, (0.0, 0.0, 1.0))
    if "PIER_COL" in m.elsets:
        add_rect_beam_section(m, "PIER_COL", mat_name, pier_w, pier_d, (1.0, 0.0, 0.0))
    add_spring(m, "BEARING_SPRINGS", k_bearing)

    # Live load at the centre of the longest span.
    longest_i = max(range(len(spans)), key=lambda i: spans[i])
    mid_x = support_x[longest_i] + spans[longest_i] / 2.0
    nearest_x = min(stations, key=lambda x: abs(x - mid_x))
    live_nodes = [deck_nodes[(round(nearest_x, 6), round(y, 6))] for y in y_girders]
    cloads = []
    if live_total > 0 and live_nodes:
        per = -live_total / len(live_nodes)
        cloads = [(nid, 3, per) for nid in live_nodes]

    gravity_sets = ["DECK_LONG", "DECK_TRANS"] + [s for s in ("PIER_CAP", "PIER_COL") if s in m.elsets]
    types = [str(t).lower() for t in a.get("types", ["static", "modal"])]
    first = True
    if "static" in types:
        add_step_static(m, "GRAVITY", "FIXED_BASE", gravity_sets, nlgeom=False, first_step=True, cdp=cdp)
        first = False
        if cloads:
            add_step_static(m, "LIVE_LOAD", "FIXED_BASE", [], cloads=cloads, nlgeom=False,
                            first_step=False, cdp=cdp)
    if "modal" in types:
        add_step_modal(m, "MODAL", "FIXED_BASE", int(a.get("modal_modes", 10)), first_step=first)
        first = False
    if a.get("moving_load") or "moving_load" in types:
        moving_stations = [x for x in stations if support_x[longest_i] <= x <= support_x[longest_i + 1]]
        for k, x in enumerate(moving_stations):
            nodes = [deck_nodes[(round(x, 6), round(y, 6))] for y in y_girders]
            per = -live_total / len(nodes) if nodes else 0.0
            add_step_static(m, f"MOVE_{k + 1:02d}", "FIXED_BASE", [], cloads=[(nid, 3, per) for nid in nodes],
                            nlgeom=False, first_step=False, cdp=cdp, cload_new=True)

    meta = {
        "archetype": "girder_grillage", "generator": "generate_girder",
        "concept_ids": ["archetype_girder", "el_b31", "el_springa", "sec_beam_rect",
                        "con_bearing_fixed", "con_bearing_expansion", "load_gravity", "an_static"],
        "source_ids": ["M0042", "M0014", "M0047", "S1004", "S0781"],
        "assumptions": [
            "Deck is represented by a 3D beam grillage with equivalent rectangular sections.",
            "Longitudinal fixed bearing is at the left abutment; all other bearings restrain transverse translation only.",
            "Piers are fixed at the base; pier caps are beam elements at bearing-seat level.",
            "Live load is a nodal patch at the centre of the longest span.",
        ],
        "unknowns": [],
    }
    return m, meta


# ----------------------------------------------------------------- box girder
def generate_box_girder(spec: dict) -> tuple[InpModel, dict]:
    b = spec["bridge"]
    a = spec["analysis"]
    spans = [positive(x, "spans_m") for x in b["spans_m"]]
    B = positive(b["deck_width_m"], "deck_width_m")
    b_bot = positive(b.get("bottom_width_m", 0.55 * B), "bottom_width_m")
    H = positive(b["girder_depth_m"], "girder_depth_m")
    t_top = positive(b.get("top_thickness_m", 0.25), "top_thickness_m")
    t_bot = positive(b.get("bottom_thickness_m", 0.25), "bottom_thickness_m")
    t_web = positive(b.get("web_thickness_m", 0.35), "web_thickness_m")
    t_cant = positive(b.get("cantilever_thickness_m", 0.20), "cantilever_thickness_m")
    t_dia = positive(b.get("diaphragm_thickness_m", 0.30), "diaphragm_thickness_m")
    n_per_span = int(b.get("elements_per_span", 12))
    if n_per_span < 2:
        raise ValueError("elements_per_span must be >= 2")
    if b_bot >= B:
        raise ValueError("bottom_width_m must be smaller than deck_width_m")
    pier_h = positive(b["pier_height_m"], "pier_height_m")
    pier_w = positive(b["pier_width_m"], "pier_width_m")
    pier_d = positive(b["pier_depth_m"], "pier_depth_m")
    cap_d = positive(b.get("pier_cap_depth_m", 1.2), "pier_cap_depth_m")
    cap_w = positive(b.get("pier_cap_width_m", 1.8), "pier_cap_width_m")
    bearing_h = positive(b["bearing_height_m"], "bearing_height_m")
    k_bearing = positive(b["bearing_vertical_stiffness_N_per_m"], "bearing_vertical_stiffness_N_per_m")
    E = positive(b["E_Pa"], "E_Pa")
    nu = float(b["nu"])
    rho = positive(b["density_kg_m3"], "density_kg_m3")
    alpha = float(b["alpha_per_K"])
    zero_t = float(b["zero_temperature_K"])
    mat_name = str(b["material_name"])
    cdp = str(b.get("material_model", "elastic")).lower() == "cdp"
    if cdp and str(b.get("material_type", "concrete")).lower() != "concrete":
        raise ValueError("CDP is only valid for a concrete material")
    live_total = nonnegative(b.get("live_load_total_N", 0.0), "live_load_total_N")

    total = sum(spans)
    support_x = [0.0]
    for L in spans:
        support_x.append(support_x[-1] + L)
    stations: set[float] = set(support_x)
    for i, L in enumerate(spans):
        for j in range(n_per_span + 1):
            stations.add(round(support_x[i] + L * j / n_per_span, 6))
    stations = sorted(stations)
    if len(spans) > 1 and str(b.get("continuity", "continuous")).lower() == "simple":
        raise ValueError("simple continuity is only implemented for a single span; use continuous for multi-span")

    m = InpModel(str(spec["project"].get("name", "Box girder")) + " - shell model")
    add_structural_material(m, mat_name, E, nu, rho, alpha, zero_t, cdp=cdp,
                            fc=float(b.get("fc_Pa", 40e6)), ft=float(b.get("ft_Pa", 2.6e6)))

    cache: dict = {}
    sec_nodes: dict[float, dict[str, int]] = {}
    y_tip = B / 2.0
    y_web = b_bot / 2.0
    z_top = H / 2.0
    z_bot = -H / 2.0
    for x in stations:
        sec_nodes[x] = {
            "tipL": _add_shared_node(m, cache, x, -y_tip, z_top),
            "webTL": _add_shared_node(m, cache, x, -y_web, z_top),
            "webTR": _add_shared_node(m, cache, x, y_web, z_top),
            "tipR": _add_shared_node(m, cache, x, y_tip, z_top),
            "botL": _add_shared_node(m, cache, x, -y_web, z_bot),
            "botR": _add_shared_node(m, cache, x, y_web, z_bot),
        }

    for x0, x1 in zip(stations[:-1], stations[1:]):
        n0, n1 = sec_nodes[x0], sec_nodes[x1]
        # Top slab and cantilevers: normals +z.
        m.add_element("S4R", [n0["tipL"], n1["tipL"], n1["webTL"], n0["webTL"]], "CANTILEVER")
        m.add_element("S4R", [n0["webTL"], n1["webTL"], n1["webTR"], n0["webTR"]], "TOP_SLAB")
        m.add_element("S4R", [n0["webTR"], n1["webTR"], n1["tipR"], n0["tipR"]], "CANTILEVER")
        # Bottom slab: normal -z.
        m.add_element("S4R", [n0["botL"], n0["botR"], n1["botR"], n1["botL"]], "BOTTOM_SLAB")
        # Webs: left normal -y, right normal +y.
        m.add_element("S4R", [n0["webTL"], n0["botL"], n1["botL"], n1["webTL"]], "WEB")
        m.add_element("S4R", [n0["webTR"], n1["webTR"], n1["botR"], n0["botR"]], "WEB")

    # Diaphragms at support stations.
    for x in support_x:
        n = sec_nodes[x]
        m.add_element("S4R", [n["webTL"], n["botL"], n["botR"], n["webTR"]], "DIAPHRAGM")

    fixed_base: list[int] = []
    support_rows = []
    for si, x in enumerate(support_x):
        is_end = si in (0, len(support_x) - 1)
        z_bearing = z_bot - bearing_h
        if is_end:
            p_nodes = []
            for y in (-y_web, y_web):
                p = m.add_node(x, y, z_bearing)
                p_nodes.append(p)
                fixed_base.append(p)
                d = sec_nodes[x]["botL" if y < 0 else "botR"]
                m.add_element("SPRINGA", [d, p], "BEARING_SPRINGS")
                add_equation(m, d, p, 2)
                if si == 0:
                    add_equation(m, d, p, 1)
            support_rows.append({"x": x, "kind": "abutment", "nodes": p_nodes})
        else:
            y_cap = sorted([-y_web, 0.0, y_web])
            cap_nodes = {y: m.add_node(x, y, z_bearing) for y in y_cap}
            for y0, y1 in zip(y_cap[:-1], y_cap[1:]):
                m.add_element("B31", [cap_nodes[y0], cap_nodes[y1]], "PIER_CAP")
            for y in (-y_web, y_web):
                p = cap_nodes[y]
                d = sec_nodes[x]["botL" if y < 0 else "botR"]
                m.add_element("SPRINGA", [d, p], "BEARING_SPRINGS")
                add_equation(m, d, p, 2)
            centre = cap_nodes[0.0]
            base = m.add_node(x, 0.0, z_bearing - pier_h)
            fixed_base.append(base)
            m.add_element("B31", [base, centre], "PIER_COL")
            support_rows.append({"x": x, "kind": "pier", "base": base})

    m.add_nset("FIXED_BASE", fixed_base)
    add_shell_section(m, "TOP_SLAB", mat_name, t_top)
    add_shell_section(m, "BOTTOM_SLAB", mat_name, t_bot)
    add_shell_section(m, "WEB", mat_name, t_web)
    add_shell_section(m, "CANTILEVER", mat_name, t_cant)
    add_shell_section(m, "DIAPHRAGM", mat_name, t_dia)
    if "PIER_CAP" in m.elsets:
        add_rect_beam_section(m, "PIER_CAP", mat_name, cap_d, cap_w, (0.0, 0.0, 1.0))
    if "PIER_COL" in m.elsets:
        add_rect_beam_section(m, "PIER_COL", mat_name, pier_w, pier_d, (1.0, 0.0, 0.0))
    add_spring(m, "BEARING_SPRINGS", k_bearing)

    # Live load at midspan of the longest span, distributed over top-slab nodes.
    longest_i = max(range(len(spans)), key=lambda i: spans[i])
    mid_x = support_x[longest_i] + spans[longest_i] / 2.0
    nearest_x = min(stations, key=lambda x: abs(x - mid_x))
    n = sec_nodes[nearest_x]
    live_nodes = [n["tipL"], n["webTL"], n["webTR"], n["tipR"]]
    cloads = []
    if live_total > 0:
        per = -live_total / len(live_nodes)
        cloads = [(nid, 3, per) for nid in live_nodes]

    gravity_sets = ["TOP_SLAB", "BOTTOM_SLAB", "WEB", "CANTILEVER", "DIAPHRAGM"] + \
                   [s for s in ("PIER_CAP", "PIER_COL") if s in m.elsets]
    types = [str(t).lower() for t in a.get("types", ["static", "modal"])]
    first = True
    if "static" in types:
        add_step_static(m, "GRAVITY", "FIXED_BASE", gravity_sets, nlgeom=False, first_step=True, cdp=cdp)
        first = False
        if cloads:
            add_step_static(m, "LIVE_LOAD", "FIXED_BASE", [], cloads=cloads, nlgeom=False,
                            first_step=False, cdp=cdp)
    if "modal" in types:
        add_step_modal(m, "MODAL", "FIXED_BASE", int(a.get("modal_modes", 10)), first_step=first)
        first = False
    if a.get("moving_load") or "moving_load" in types:
        moving_stations = [x for x in stations if support_x[longest_i] <= x <= support_x[longest_i + 1]]
        for k, x in enumerate(moving_stations):
            n = sec_nodes[x]
            nodes = [n["tipL"], n["webTL"], n["webTR"], n["tipR"]]
            per = -live_total / len(nodes)
            add_step_static(m, f"MOVE_{k + 1:02d}", "FIXED_BASE", [], cloads=[(nid, 3, per) for nid in nodes],
                            nlgeom=False, first_step=False, cdp=cdp, cload_new=True)

    meta = {
        "archetype": "box_girder_shell", "generator": "generate_box_girder",
        "concept_ids": ["archetype_box_girder", "el_s4r", "sec_shell", "con_diaphragm",
                        "con_bearing_fixed", "con_bearing_expansion", "mat_cdp", "an_static"],
        "source_ids": ["M0016", "M0037", "M0047", "S1004", "S0690", "S0996"],
        "assumptions": [
            "Box girder is a single-cell shell model with true top/bottom/web thicknesses.",
            "Cantilevers are separate shell strips; diaphragms are single shell plates at supports.",
            "Bearings are vertical springs at the web lines; longitudinal fixed bearing is at the left abutment.",
            "Live load is a nodal patch on top-slab nodes at midspan; use a load patch or solid submodel for local deck stress.",
        ],
        "unknowns": [],
    }
    return m, meta
