#!/usr/bin/env python3
"""Build the bilingual knowledge base and the 3D knowledge graph dataset."""
from __future__ import annotations

import hashlib
import json
import math
import random
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from kb_archetypes import ARCHETYPES
from kb_concepts import CONCEPTS
from kb_rules import RULES

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
WEB_DATA = ROOT / "web" / "data"

TYPE_COLORS = {
    "bridge_type": "#ff6b6b", "element": "#4ecdc4", "section": "#45b7d1",
    "material": "#f7b267", "constraint": "#c77dff", "mesh": "#95e06c",
    "analysis": "#5e8cff", "load": "#ff9f1c", "output": "#a0e7e5",
    "workflow": "#f4d35e", "pitfall": "#ff5d8f",
}
CLUSTER_CENTERS = {
    "workflow": (0, 0, 0), "bridge_type": (0, 55, 0), "element": (-65, 25, 25),
    "section": (-50, 55, -25), "material": (55, 55, 30), "constraint": (75, 10, -20),
    "mesh": (-75, -20, -35), "analysis": (60, -25, 40), "load": (45, -55, -20),
    "output": (0, -65, 25), "pitfall": (-25, -45, -60),
}

TOPIC_RULES = [
    (r"cable[- ]stayed|斜拉桥", ["archetype_cable_stayed", "el_t3d2", "con_cable_prestress"]),
    (r"suspension bridge|悬索桥", ["archetype_suspension", "el_t3d2", "con_anchor"]),
    (r"arch bridge|拱桥", ["archetype_arch", "el_b31", "con_arch_springing"]),
    (r"truss bridge|桁架桥", ["archetype_truss", "el_t3d2", "con_bearing_expansion"]),
    (r"box girder|box-girder|箱梁", ["archetype_box_girder", "el_s4r", "sec_shell"]),
    (r"rigid[- ]frame|刚构", ["archetype_rigid_frame", "con_pier_deck"]),
    (r"composite bridge|steel[- ]concrete|组合", ["archetype_composite", "con_tie", "con_embedded"]),
    (r"railway|train|high[- ]speed|铁路|列车", ["archetype_railway", "load_vehicle", "con_vehicle_link"]),
    (r"pedestrian|footbridge|人行", ["archetype_pedestrian", "an_frequency"]),
    (r"pile|foundation|soil[- ]structure|桩|基础|土", ["archetype_pier_foundation", "con_soil_structure", "el_springa"]),
    (r"concrete damaged plasticity|\bCDP\b|损伤塑性", ["mat_cdp", "el_c3d8r", "out_sdeg"]),
    (r"mohr[- ]coulomb|drucker[- ]prager", ["mat_mohr_coulomb", "mat_drucker_prager"]),
    (r"prestress|prestressed|预应力", ["load_prestress", "con_cable_prestress"]),
    (r"segmental|segment|节段", ["load_construction", "con_cable_prestress"]),
    (r"vehicle[- ]bridge|moving load|车桥|移动荷载", ["load_vehicle", "load_moving", "an_dynamic_implicit"]),
    (r"seismic|earthquake|抗震|地震", ["load_seismic", "an_dynamic_implicit", "con_soil_structure"]),
    (r"thermal|temperature|fire|温度|火灾", ["an_heat_transfer", "load_temperature", "mat_thermal"]),
    (r"fatigue|corrosion|疲劳|腐蚀", ["an_direct_cyclic", "mat_damage_umat", "out_peeq"]),
    (r"blast|explosion|impact|collision|爆炸|冲击|撞击", ["load_blast", "an_dynamic_explicit", "out_energy"]),
    (r"wind|风", ["load_wind", "an_dynamic_implicit"]),
    (r"buckling|屈曲", ["an_buckle", "an_static_riks"]),
    (r"modal|frequency|mode shape|模态|频率", ["an_frequency", "out_modal", "con_modal_support"]),
    (r"mesh|convergence|网格", ["mesh_convergence", "mesh_hex", "mesh_hourglass"]),
    (r"UHPC|ultra[- ]high performance|超高性能", ["mat_uhpc", "archetype_composite"]),
    (r"CFRP|FRP|纤维", ["mat_frp", "el_coh3d8", "sec_shell_composite"]),
    (r"bearing|支座", ["con_bearing_fixed", "con_bearing_expansion", "el_springa"]),
    (r"tie|coupling|constraint|约束|绑定", ["con_tie", "con_coupling", "con_equation"]),
    (r"orthotropic|steel deck|钢桥面", ["el_s4r", "mesh_shell", "archetype_box_girder"]),
]


def stable_jitter(key: str, scale: float = 1.0) -> tuple[float, float, float]:
    h = hashlib.sha256(key.encode("utf-8")).digest()
    rnd = random.Random(int.from_bytes(h[:8], "big"))
    return (rnd.uniform(-scale, scale), rnd.uniform(-scale, scale), rnd.uniform(-scale, scale))


def source_topics(text: str) -> list[str]:
    return [concept for pattern, concepts in TOPIC_RULES if re.search(pattern, text, re.I) for concept in concepts]


def source_concepts(text: str) -> list[str]:
    out = []
    for pattern, concepts in TOPIC_RULES:
        if re.search(pattern, text, re.I):
            out.extend(concepts)
    return sorted(set(out))


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    WEB_DATA.mkdir(parents=True, exist_ok=True)
    sources_doc = json.loads((DATA / "sources.json").read_text(encoding="utf-8"))
    sources = sources_doc["sources"]
    source_ids = {s["id"] for s in sources}
    concept_by_id = {c["id"]: c for c in CONCEPTS}
    rule_by_id = {r["id"]: r for r in RULES}
    arch_by_id = {a["id"]: a for a in ARCHETYPES}

    # Write the three human-readable knowledge files.
    (DATA / "concepts.json").write_text(json.dumps({
        "schema_version": "1.0", "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(CONCEPTS), "types": dict(Counter(c["type"] for c in CONCEPTS)), "concepts": CONCEPTS,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "rules.json").write_text(json.dumps({
        "schema_version": "1.0", "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(RULES), "rules": RULES,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "archetypes.json").write_text(json.dumps({
        "schema_version": "1.0", "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(ARCHETYPES), "archetypes": ARCHETYPES,
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    # Positions for knowledge nodes. Bridge types sit on a readable ring;
    # workflow nodes stay near the centre; other concept families cluster.
    positions: dict[str, tuple[float, float, float]] = {}
    nodes = []
    bridge_types = [c for c in CONCEPTS if c["type"] == "bridge_type"]
    bridge_angle = {c["id"]: 2.0 * math.pi * i / max(1, len(bridge_types)) for i, c in enumerate(bridge_types)}
    for c in CONCEPTS:
        if c["type"] == "bridge_type":
            ang = bridge_angle[c["id"]]
            jx, jy, jz = stable_jitter(c["id"], 7)
            pos = (72.0 * math.cos(ang) + jx, 72.0 * math.sin(ang) + jy, 16.0 + jz)
        elif c["type"] == "workflow":
            jx, jy, jz = stable_jitter(c["id"], 16)
            pos = (jx, jy, jz)
        else:
            cx, cy, cz = CLUSTER_CENTERS.get(c["type"], (0, 0, 0))
            jx, jy, jz = stable_jitter(c["id"], 20)
            pos = (cx + jx, cy + jy, cz + jz)
        positions[c["id"]] = pos
        nodes.append({
            "id": c["id"], "type": "concept", "subtype": c["type"],
            "label_en": c["name_en"], "label_zh": c["name_zh"],
            "desc_en": c["desc_en"], "desc_zh": c["desc_zh"],
            "abaqus": c["abaqus"], "best_for": c["best_for"], "avoid": c["avoid"],
            "checks": c["checks"], "source_ids": c["source_ids"],
            "related": c["related"], "tags": c["tags"],
            "color": TYPE_COLORS.get(c["type"], "#ffffff"),
            "size": 2.6 if c["type"] == "bridge_type" else (1.7 if c["type"] == "workflow" else 1.25),
            "x": pos[0], "y": pos[1], "z": pos[2],
        })

    # Archetype positions near their concept cluster.
    for a in ARCHETYPES:
        pts = [positions[x] for x in a["related_concepts"] if x in positions]
        if pts:
            base = tuple(sum(p[i] for p in pts) / len(pts) for i in range(3))
        else:
            base = (0, 55, 0)
        j = stable_jitter(a["id"], 7)
        pos = (base[0] + j[0], base[1] + j[1], base[2] + j[2])
        positions[a["id"]] = pos
        nodes.append({
            "id": a["id"], "type": "archetype", "subtype": "archetype",
            "label_en": a["name_en"], "label_zh": a["name_zh"],
            "desc_en": "; ".join(a["idealization"]), "desc_zh": "; ".join(a["idealization"]),
            "generator": a["generator"], "span_range": a["span_range"],
            "source_ids": a["source_ids"], "related": a["related_concepts"],
            "color": "#ffd166", "size": 3.0,
            "x": pos[0], "y": pos[1], "z": pos[2],
        })

    # Rule positions near their related concepts.
    for r in RULES:
        pts = [positions[x] for x in r["related"] if x in positions]
        if pts:
            base = tuple(sum(p[i] for p in pts) / len(pts) for i in range(3))
        else:
            base = CLUSTER_CENTERS.get("workflow", (0, 0, 0))
        j = stable_jitter(r["id"], 9)
        pos = (base[0] + j[0], base[1] + j[1], base[2] + j[2])
        positions[r["id"]] = pos
        nodes.append({
            "id": r["id"], "type": "rule", "subtype": r["category"],
            "label_en": r["title_en"], "label_zh": r["title_zh"],
            "desc_en": r["statement_en"], "desc_zh": r["statement_zh"],
            "severity": r["severity"], "check": r["check"],
            "source_ids": r["source_ids"], "related": r["related"],
            "color": "#ffffff", "size": 0.95,
            "x": pos[0], "y": pos[1], "z": pos[2],
        })

    # Source positions and topic edges.
    edges = []
    seen_edges = set()

    def add_edge(a: str, b: str, kind: str, weight: float = 1.0) -> None:
        if a == b or a not in positions or b not in positions:
            return
        key = tuple(sorted((a, b))) + (kind,)
        if key in seen_edges:
            return
        seen_edges.add(key)
        edges.append({"source": a, "target": b, "kind": kind, "weight": weight})

    for c in CONCEPTS:
        for rel in c["related"]:
            add_edge(c["id"], rel, "related", 1.0)
        for sid in c["source_ids"]:
            if sid in source_ids:
                add_edge(c["id"], sid, "supported_by", 2.0)
    for a in ARCHETYPES:
        for rel in a["related_concepts"]:
            add_edge(a["id"], rel, "uses", 1.5)
        for sid in a["source_ids"]:
            if sid in source_ids:
                add_edge(a["id"], sid, "supported_by", 2.0)
    for r in RULES:
        for rel in r["related"]:
            add_edge(r["id"], rel, "governs", 1.2)
        for sid in r["source_ids"]:
            if sid in source_ids:
                add_edge(r["id"], sid, "supported_by", 2.0)

    for s in sources:
        text = " ".join([
            s.get("title") or "", (s.get("abstract") or "")[:1500],
            " ".join(s.get("keywords") or []),
        ])
        linked = source_concepts(text)
        # Official manuals and repos get explicit topic links from title/doc id.
        if s.get("type") == "manual":
            title = s.get("title") or ""
            manual_map = {
                "*BEAM SECTION": ["sec_beam_rect", "el_b31", "pit_beam_orientation"],
                "*SHELL SECTION": ["sec_shell", "el_s4r", "pit_shell_normal"],
                "*SOLID SECTION": ["sec_solid", "el_c3d8r"],
                "*TRUSS SECTION": ["sec_truss", "el_t3d2", "pit_cable_slack"],
                "*CONCRETE DAMAGED PLASTICITY": ["mat_cdp", "out_sdeg"],
                "*CONCRETE COMPRESSION HARDENING": ["mat_cdp"],
                "*CONCRETE TENSION STIFFENING": ["mat_cdp"],
                "*TIE": ["con_tie", "pit_tie_master"],
                "*COUPLING": ["con_coupling"],
                "*RIGID BODY": ["con_rigid_body"],
                "*MPC": ["con_mpc"],
                "*EQUATION": ["con_equation"],
                "*SPRING": ["el_springa", "sec_spring"],
                "*CONNECTOR SECTION": ["el_conn3d2", "sec_connector"],
                "*BOUNDARY": ["load_displacement", "con_bearing_fixed"],
                "*CLOAD": ["load_concentrated"],
                "*DLOAD": ["load_gravity", "load_pressure"],
                "*AMPLITUDE": ["load_moving", "load_seismic"],
                "*STEP": ["wf_analysis", "an_static"],
                "*STATIC": ["an_static"],
                "*DYNAMIC": ["an_dynamic_implicit", "an_dynamic_explicit"],
                "*FREQUENCY": ["an_frequency"],
                "*BUCKLE": ["an_buckle"],
                "*OUTPUT": ["out_u", "out_history"],
                "*INITIAL CONDITIONS": ["load_prestress", "con_cable_prestress"],
                "*TEMPERATURE": ["load_temperature"],
                "*EMBEDDED REGION": ["con_embedded"],
                "*CONTACT PAIR": ["con_contact"],
                "*SURFACE": ["con_contact", "con_tie"],
                "*NODE": ["wf_geometry"],
                "*ELEMENT": ["wf_geometry"],
                "*NSET": ["wf_geometry"],
                "*ELSET": ["wf_geometry"],
            }
            for key, concepts in manual_map.items():
                if key in title:
                    linked.extend(concepts)
            if not linked:
                linked = ["wf_verify", "wf_document"]
        if s.get("type") == "repository":
            linked = ["wf_verify", "wf_document"] + linked
        linked = sorted(set(x for x in linked if x in concept_by_id))[:8]
        if linked:
            pts = [positions[x] for x in linked]
            base = tuple(sum(p[i] for p in pts) / len(pts) for i in range(3))
        else:
            base = (0, 0, 0)
        # Place sources in an outer shell, biased toward their primary topic.
        # This keeps the concept core readable and avoids a central line blob.
        primary = positions[linked[0]] if linked else (0.0, 0.0, 0.0)
        plen = math.sqrt(sum(v * v for v in primary)) or 1.0
        if plen < 1e-6:
            primary_dir = (0.0, 0.0, 0.0)
        else:
            primary_dir = (primary[0] / plen, primary[1] / plen, primary[2] / plen)
        # Blend topic direction with a deterministic isotropic direction so the
        # source halo surrounds the concept core instead of bunching on one side.
        h = hashlib.sha256(("dir:" + s["id"]).encode()).digest()
        u = int.from_bytes(h[:8], "big") / 0xFFFFFFFFFFFFFFFF
        v = int.from_bytes(h[8:16], "big") / 0xFFFFFFFFFFFFFFFF
        theta = 2.0 * math.pi * u
        phi = math.acos(2.0 * v - 1.0)
        random_dir = (math.sin(phi) * math.cos(theta), math.cos(phi), math.sin(phi) * math.sin(theta))
        mix = 0.72
        direction = (
            primary_dir[0] * (1 - mix) + random_dir[0] * mix,
            primary_dir[1] * (1 - mix) + random_dir[1] * mix,
            primary_dir[2] * (1 - mix) + random_dir[2] * mix,
        )
        dlen = math.sqrt(sum(x * x for x in direction)) or 1.0
        direction = tuple(x / dlen for x in direction)
        hval = int(hashlib.sha256(("r:" + s["id"]).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
        if s.get("type") == "manual":
            radius = 104.0 + 18.0 * hval
        elif s.get("type") == "repository":
            radius = 116.0 + 22.0 * hval
        else:
            radius = 132.0 + 58.0 * hval
        j = stable_jitter(s["id"], 13)
        pos = (direction[0] * radius + j[0], direction[1] * radius + j[1], direction[2] * radius + j[2])
        positions[s["id"]] = pos
        source_type = s.get("type", "article")
        color = "#f6c85f" if source_type == "manual" else ("#9b8cff" if source_type == "repository" else "#8fa3bf")
        nodes.append({
            "id": s["id"], "type": "source", "subtype": source_type,
            "label_en": s["title"], "label_zh": s["title"],
            "year": s.get("year"), "language": s.get("language"),
            "venue": s.get("venue") or s.get("publisher") or "",
            "authors": (s.get("authors") or [])[:4], "doi": s.get("doi") or "",
            "url": s.get("url") or "", "oa_url": s.get("oa_url") or "",
            "is_oa": bool(s.get("is_oa")), "cited_by_count": s.get("cited_by_count") or 0,
            "abstract": (s.get("abstract") or "")[:420],
            "topics": linked, "source_api": s.get("source_api"),
            "color": color, "size": 0.58 if source_type == "manual" else (0.46 if source_type == "repository" else 0.32),
            "x": pos[0], "y": pos[1], "z": pos[2],
        })
        for cid in linked:
            add_edge(s["id"], cid, "mentions", 0.8)

    # Normalize positions to a comfortable radius.
    max_abs = max(max(abs(v) for v in p) for p in positions.values()) or 1.0
    scale = 150.0 / max_abs
    for n in nodes:
        n["x"] = round(n["x"] * scale, 3)
        n["y"] = round(n["y"] * scale, 3)
        n["z"] = round(n["z"] * scale, 3)

    graph = {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "stats": {
            "nodes": len(nodes), "edges": len(edges),
            "sources": len(sources), "concepts": len(CONCEPTS),
            "rules": len(RULES), "archetypes": len(ARCHETYPES),
            "chinese_sources": sum(1 for s in sources if s.get("language") == "zh"),
            "open_access": sum(1 for s in sources if s.get("is_oa")),
            "with_doi": sum(1 for s in sources if s.get("doi")),
            "with_abstract": sum(1 for s in sources if s.get("abstract")),
            "manuals": sum(1 for s in sources if s.get("type") == "manual"),
            "repositories": sum(1 for s in sources if s.get("type") == "repository"),
            "countries_or_regions": None,
        },
        "node_types": {
            "source": {"label_en": "Source", "label_zh": "资料", "color": "#8fa3bf"},
            "concept": {"label_en": "Concept", "label_zh": "概念", "color": "#4ecdc4"},
            "rule": {"label_en": "Rule", "label_zh": "规则", "color": "#ffffff"},
            "archetype": {"label_en": "Archetype", "label_zh": "桥型原型", "color": "#ffd166"},
        },
        "concept_colors": TYPE_COLORS,
        "nodes": nodes, "edges": edges,
    }
    (DATA / "graph.json").write_text(json.dumps(graph, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (WEB_DATA / "graph.json").write_text(json.dumps(graph, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    stats = {
        "sources": len(sources), "scholarly": sum(1 for s in sources if s["source_api"] == "OpenAlex"),
        "manuals": sum(1 for s in sources if s["type"] == "manual"),
        "repositories": sum(1 for s in sources if s["type"] == "repository"),
        "chinese_sources": sum(1 for s in sources if s.get("language") == "zh"),
        "with_doi": sum(1 for s in sources if s.get("doi")),
        "with_abstract": sum(1 for s in sources if s.get("abstract")),
        "open_access": sum(1 for s in sources if s.get("is_oa")),
        "concepts": len(CONCEPTS), "rules": len(RULES), "archetypes": len(ARCHETYPES),
        "graph_nodes": len(nodes), "graph_edges": len(edges),
        "concept_types": dict(Counter(c["type"] for c in CONCEPTS)),
        "rule_categories": dict(Counter(r["category"] for r in RULES)),
        "source_years": dict(Counter(str(s.get("year")) for s in sources).most_common(15)),
        "source_languages": dict(Counter(s.get("language") or "und" for s in sources)),
    }
    (DATA / "knowledge_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
