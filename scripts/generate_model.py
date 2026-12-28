#!/usr/bin/env python3
"""Generate an Abaqus input deck, model card, and provenance trace from a JSON brief."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from bridge_generator import DEFAULT_SPEC, deep_merge, generate_girder, generate_box_girder
from bridge_generator_special import generate_cable_stayed, generate_suspension
from bridge_generator_other import generate_arch, generate_truss, generate_pier_foundation

ROOT = Path(__file__).resolve().parents[1]
DISPATCH = {
    "girder": generate_girder, "girder_grillage": generate_girder,
    "box_girder": generate_box_girder, "box_girder_shell": generate_box_girder,
    "cable_stayed": generate_cable_stayed, "cable-stayed": generate_cable_stayed,
    "suspension": generate_suspension,
    "arch": generate_arch, "truss": generate_truss,
    "pier_foundation": generate_pier_foundation, "pier": generate_pier_foundation,
}


def _card(spec: dict, meta: dict, inp_name: str, stats: dict, raw: dict | None = None) -> str:
    b = spec["bridge"]
    a = spec["analysis"]
    lines = []
    lines.append(f"# Model Card: {spec['project'].get('name', 'Bridge model')}")
    lines.append("")
    lines.append(f"- Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")
    lines.append(f"- Archetype: `{meta.get('archetype')}`")
    lines.append(f"- Generator: `{meta.get('generator')}`")
    lines.append(f"- Input deck: `{inp_name}`")
    lines.append(f"- Unit system: **SI (m, kg, s, N, Pa)**; gravity 9.81 m/s2; temperatures in K")
    lines.append(f"- Target Abaqus release: not pinned; verify version-dependent keywords in your release")
    lines.append("")
    lines.append("## Geometry and idealization")
    lines.append("")
    raw_bridge = (raw or {}).get("bridge", {})
    shown = raw_bridge if raw_bridge else b
    for k, v in shown.items():
        if k == "type":
            continue
        if isinstance(v, (list, dict)):
            lines.append(f"- `{k}` = {json.dumps(v, ensure_ascii=False)}")
        else:
            lines.append(f"- `{k}` = {v}")
    if not any(k != "type" for k in shown):
        lines.append("- No bridge geometry was supplied; defaults were used and must be reviewed.")
    lines.append("")
    lines.append("## Materials and sections")
    lines.append("")
    lines.append(f"- Structural material: `{b.get('material_name')}`, E = {b.get('E_Pa')} Pa, nu = {b.get('nu')}, density = {b.get('density_kg_m3')} kg/m3, alpha = {b.get('alpha_per_K')} 1/K")
    lines.append(f"- Material model: `{b.get('material_model', 'elastic')}`")
    lines.append(f"- Section strategy: {meta.get('archetype')} sections; see the input deck for exact thickness/depth/width values.")
    lines.append("")
    lines.append("## Analysis steps")
    lines.append("")
    lines.append(f"- Requested types: {a.get('types', ['static', 'modal'])}")
    lines.append(f"- Modal modes: {a.get('modal_modes', 10)}")
    lines.append(f"- Moving load / influence-line steps: {bool(a.get('moving_load'))}")
    lines.append("")
    lines.append("## Assumptions")
    lines.append("")
    for item in meta.get("assumptions", []):
        lines.append(f"- {item}")
    if meta.get("unknowns"):
        lines.append("")
        lines.append("## Unknowns that must be resolved before design use")
        lines.append("")
        for item in meta["unknowns"]:
            lines.append(f"- {item}")
    lines.append("")
    lines.append("## Knowledge provenance")
    lines.append("")
    lines.append("- Concepts: " + ", ".join(f"`{x}`" for x in meta.get("concept_ids", [])))
    lines.append("- Sources: " + ", ".join(f"`{x}`" for x in meta.get("source_ids", [])))
    lines.append("")
    lines.append("## Verification status")
    lines.append("")
    lines.append("- **The deck has not been solved in Abaqus by this generator.**")
    lines.append("- Run `python scripts/validate_inp.py <deck.inp>` for static checks.")
    lines.append("- Run `python scripts/audit_realism.py <deck.inp> <spec.json>` for physical checks.")
    lines.append("- Run the deck in the target Abaqus release and compare reactions, frequencies, and deformed shape with independent estimates.")
    lines.append("- Nonlinear concrete, contact, cable slack, and version-dependent options require solver verification.")
    lines.append("")
    lines.append("## Deck statistics")
    lines.append("")
    for k, v in stats.items():
        lines.append(f"- {k}: {v}")
    lines.append("")
    lines.append("## What this model can and cannot answer")
    lines.append("")
    lines.append("- It can answer global load path, bearing reactions, first-order member forces, and modal trends for the chosen idealization.")
    lines.append("- It cannot answer local plate/slab stress, bond slip, local buckling, fatigue crack growth, or code compliance without a refined submodel and calibrated material data.")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("spec", help="JSON bridge brief")
    ap.add_argument("--out-dir", default="examples/outputs", help="output directory")
    ap.add_argument("--name", default=None, help="output basename")
    ap.add_argument("--no-audit", action="store_true", help="skip linter/auditor invocation")
    args = ap.parse_args()

    raw = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    spec = deep_merge(DEFAULT_SPEC, raw)
    bridge_type = str(spec["bridge"].get("type", "girder")).lower()
    if bridge_type not in DISPATCH:
        raise SystemExit(f"Unsupported bridge type {bridge_type!r}; supported: {sorted(DISPATCH)}")
    model, meta = DISPATCH[bridge_type](spec)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    name = args.name or str(spec["project"].get("name", "bridge_model")).lower().replace(" ", "_")
    name = "".join(c for c in name if c.isalnum() or c in "_-") or "bridge_model"
    inp_path = out_dir / f"{name}.inp"
    inp_path.write_text(model.render(), encoding="utf-8")
    (out_dir / f"{name}_spec_used.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    trace = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "archetype": meta.get("archetype"),
        "generator": meta.get("generator"),
        "concept_ids": meta.get("concept_ids", []),
        "source_ids": meta.get("source_ids", []),
        "rule_ids": ["R001", "R002", "R003", "R009", "R014", "R026", "R027", "R028", "R038", "R046", "R058", "R059", "R063", "R064", "R065"],
        "assumptions": meta.get("assumptions", []),
        "unknowns": meta.get("unknowns", []),
    }
    (out_dir / f"{name}_source_trace.json").write_text(json.dumps(trace, ensure_ascii=False, indent=2), encoding="utf-8")
    stats = {
        "nodes": len(model.nodes), "elements": len(model.elements),
        "element_sets": len(model.elsets), "materials": len(model.materials),
        "sections": len(model.sections), "equations": len(model.equations),
        "steps": len(model.steps),
    }
    (out_dir / f"{name}_model_card.md").write_text(_card(spec, meta, inp_path.name, stats, raw), encoding="utf-8")

    if not args.no_audit:
        from validate_inp import validate
        from audit_realism import audit
        v = validate(inp_path)
        (out_dir / f"{name}_validate.json").write_text(json.dumps(v, ensure_ascii=False, indent=2), encoding="utf-8")
        a = audit(inp_path, out_dir / f"{name}_spec_used.json")
        (out_dir / f"{name}_audit.json").write_text(json.dumps(a, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"validate: {'PASS' if v['ok'] else 'FAIL'} errors={len(v['errors'])} warnings={len(v['warnings'])}")
        print(f"audit: {a['status'].upper()} errors={len(a['errors'])} warnings={len(a['warnings'])}")
    print(f"wrote {inp_path} ({len(model.nodes)} nodes, {len(model.elements)} elements)")


if __name__ == "__main__":
    main()
