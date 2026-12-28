"""Arch, truss, and pier-foundation generators."""
from __future__ import annotations

import math

from bridge_generator import (
    InpModel, add_structural_material, add_rect_beam_section, add_truss_section,
    add_spring, add_equation, add_step_static, add_step_modal, _add_shared_node,
    positive, nonnegative, fmt,
)


def _support_bearings(m: InpModel, deck_node: int, p_node: int, fixed_x: bool) -> None:
    m.add_element("SPRINGA", [deck_node, p_node], "BEARING_SPRINGS")
    add_equation(m, deck_node, p_node, 2)
    if fixed_x:
        add_equation(m, deck_node, p_node, 1)


# ------------------------------------------------------------------------ arch
def generate_arch(spec: dict) -> tuple[InpModel, dict]:
    b = spec["bridge"]
    a = spec["analysis"]
    spans = [positive(x, "spans_m") for x in b["spans_m"]]
    if len(spans) != 1:
        raise ValueError("arch generator expects a single span")
    L = spans[0]
    B = positive(b["deck_width_m"], "deck_width_m")
    H = positive(b["deck_depth_m"], "deck_depth_m")
    edge_w = positive(b.get("deck_edge_width_m", 0.8), "deck_edge_width_m")
    trans_w = positive(b.get("transverse_beam_width_m", 0.35), "transverse_beam_width_m")
    trans_d = positive(b.get("transverse_beam_depth_m", 1.2), "transverse_beam_depth_m")
    rise = positive(b.get("arch_rise_m", 0.2 * L), "arch_rise_m")
    clearance = positive(b.get("arch_clearance_m", 1.5), "arch_clearance_m")
    n_per_span = int(b.get("elements_per_span", 20))
    if n_per_span < 4:
        raise ValueError("elements_per_span must be >= 4 for an arch")
    arch_type = str(b.get("arch_type", "deck")).lower()
    if arch_type not in ("deck", "tied"):
        raise ValueError("arch_type must be 'deck' or 'tied'")
    rib_y_offset = positive(b.get("arch_rib_offset_m", 0.5), "arch_rib_offset_m")
    rib_w = positive(b.get("arch_rib_width_m", 0.8), "arch_rib_width_m")
    rib_d = positive(b.get("arch_rib_depth_m", 1.2), "arch_rib_depth_m")
    col_w = positive(b.get("spandrel_column_width_m", 0.6), "spandrel_column_width_m")
    col_d = positive(b.get("spandrel_column_depth_m", 0.6), "spandrel_column_depth_m")
    brace_w = positive(b.get("arch_brace_width_m", 0.4), "arch_brace_width_m")
    brace_d = positive(b.get("arch_brace_depth_m", 0.6), "arch_brace_depth_m")
    hanger_area = positive(b.get("hanger_area_m2", 0.005), "hanger_area_m2")
    pier_h = positive(b["pier_height_m"], "pier_height_m")
    bearing_h = positive(b["bearing_height_m"], "bearing_height_m")
    k_bearing = positive(b["bearing_vertical_stiffness_N_per_m"], "bearing_vertical_stiffness_N_per_m")
    E = positive(b["E_Pa"], "E_Pa")
    nu = float(b["nu"])
    rho = positive(b["density_kg_m3"], "density_kg_m3")
    alpha = float(b["alpha_per_K"])
    zero_t = float(b["zero_temperature_K"])
    mat_name = str(b["material_name"])
    hanger_E = positive(b.get("cable_E_Pa", 1.95e11), "cable_E_Pa")
    hanger_rho = positive(b.get("cable_density_kg_m3", 7850.0), "cable_density_kg_m3")
    hanger_alpha = float(b.get("cable_alpha_per_K", 1.2e-5))
    live_total = nonnegative(b.get("live_load_total_N", 0.0), "live_load_total_N")

    n = n_per_span
    stations = [round(L * i / n, 6) for i in range(n + 1)]
    deck_z = rise + clearance
    y_deck = B / 2.0
    y_rib = B / 2.0 + rib_y_offset

    m = InpModel(str(spec["project"].get("name", "Arch bridge")) + " - beam model")
    add_structural_material(m, mat_name, E, nu, rho, alpha, zero_t, cdp=False,
                            fc=float(b.get("fc_Pa", 40e6)), ft=float(b.get("ft_Pa", 2.6e6)))
    if arch_type == "tied":
        add_structural_material(m, "HANGER_STEEL", hanger_E, 0.3, hanger_rho, hanger_alpha, zero_t, cdp=False)

    cache: dict = {}
    deck_nodes = {}
    arch_nodes = {}
    for x in stations:
        u = 2.0 * x / L - 1.0
        z_arch = rise * (1.0 - u * u)
        for y in (-y_deck, y_deck):
            deck_nodes[(x, y)] = _add_shared_node(m, cache, x, y, deck_z)
        for y in (-y_rib, y_rib):
            arch_nodes[(x, y)] = _add_shared_node(m, cache, x, y, z_arch)

    for x0, x1 in zip(stations[:-1], stations[1:]):
        for y in (-y_deck, y_deck):
            m.add_element("B31", [deck_nodes[(x0, y)], deck_nodes[(x1, y)]], "DECK_LONG")
        for y in (-y_rib, y_rib):
            m.add_element("B31", [arch_nodes[(x0, y)], arch_nodes[(x1, y)]], "ARCH_RIB")
    for x in stations:
        m.add_element("B31", [deck_nodes[(x, -y_deck)], deck_nodes[(x, y_deck)]], "DECK_TRANS")
    for i, x in enumerate(stations):
        if i % 4 == 0:
            m.add_element("B31", [arch_nodes[(x, -y_rib)], arch_nodes[(x, y_rib)]], "ARCH_BRACE")
        if i == 0 or i == n:
            continue
        for y_sign in (-1.0, 1.0):
            a_node = arch_nodes[(x, y_sign * y_rib)]
            d_node = deck_nodes[(x, y_sign * y_deck)]
            if arch_type == "tied":
                m.add_element("T3D2", [a_node, d_node], "HANGERS")
            else:
                m.add_element("B31", [a_node, d_node], "SPANDREL_COLUMN")

    fixed_base = [arch_nodes[(stations[0], -y_rib)], arch_nodes[(stations[0], y_rib)],
                  arch_nodes[(stations[-1], -y_rib)], arch_nodes[(stations[-1], y_rib)]]
    z_bearing = deck_z - H / 2.0 - bearing_h
    for x in (stations[0], stations[-1]):
        for y in (-y_deck, y_deck):
            p = m.add_node(x, y, z_bearing)
            fixed_base.append(p)
            _support_bearings(m, deck_nodes[(x, y)], p, fixed_x=(x == stations[0]))
    m.add_nset("FIXED_BASE", fixed_base)

    add_rect_beam_section(m, "DECK_LONG", mat_name, H, edge_w, (0.0, 0.0, 1.0))
    add_rect_beam_section(m, "DECK_TRANS", mat_name, trans_d, trans_w, (0.0, 0.0, 1.0))
    add_rect_beam_section(m, "ARCH_RIB", mat_name, rib_d, rib_w, (0.0, 0.0, 1.0))
    add_rect_beam_section(m, "ARCH_BRACE", mat_name, brace_d, brace_w, (0.0, 0.0, 1.0))
    if "SPANDREL_COLUMN" in m.elsets:
        add_rect_beam_section(m, "SPANDREL_COLUMN", mat_name, col_w, col_d, (1.0, 0.0, 0.0))
    if "HANGERS" in m.elsets:
        add_truss_section(m, "HANGERS", "HANGER_STEEL", hanger_area, no_compression=True)
    add_spring(m, "BEARING_SPRINGS", k_bearing)

    mid_x = L / 2.0
    nearest_x = min(stations, key=lambda x: abs(x - mid_x))
    live_nodes = [deck_nodes[(nearest_x, -y_deck)], deck_nodes[(nearest_x, y_deck)]]
    cloads = [(nid, 3, -live_total / len(live_nodes)) for nid in live_nodes] if live_total > 0 else []

    gravity_sets = ["DECK_LONG", "DECK_TRANS", "ARCH_RIB", "ARCH_BRACE"] + \
                   [s for s in ("SPANDREL_COLUMN", "HANGERS") if s in m.elsets]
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

    meta = {
        "archetype": "arch", "generator": "generate_arch",
        "concept_ids": ["archetype_arch", "el_b31", "el_t3d2", "sec_beam_rect",
                        "con_arch_springing", "an_buckle", "an_static"],
        "source_ids": ["M0042", "M0008", "M0040", "S0772", "S0386", "S0626"],
        "assumptions": [
            f"Single-span {arch_type} arch with parabolic ribs; deck is a two-edge-girder grillage at z = rise + clearance.",
            "Arch springings are fixed; deck ends are supported on vertical bearing springs with transverse restraint and one longitudinal fixed end.",
            "Deck arch uses spandrel columns; tied arch uses tension-only hangers. Both retain deck end supports for model stability.",
            "Rib cross braces are provided every fourth station; local plate buckling and masonry backfill are not modeled.",
        ],
        "unknowns": ["actual arch axis", "rib section variation", "abutment stiffness", "backfill interaction"],
    }
    return m, meta


# ----------------------------------------------------------------------- truss
def generate_truss(spec: dict) -> tuple[InpModel, dict]:
    b = spec["bridge"]
    a = spec["analysis"]
    spans = [positive(x, "spans_m") for x in b["spans_m"]]
    if len(spans) != 1:
        raise ValueError("truss generator expects a single span")
    L = spans[0]
    B = positive(b["deck_width_m"], "deck_width_m")
    depth = positive(b.get("truss_depth_m", 10.0), "truss_depth_m")
    panel_target = positive(b.get("panel_length_m", 10.0), "panel_length_m")
    n_panels = max(2, int(round(L / panel_target)))
    panel = L / n_panels
    truss_area = positive(b.get("truss_member_area_m2", 0.03), "truss_member_area_m2")
    brace_area = positive(b.get("brace_area_m2", 0.01), "brace_area_m2")
    deck_edge_w = positive(b.get("deck_edge_width_m", 0.8), "deck_edge_width_m")
    deck_depth = positive(b.get("deck_depth_m", 0.8), "deck_depth_m")
    trans_w = positive(b.get("transverse_beam_width_m", 0.35), "transverse_beam_width_m")
    trans_d = positive(b.get("transverse_beam_depth_m", 0.8), "transverse_beam_depth_m")
    E = positive(b["E_Pa"], "E_Pa")
    nu = float(b["nu"])
    rho = positive(b["density_kg_m3"], "density_kg_m3")
    alpha = float(b["alpha_per_K"])
    zero_t = float(b["zero_temperature_K"])
    mat_name = str(b["material_name"])
    deck_E = positive(b.get("deck_E_Pa", 3.45e10), "deck_E_Pa")
    deck_rho = positive(b.get("deck_density_kg_m3", 2500.0), "deck_density_kg_m3")
    live_total = nonnegative(b.get("live_load_total_N", 0.0), "live_load_total_N")

    m = InpModel(str(spec["project"].get("name", "Truss bridge")) + " - 3D truss")
    add_structural_material(m, mat_name, E, nu, rho, alpha, zero_t, cdp=False)
    add_structural_material(m, "DECK_CONC", deck_E, 0.2, deck_rho, 1.0e-5, zero_t, cdp=False)

    y_plane = B / 2.0
    nodes: dict[tuple[int, str], int] = {}
    center_nodes = []
    for i in range(n_panels + 1):
        x = i * panel
        for side, y in (("L", -y_plane), ("R", y_plane)):
            nodes[(i, f"B{side}")] = m.add_node(x, y, 0.0)
            nodes[(i, f"T{side}")] = m.add_node(x, y, depth)
        center_nodes.append(m.add_node(x, 0.0, 0.0))

    # Truss members.
    for i in range(n_panels):
        for side in ("L", "R"):
            m.add_element("T3D2", [nodes[(i, f"B{side}")], nodes[(i + 1, f"B{side}")]], "TRUSS_MEMBERS")
            m.add_element("T3D2", [nodes[(i, f"T{side}")], nodes[(i + 1, f"T{side}")]], "TRUSS_MEMBERS")
            if i % 2 == 0:
                m.add_element("T3D2", [nodes[(i, f"B{side}")], nodes[(i + 1, f"T{side}")]], "TRUSS_MEMBERS")
            else:
                m.add_element("T3D2", [nodes[(i, f"T{side}")], nodes[(i + 1, f"B{side}")]], "TRUSS_MEMBERS")
    for i in range(n_panels + 1):
        for side in ("L", "R"):
            m.add_element("T3D2", [nodes[(i, f"B{side}")], nodes[(i, f"T{side}")]], "TRUSS_MEMBERS")
        m.add_element("T3D2", [nodes[(i, "TL")], nodes[(i, "TR")]], "LATERAL_BRACING")
        m.add_element("T3D2", [nodes[(i, "BL")], nodes[(i, "BR")]], "LATERAL_BRACING")
    for i in range(n_panels):
        m.add_element("T3D2", [nodes[(i, "TL")], nodes[(i + 1, "TR")]], "LATERAL_BRACING")
        m.add_element("T3D2", [nodes[(i, "TR")], nodes[(i + 1, "TL")]], "LATERAL_BRACING")
        m.add_element("T3D2", [nodes[(i, "BL")], nodes[(i + 1, "BR")]], "LATERAL_BRACING")
        m.add_element("T3D2", [nodes[(i, "BR")], nodes[(i + 1, "BL")]], "LATERAL_BRACING")

    # Deck grillage: centre longitudinal beam and transverse beams at every panel point.
    for i in range(n_panels):
        m.add_element("B31", [center_nodes[i], center_nodes[i + 1]], "DECK_LONG_CENTER")
    for i in range(n_panels + 1):
        m.add_element("B31", [nodes[(i, "BL")], center_nodes[i]], "DECK_TRANS")
        m.add_element("B31", [center_nodes[i], nodes[(i, "BR")]], "DECK_TRANS")

    # Simply supported truss: pin at left, roller at right.
    support_lines = []
    for side in ("L", "R"):
        support_lines.append(f"{nodes[(0, f'B{side}')]}, 1, 3, 0.")
        support_lines.append(f"{nodes[(n_panels, f'B{side}')]}, 2, 3, 0.")
    m.add_nset("SUPPORT_NODES", [nodes[(0, "BL")], nodes[(0, "BR")], nodes[(n_panels, "BL")], nodes[(n_panels, "BR")]])

    add_truss_section(m, "TRUSS_MEMBERS", mat_name, truss_area, no_compression=False)
    add_truss_section(m, "LATERAL_BRACING", mat_name, brace_area, no_compression=False)
    add_rect_beam_section(m, "DECK_LONG_CENTER", "DECK_CONC", deck_depth, deck_edge_w, (0.0, 0.0, 1.0))
    add_rect_beam_section(m, "DECK_TRANS", "DECK_CONC", trans_d, trans_w, (0.0, 0.0, 1.0))

    mid_i = n_panels // 2
    live_nodes = [center_nodes[mid_i]]
    cloads = [(live_nodes[0], 3, -live_total)] if live_total > 0 else []
    gravity_sets = ["TRUSS_MEMBERS", "LATERAL_BRACING", "DECK_LONG_CENTER", "DECK_TRANS"]
    types = [str(t).lower() for t in a.get("types", ["static", "modal"])]
    first = True
    if "static" in types:
        add_step_static(m, "GRAVITY", None, gravity_sets, nlgeom=False, first_step=True, cdp=False,
                        boundary_lines=support_lines)
        first = False
        if cloads:
            add_step_static(m, "LIVE_LOAD", None, [], cloads=cloads, nlgeom=False,
                            first_step=False, cdp=False, boundary_lines=support_lines)
    if "modal" in types:
        add_step_modal(m, "MODAL", None, int(a.get("modal_modes", 10)), first_step=first,
                       boundary_lines=support_lines)
        first = False

    meta = {
        "archetype": "truss", "generator": "generate_truss",
        "concept_ids": ["archetype_truss", "el_t3d2", "sec_truss", "con_bearing_expansion",
                        "an_buckle", "an_static"],
        "source_ids": ["M0008", "M0042", "M0047", "S1140"],
        "assumptions": [
            "Pin-jointed 3D truss with T3D2 members; deck is a separate beam grillage connected to the bottom chord nodes.",
            "Left bottom-chord nodes are pinned in x, y, z; right nodes are rollers restraining y and z.",
            "Panel count is rounded from the requested panel length; actual panel length is L / n_panels.",
            "Gusset stiffness, secondary bending and local buckling require a shell/solid submodel.",
        ],
        "unknowns": ["member section schedule", "gusset detail", "lateral bracing layout"],
    }
    return m, meta


# ------------------------------------------------------------- pier foundation
def generate_pier_foundation(spec: dict) -> tuple[InpModel, dict]:
    b = spec["bridge"]
    a = spec["analysis"]
    H = positive(b.get("pier_height_m", 10.0), "pier_height_m")
    pier_w = positive(b.get("pier_width_m", 1.8), "pier_width_m")
    pier_d = positive(b.get("pier_depth_m", 1.5), "pier_depth_m")
    cap_sx = positive(b.get("pile_spacing_x_m", 3.0), "pile_spacing_x_m")
    cap_sy = positive(b.get("pile_spacing_y_m", 3.0), "pile_spacing_y_m")
    cap_w = positive(b.get("cap_beam_width_m", 1.2), "cap_beam_width_m")
    cap_d = positive(b.get("cap_beam_depth_m", 1.5), "cap_beam_depth_m")
    pile_L = positive(b.get("pile_length_m", 20.0), "pile_length_m")
    pile_d = positive(b.get("pile_diameter_m", 1.0), "pile_diameter_m")
    pile_segments = int(b.get("pile_segments", 5))
    if pile_segments < 2:
        raise ValueError("pile_segments must be >= 2")
    k_lat = positive(b.get("soil_lateral_stiffness_N_per_m", 5.0e7), "soil_lateral_stiffness_N_per_m")
    k_vert = positive(b.get("soil_tip_stiffness_N_per_m", 2.0e8), "soil_tip_stiffness_N_per_m")
    spring_offset = positive(b.get("soil_spring_offset_m", 0.5), "soil_spring_offset_m")
    vertical_load = float(b.get("vertical_load_N", 5.0e6))
    lateral_load = float(b.get("lateral_load_N", 5.0e5))
    E = positive(b["E_Pa"], "E_Pa")
    nu = float(b["nu"])
    rho = positive(b["density_kg_m3"], "density_kg_m3")
    alpha = float(b["alpha_per_K"])
    zero_t = float(b["zero_temperature_K"])
    mat_name = str(b["material_name"])

    m = InpModel(str(spec["project"].get("name", "Pier foundation")) + " - beam/spring model")
    add_structural_material(m, mat_name, E, nu, rho, alpha, zero_t, cdp=False,
                            fc=float(b.get("fc_Pa", 40e6)), ft=float(b.get("ft_Pa", 2.6e6)))

    # Pile cap grid at z = 0.
    xs = [-cap_sx / 2.0, 0.0, cap_sx / 2.0]
    ys = [-cap_sy / 2.0, 0.0, cap_sy / 2.0]
    cap_nodes = {(x, y): m.add_node(x, y, 0.0) for x in xs for y in ys}
    for x in xs:
        for y0, y1 in zip(ys[:-1], ys[1:]):
            m.add_element("B31", [cap_nodes[(x, y0)], cap_nodes[(x, y1)]], "CAP_BEAM")
    for y in ys:
        for x0, x1 in zip(xs[:-1], xs[1:]):
            m.add_element("B31", [cap_nodes[(x0, y)], cap_nodes[(x1, y)]], "CAP_BEAM")

    # Pier column.
    top = m.add_node(0.0, 0.0, H)
    m.add_element("B31", [cap_nodes[(0.0, 0.0)], top], "PIER_COL")

    fixed_base = []
    pile_nodes = []
    for sx in (-cap_sx / 2.0, cap_sx / 2.0):
        for sy in (-cap_sy / 2.0, cap_sy / 2.0):
            head = cap_nodes[(sx, sy)]
            chain = [head]
            for k in range(1, pile_segments + 1):
                z = -pile_L * k / pile_segments
                chain.append(m.add_node(sx, sy, z))
            for n0, n1 in zip(chain[:-1], chain[1:]):
                m.add_element("B31", [n0, n1], "PILE")
            pile_nodes.append(chain)
            for idx, n in enumerate(chain):
                x, y, z = m.nodes[n]
                gx = m.add_node(x + spring_offset, y, z)
                gy = m.add_node(x, y + spring_offset, z)
                fixed_base.extend([gx, gy])
                m.add_element("SPRINGA", [n, gx], "SOIL_X")
                m.add_element("SPRINGA", [n, gy], "SOIL_Y")
                if idx == len(chain) - 1:
                    gz = m.add_node(x, y, z - spring_offset)
                    fixed_base.append(gz)
                    m.add_element("SPRINGA", [n, gz], "SOIL_Z")

    m.add_nset("FIXED_BASE", fixed_base)
    add_rect_beam_section(m, "PIER_COL", mat_name, pier_w, pier_d, (1.0, 0.0, 0.0))
    add_rect_beam_section(m, "CAP_BEAM", mat_name, cap_d, cap_w, (0.0, 0.0, 1.0))
    add_rect_beam_section(m, "PILE", mat_name, pile_d, pile_d, (1.0, 0.0, 0.0))
    add_spring(m, "SOIL_X", k_lat)
    add_spring(m, "SOIL_Y", k_lat)
    add_spring(m, "SOIL_Z", k_vert)

    gravity_sets = ["PIER_COL", "CAP_BEAM", "PILE"]
    service_cloads = [(top, 3, -abs(vertical_load)), (top, 1, lateral_load)]
    types = [str(t).lower() for t in a.get("types", ["static", "modal"])]
    first = True
    if "static" in types:
        add_step_static(m, "GRAVITY", "FIXED_BASE", gravity_sets, nlgeom=False, first_step=True, cdp=False)
        first = False
        add_step_static(m, "SERVICE_LOAD", "FIXED_BASE", [], cloads=service_cloads, nlgeom=False,
                        first_step=False, cdp=False)
    if "modal" in types:
        add_step_modal(m, "MODAL", "FIXED_BASE", int(a.get("modal_modes", 10)), first_step=first)
        first = False

    meta = {
        "archetype": "pier_foundation", "generator": "generate_pier_foundation",
        "concept_ids": ["archetype_pier_foundation", "el_b31", "el_springa",
                        "con_soil_structure", "mat_mohr_coulomb", "an_soils"],
        "source_ids": ["M0014", "M0015", "M0047", "S0832", "S0462", "S1128"],
        "assumptions": [
            "Pier, cap and piles are beam elements; soil is represented by Winkler springs along each pile.",
            "Pile section is an equivalent square of side pile_diameter_m; replace with a circular section for design.",
            "Lateral springs act in global x and y at every pile node; a vertical spring acts at each pile tip.",
            "Soil spring stiffness values are placeholders and must be calibrated to site-specific p-y/t-z/q-z curves.",
        ],
        "unknowns": ["site soil profile", "p-y/t-z/q-z curves", "pile group interaction", "scour depth"],
    }
    return m, meta
