"""Combine bilingual concept modules and validate references."""
from kb_concepts_core import CORE
from kb_concepts_materials import MATERIALS_CONSTRAINTS
from kb_concepts_mesh import MESH_ANALYSIS_IO

CONCEPTS = CORE + MATERIALS_CONSTRAINTS + MESH_ANALYSIS_IO

# Small consistency fixes for cross-references.
for _c in CONCEPTS:
    if _c["id"] == "mesh_shell":
        _c["related"] = ["el_s4r", "mesh_convergence"]
    if _c["id"] == "archetype_railway":
        _c["related"] = ["an_dynamic_implicit", "load_vehicle", "con_vehicle_link"]
    if _c["id"] == "an_dynamic_explicit":
        _c["related"] = ["load_blast", "load_impact", "mat_cdp"] if False else ["load_blast", "mat_cdp"]

CONCEPT_IDS = {c["id"] for c in CONCEPTS}
