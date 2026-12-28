"""Cable-stayed and suspension bridge generators."""
from __future__ import annotations

import math

from bridge_generator import (
    InpModel, add_structural_material, add_rect_beam_section, add_truss_section,
    add_spring, add_equation, add_step_static, add_step_modal, _add_shared_node,
    positive, nonnegative, fmt,
)


def _add_cable_material(m: InpModel, name: str, E: float, nu: float, rho: float,
                        alpha: float, zero_temp: float) -> None:
    add_structural_material(m, name, E, nu, rho, alpha, zero_temp, cdp=False)


def _support_bearings(m: InpModel, deck_node: int, p_node: int, fixed_x: bool) -> None:
    m.add_element("SPRINGA", [deck_node, p_node], "BEARING_SPRINGS")
    add_equation(m, deck_node, p_node, 2)
    if fixed_x:
        add_equation(m, deck_node, p_node, 1)


# --------------------------------------------------------------- cable-stayed
def generate_cable_stayed(spec: dict) -> tuple[InpModel, dict]:
    b = spec["bridge"]
    a = spec["analysis"]
    spans = [positive(x, "spans_m") for x in b["spans_m"]]
    if len(spans) != 3:
        raise ValueError("cable-stayed generator expects three spans: side, main, side")
    B = positive(b["deck_width_m"], "deck_width_m")
    H = positive(b["deck_depth_m"], "deck_depth_m")
    edge_w = positive(b.get("deck_edge_width_m", 0.8), "deck_edge_width_m")
    trans_w = positive(b.get("transverse_beam_width_m", 0.35), "transverse_beam_width_m")
    trans_d = positive(b.get("transverse_beam_depth_m", 1.2), "transverse_beam_depth_m")
    t_spacing = positive(b.get("transverse_spacing_m", 10.0), "transverse_spacing_m")
    n_per_span = int(b.get("elements_per_span", 12))
    if n_per_span < 2:
        raise ValueError("elements_per_span must be >= 2")
    pylon_h = positive(b.get("pylon_height_above_deck_m", 60.0), "pylon_height_above_deck_m")
    leg_offset = positive(b.get("pylon_leg_offset_m", 1.0), "pylon_leg_offset_m")
    pylon_w = positive(b.get("pylon_width_m", 1.6), "pylon_width_m")
    pylon_d = positive(b.get("pylon_depth_m", 1.6), "pylon_depth_m")
    pier_h = positive(b["pier_height_m"], "pier_height_m")
    bearing_h = positive(b["bearing_height_m"], "bearing_height_m")
    k_bearing = positive(b["bearing_vertical_stiffness_N_per_m"], "bearing_vertical_stiffness_N_per_m")
    n_cables = int(b.get("cables_per_side_per_pylon", 6))
    if n_cables < 2:
        raise ValueError("cables_per_side_per_pylon must be >= 2")
    cable_area = positive(b.get("cable_area_m2", 0.006), "cable_area_m2")
    cable_E = positive(b.get("cable_E_Pa", 1.95e11), "cable_E_Pa")
    cable_rho = positive(b.get("cable_density_kg_m3", 7850.0), "cable_density_kg_m3")
    cable_alpha = float(b.get("cable_alpha_per_K", 1.2e-5))
    E = positive(b["E_Pa"], "E_Pa")
    nu = float(b["nu"])
    rho = positive(b["density_kg_m3"], "density_kg_m3")
    alpha = float(b["alpha_per_K"])
    zero_t = float(b["zero_temperature_K"])
    mat_name = str(b["material_name"])
    live_total = nonnegative(b.get("live_load_total_N", 0.0), "live_load_total_N")
    cdp = str(b.get("material_model", "elastic")).lower() == "cdp"

    L_side1, L_main, L_side2 = spans
    total = sum(spans)
    support_x = [0.0, L_side1, L_side1 + L_main, total]
    pylon_x = [L_side1, L_side1 + L_main]

    # Cable anchor stations on the two adjacent spans of each pylon.
    anchors = []
    stations: set[float] = set()
    for i, L in enumerate(spans):
        for j in range(n_per_span + 1):
            stations.add(round(support_x[i] + L * j / n_per_span, 6))
    stations.update(round(x, 6) for x in support_x)
    for p_idx, xp in enumerate(pylon_x):
        left_x = support_x[p_idx]
        right_x = support_x[p_idx + 2]
        for side, x0, x1 in (("left", left_x, xp), ("right", xp, right_x)):
            for k in range(n_cables):
                frac = 0.15 + 0.70 * k / (n_cables - 1)
                xa = round(x0 + frac * (x1 - x0), 6)
                anchors.append((p_idx, side, xa))
                stations.add(xa)
    stations = sorted(stations)
    transverse_x = set(support_x)
    for i, L in enumerate(spans):
        n_t = max(1, int(math.ceil(L / t_spacing)))
        for j in range(n_t + 1):
            transverse_x.add(round(support_x[i] + L * j / n_t, 6))
    transverse_x = sorted(transverse_x)
    stations = sorted(set(stations) | set(transverse_x))

    m = InpModel(str(spec["project"].get("name", "Cable-stayed bridge")) + " - beam grillage")
    add_structural_material(m, mat_name, E, nu, rho, alpha, zero_t, cdp=cdp,
                            fc=float(b.get("fc_Pa", 40e6)), ft=float(b.get("ft_Pa", 2.6e6)))
    _add_cable_material(m, "CABLE_STEEL", cable_E, 0.3, cable_rho, cable_alpha, zero_t)

    cache: dict = {}
    deck_nodes = {}
    for x in stations:
        for y in (-B / 2.0, B / 2.0):
            deck_nodes[(x, y)] = _add_shared_node(m, cache, x, y, 0.0)
    for x0, x1 in zip(stations[:-1], stations[1:]):
        for y in (-B / 2.0, B / 2.0):
            m.add_element("B31", [deck_nodes[(x0, y)], deck_nodes[(x1, y)]], "DECK_LONG")
    for x in transverse_x:
        m.add_element("B31", [deck_nodes[(x, -B / 2.0)], deck_nodes[(x, B / 2.0)]], "DECK_TRANS")

    fixed_base: list[int] = []
    z_cap = -H / 2.0 - bearing_h
    y_leg = B / 2.0 + leg_offset
    top_anchor_nodes: dict[tuple[float, float], int] = {}
    cap_support_nodes: dict[tuple[float, float], int] = {}
    for p_idx, xp in enumerate(pylon_x):
        z_top = pylon_h
        z_base = z_cap - pier_h
        leg_nodes = {}
        for y in (-y_leg, y_leg):
            n_base = _add_shared_node(m, cache, xp, y, z_base)
            n_cap = _add_shared_node(m, cache, xp, y, z_cap)
            n_top = _add_shared_node(m, cache, xp, y, z_top)
            fixed_base.append(n_base)
            m.add_element("B31", [n_base, n_cap], "PYLON")
            m.add_element("B31", [n_cap, n_top], "PYLON")
            leg_nodes[y] = (n_base, n_cap, n_top)
        # Cross beam at bearing level with nodes at the deck edges.
        y_cap = sorted({-y_leg, -B / 2.0, 0.0, B / 2.0, y_leg})
        cap_nodes = {}
        for y in y_cap:
            if y in (-y_leg, y_leg):
                cap_nodes[y] = leg_nodes[y][1]
            else:
                cap_nodes[y] = _add_shared_node(m, cache, xp, y, z_cap)
        for y0, y1 in zip(y_cap[:-1], y_cap[1:]):
            m.add_element("B31", [cap_nodes[y0], cap_nodes[y1]], "PYLON_CROSS")
        for y in (-B / 2.0, B / 2.0):
            cap_support_nodes[(xp, y)] = cap_nodes[y]
        # Cross beam at the top with nodes at the deck edges for cable anchors.
        y_top = sorted({-y_leg, -B / 2.0, 0.0, B / 2.0, y_leg})
        top_nodes = {}
        for y in y_top:
            if y in (-y_leg, y_leg):
                top_nodes[y] = leg_nodes[y][2]
            else:
                top_nodes[y] = _add_shared_node(m, cache, xp, y, z_top)
        for y0, y1 in zip(y_top[:-1], y_top[1:]):
            m.add_element("B31", [top_nodes[y0], top_nodes[y1]], "PYLON_CROSS")
        for y in (-B / 2.0, B / 2.0):
            top_anchor_nodes[(xp, y)] = top_nodes[y]

    # Abutments and pylon bearings.
    support_fixed_x = {support_x[0]}
    for x in support_x:
        if x in pylon_x:
            for y in (-B / 2.0, B / 2.0):
                d = deck_nodes[(x, y)]
                p = cap_support_nodes[(x, y)]
                _support_bearings(m, d, p, fixed_x=(x in support_fixed_x))
        else:
            for y in (-B / 2.0, B / 2.0):
                p = m.add_node(x, y, z_cap)
                fixed_base.append(p)
                d = deck_nodes[(x, y)]
                _support_bearings(m, d, p, fixed_x=(x in support_fixed_x))

    # Stay cables.
    for p_idx, side, xa in anchors:
        xp = pylon_x[p_idx]
        for y in (-B / 2.0, B / 2.0):
            top = top_anchor_nodes[(xp, y)]
            deck = deck_nodes[(xa, y)]
            m.add_element("T3D2", [top, deck], "STAY_CABLES")

    m.add_nset("FIXED_BASE", fixed_base)
    add_rect_beam_section(m, "DECK_LONG", mat_name, H, edge_w, (0.0, 0.0, 1.0))
    add_rect_beam_section(m, "DECK_TRANS", mat_name, trans_d, trans_w, (0.0, 0.0, 1.0))
    add_rect_beam_section(m, "PYLON", mat_name, pylon_w, pylon_d, (1.0, 0.0, 0.0))
    add_rect_beam_section(m, "PYLON_CROSS", mat_name, 1.2, 1.2, (0.0, 0.0, 1.0))
    add_truss_section(m, "STAY_CABLES", "CABLE_STEEL", cable_area, no_compression=True)
    add_spring(m, "BEARING_SPRINGS", k_bearing)

    longest_i = max(range(len(spans)), key=lambda i: spans[i])
    mid_x = support_x[longest_i] + spans[longest_i] / 2.0
    nearest_x = min(stations, key=lambda x: abs(x - mid_x))
    live_nodes = [deck_nodes[(nearest_x, -B / 2.0)], deck_nodes[(nearest_x, B / 2.0)]]
    cloads = [(nid, 3, -live_total / len(live_nodes)) for nid in live_nodes] if live_total > 0 else []

    gravity_sets = ["DECK_LONG", "DECK_TRANS", "PYLON", "PYLON_CROSS", "STAY_CABLES"]
    types = [str(t).lower() for t in a.get("types", ["static", "modal"])]
    first = True
    if "static" in types:
        add_step_static(m, "GRAVITY", "FIXED_BASE", gravity_sets, nlgeom=True, first_step=True, cdp=cdp)
        first = False
        if cloads:
            add_step_static(m, "LIVE_LOAD", "FIXED_BASE", [], cloads=cloads, nlgeom=True,
                            first_step=False, cdp=cdp)
    if "modal" in types:
        add_step_modal(m, "MODAL", "FIXED_BASE", int(a.get("modal_modes", 10)), first_step=first)
        first = False
    if a.get("moving_load") or "moving_load" in types:
        moving = [x for x in stations if support_x[longest_i] <= x <= support_x[longest_i + 1]]
        for k, x in enumerate(moving):
            nodes = [deck_nodes[(x, -B / 2.0)], deck_nodes[(x, B / 2.0)]]
            per = -live_total / len(nodes)
            add_step_static(m, f"MOVE_{k + 1:02d}", "FIXED_BASE", [],
                            cloads=[(nid, 3, per) for nid in nodes], nlgeom=True,
                            first_step=False, cdp=cdp, cload_new=True)

    meta = {
        "archetype": "cable_stayed", "generator": "generate_cable_stayed",
        "concept_ids": ["archetype_cable_stayed", "el_t3d2", "sec_truss", "el_b31",
                        "con_cable_prestress", "con_bearing_fixed", "an_static", "an_frequency"],
        "source_ids": ["M0008", "M0013", "M0042", "S0444", "S0459", "S0416"],
        "assumptions": [
            "Three-span fan/semi-fan cable-stayed layout with two pylons; deck is a two-edge-girder grillage.",
            "Stay cables are tension-only T3D2 elements with no initial prestress; gravity equilibrium tensions them.",
            "Pylon legs are vertical and outside the deck; cross beams at bearing and top levels transfer cable and bearing forces.",
            "A longitudinal fixed bearing is provided at the left abutment; all other bearings restrain transverse translation.",
            "Service-state cable pretension and construction stages must be calibrated before design use.",
        ],
        "unknowns": ["cable initial pretension", "actual pylon leg inclination", "construction sequence"],
    }
    return m, meta


# ------------------------------------------------------------------ suspension
def generate_suspension(spec: dict) -> tuple[InpModel, dict]:
    b = spec["bridge"]
    a = spec["analysis"]
    spans = [positive(x, "spans_m") for x in b["spans_m"]]
    if len(spans) != 3:
        raise ValueError("suspension generator expects three spans: side, main, side")
    B = positive(b["deck_width_m"], "deck_width_m")
    H = positive(b["deck_depth_m"], "deck_depth_m")
    edge_w = positive(b.get("deck_edge_width_m", 0.8), "deck_edge_width_m")
    trans_w = positive(b.get("transverse_beam_width_m", 0.35), "transverse_beam_width_m")
    trans_d = positive(b.get("transverse_beam_depth_m", 1.2), "transverse_beam_depth_m")
    n_per_span = int(b.get("elements_per_span", 16))
    if n_per_span < 4:
        raise ValueError("elements_per_span must be >= 4 for a suspension cable profile")
    tower_h = positive(b.get("tower_height_above_deck_m", 100.0), "tower_height_above_deck_m")
    leg_offset = positive(b.get("tower_leg_offset_m", 1.5), "tower_leg_offset_m")
    tower_w = positive(b.get("tower_width_m", 2.0), "tower_width_m")
    tower_d = positive(b.get("tower_depth_m", 2.0), "tower_depth_m")
    pier_h = positive(b["pier_height_m"], "pier_height_m")
    bearing_h = positive(b["bearing_height_m"], "bearing_height_m")
    k_bearing = positive(b["bearing_vertical_stiffness_N_per_m"], "bearing_vertical_stiffness_N_per_m")
    sag_ratio = positive(b.get("sag_ratio", 0.10), "sag_ratio")
    anchor_z = float(b.get("anchor_z_m", -1.0))
    main_area = positive(b.get("main_cable_area_m2", 0.35), "main_cable_area_m2")
    hanger_area = positive(b.get("hanger_area_m2", 0.008), "hanger_area_m2")
    cable_E = positive(b.get("cable_E_Pa", 1.95e11), "cable_E_Pa")
    cable_rho = positive(b.get("cable_density_kg_m3", 7850.0), "cable_density_kg_m3")
    cable_alpha = float(b.get("cable_alpha_per_K", 1.2e-5))
    E = positive(b["E_Pa"], "E_Pa")
    nu = float(b["nu"])
    rho = positive(b["density_kg_m3"], "density_kg_m3")
    alpha = float(b["alpha_per_K"])
    zero_t = float(b["zero_temperature_K"])
    mat_name = str(b["material_name"])
    live_total = nonnegative(b.get("live_load_total_N", 0.0), "live_load_total_N")

    L_side1, L_main, L_side2 = spans
    total = sum(spans)
    support_x = [0.0, L_side1, L_side1 + L_main, total]
    tower_x = [L_side1, L_side1 + L_main]
    stations: set[float] = set()
    for i, L in enumerate(spans):
        for j in range(n_per_span + 1):
            stations.add(round(support_x[i] + L * j / n_per_span, 6))
    stations.update(round(x, 6) for x in support_x)
    stations = sorted(stations)

    m = InpModel(str(spec["project"].get("name", "Suspension bridge")) + " - beam grillage")
    add_structural_material(m, mat_name, E, nu, rho, alpha, zero_t, cdp=False,
                            fc=float(b.get("fc_Pa", 40e6)), ft=float(b.get("ft_Pa", 2.6e6)))
    _add_cable_material(m, "CABLE_STEEL", cable_E, 0.3, cable_rho, cable_alpha, zero_t)

    cache: dict = {}
    deck_nodes = {}
    for x in stations:
        for y in (-B / 2.0, B / 2.0):
            deck_nodes[(x, y)] = _add_shared_node(m, cache, x, y, 0.0)
    for x0, x1 in zip(stations[:-1], stations[1:]):
        for y in (-B / 2.0, B / 2.0):
            m.add_element("B31", [deck_nodes[(x0, y)], deck_nodes[(x1, y)]], "DECK_LONG")
    for x in stations:
        m.add_element("B31", [deck_nodes[(x, -B / 2.0)], deck_nodes[(x, B / 2.0)]], "DECK_TRANS")

    fixed_base: list[int] = []
    z_cap = -H / 2.0 - bearing_h
    y_leg = B / 2.0 + leg_offset
    top_nodes_by_tower: dict[float, dict[float, int]] = {}
    cap_nodes_by_tower: dict[float, dict[float, int]] = {}
    for xp in tower_x:
        z_base = z_cap - pier_h
        z_top = tower_h
        leg_nodes = {}
        for y in (-y_leg, y_leg):
            n_base = _add_shared_node(m, cache, xp, y, z_base)
            n_cap = _add_shared_node(m, cache, xp, y, z_cap)
            n_top = _add_shared_node(m, cache, xp, y, z_top)
            fixed_base.append(n_base)
            m.add_element("B31", [n_base, n_cap], "TOWER")
            m.add_element("B31", [n_cap, n_top], "TOWER")
            leg_nodes[y] = (n_base, n_cap, n_top)
        y_cap = sorted({-y_leg, -B / 2.0, 0.0, B / 2.0, y_leg})
        cap_nodes = {}
        for y in y_cap:
            cap_nodes[y] = leg_nodes[y][1] if y in (-y_leg, y_leg) else _add_shared_node(m, cache, xp, y, z_cap)
        for y0, y1 in zip(y_cap[:-1], y_cap[1:]):
            m.add_element("B31", [cap_nodes[y0], cap_nodes[y1]], "TOWER_CROSS")
        cap_nodes_by_tower[xp] = cap_nodes
        y_top = sorted({-y_leg, -B / 2.0, 0.0, B / 2.0, y_leg})
        top_nodes = {}
        for y in y_top:
            top_nodes[y] = leg_nodes[y][2] if y in (-y_leg, y_leg) else _add_shared_node(m, cache, xp, y, z_top)
        for y0, y1 in zip(y_top[:-1], y_top[1:]):
            m.add_element("B31", [top_nodes[y0], top_nodes[y1]], "TOWER_CROSS")
        top_nodes_by_tower[xp] = top_nodes

    # Main cable profile at every station.
    x_mid = (tower_x[0] + tower_x[1]) / 2.0
    sag = L_main * sag_ratio
    z_mid = tower_h - sag
    if z_mid <= 0.0:
        raise ValueError("sag_ratio/tower height puts the main cable below the deck; increase tower height or reduce sag")
    anchor_nodes: dict[tuple[float, float], int] = {}
    for x in (0.0, total):
        for y in (-B / 2.0, B / 2.0):
            n = m.add_node(x, y, anchor_z)
            anchor_nodes[(x, y)] = n
            fixed_base.append(n)
    cable_nodes: dict[tuple[float, float], int] = {}
    for x in stations:
        if x <= tower_x[0]:
            z = anchor_z + (tower_h - anchor_z) * (x / tower_x[0])
        elif x >= tower_x[1]:
            z = tower_h + (anchor_z - tower_h) * ((x - tower_x[1]) / (total - tower_x[1]))
        else:
            z = tower_h - sag * (1.0 - ((x - x_mid) / (L_main / 2.0)) ** 2)
        for y in (-B / 2.0, B / 2.0):
            # Share with tower-top cross beam at tower stations; use fixed anchors at ends.
            if x in tower_x:
                cable_nodes[(x, y)] = top_nodes_by_tower[x][y]
            elif x in (0.0, total):
                cable_nodes[(x, y)] = anchor_nodes[(x, y)]
            else:
                cable_nodes[(x, y)] = _add_shared_node(m, cache, x, y, z)

    # Main cables.
    for x0, x1 in zip(stations[:-1], stations[1:]):
        for y in (-B / 2.0, B / 2.0):
            m.add_element("T3D2", [cable_nodes[(x0, y)], cable_nodes[(x1, y)]], "MAIN_CABLES")
    # Hangers, excluding anchors, tower stations and cable below deck.
    for x in stations:
        if x in (0.0, total) or x in tower_x:
            continue
        for y in (-B / 2.0, B / 2.0):
            z_cable = m.nodes[cable_nodes[(x, y)]][2]
            if z_cable <= 0.5:
                continue
            m.add_element("T3D2", [cable_nodes[(x, y)], deck_nodes[(x, y)]], "HANGERS")

    # Bearings at towers and abutments.
    for x in support_x:
        if x in tower_x:
            for y in (-B / 2.0, B / 2.0):
                d = deck_nodes[(x, y)]
                p = cap_nodes_by_tower[x][y]
                _support_bearings(m, d, p, fixed_x=(x == 0.0))
        else:
            for y in (-B / 2.0, B / 2.0):
                p = m.add_node(x, y, z_cap)
                fixed_base.append(p)
                d = deck_nodes[(x, y)]
                _support_bearings(m, d, p, fixed_x=(x == 0.0))

    m.add_nset("FIXED_BASE", fixed_base)
    add_rect_beam_section(m, "DECK_LONG", mat_name, H, edge_w, (0.0, 0.0, 1.0))
    add_rect_beam_section(m, "DECK_TRANS", mat_name, trans_d, trans_w, (0.0, 0.0, 1.0))
    add_rect_beam_section(m, "TOWER", mat_name, tower_w, tower_d, (1.0, 0.0, 0.0))
    add_rect_beam_section(m, "TOWER_CROSS", mat_name, 1.5, 1.5, (0.0, 0.0, 1.0))
    add_truss_section(m, "MAIN_CABLES", "CABLE_STEEL", main_area, no_compression=True)
    add_truss_section(m, "HANGERS", "CABLE_STEEL", hanger_area, no_compression=True)
    add_spring(m, "BEARING_SPRINGS", k_bearing)

    longest_i = max(range(len(spans)), key=lambda i: spans[i])
    mid_x = support_x[longest_i] + spans[longest_i] / 2.0
    nearest_x = min(stations, key=lambda x: abs(x - mid_x))
    live_nodes = [deck_nodes[(nearest_x, -B / 2.0)], deck_nodes[(nearest_x, B / 2.0)]]
    cloads = [(nid, 3, -live_total / len(live_nodes)) for nid in live_nodes] if live_total > 0 else []

    gravity_sets = ["DECK_LONG", "DECK_TRANS", "TOWER", "TOWER_CROSS", "MAIN_CABLES", "HANGERS"]
    types = [str(t).lower() for t in a.get("types", ["static", "modal"])]
    first = True
    if "static" in types:
        add_step_static(m, "GRAVITY", "FIXED_BASE", gravity_sets, nlgeom=True, first_step=True, cdp=False)
        first = False
        if cloads:
            add_step_static(m, "LIVE_LOAD", "FIXED_BASE", [], cloads=cloads, nlgeom=True, first_step=False, cdp=False)
    if "modal" in types:
        add_step_modal(m, "MODAL", "FIXED_BASE", int(a.get("modal_modes", 10)), first_step=first)
        first = False
    if a.get("moving_load") or "moving_load" in types:
        moving = [x for x in stations if support_x[longest_i] <= x <= support_x[longest_i + 1]]
        for k, x in enumerate(moving):
            nodes = [deck_nodes[(x, -B / 2.0)], deck_nodes[(x, B / 2.0)]]
            per = -live_total / len(nodes)
            add_step_static(m, f"MOVE_{k + 1:02d}", "FIXED_BASE", [],
                            cloads=[(nid, 3, per) for nid in nodes], nlgeom=True,
                            first_step=False, cdp=False, cload_new=True)

    meta = {
        "archetype": "suspension", "generator": "generate_suspension",
        "concept_ids": ["archetype_suspension", "el_t3d2", "sec_truss", "el_b31",
                        "con_anchor", "an_static", "pit_nonlinear_geometry"],
        "source_ids": ["M0008", "M0013", "M0047", "S1066", "S0849", "S0744"],
        "assumptions": [
            "Three-span suspension bridge with two towers and ground anchorages at the deck ends.",
            "Main cable and hangers are tension-only T3D2 elements; main cable profile is parabolic in the main span and linear in side spans.",
            "Hangers below deck level near the anchorages are omitted because they would be slack/physically below the deck.",
            "Deck is a two-edge-girder grillage; towers are vertical beam legs with cross beams.",
            "Cable sag, anchor position and tower height must be calibrated against the real bridge; NLGEOM is enabled.",
        ],
        "unknowns": ["main cable unstressed length", "actual sag", "anchor elevation", "tower saddle details"],
    }
    return m, meta
