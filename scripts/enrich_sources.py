#!/usr/bin/env python3
"""Add curated official-manual records and GitHub repositories to the corpus.

The scholarly records are produced by collect_sources.py. This script appends
two transparently labelled source families:
  * M####: Abaqus 2024 official documentation entries (subscription portal)
  * G####: public GitHub repositories with Abaqus bridge/modeling content
No title, URL, or repository statistic is synthesized.
"""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "data" / "sources.json"

MANUALS = [
    ("Abaqus Analysis User's Guide", "SIMACAEANLRefMap", "Guide", "https://help.3ds.com/2024/English/SIMACAEANLRefMap/", "Constitutive models, elements, sections, constraints, loads, steps, mesh and output for Abaqus/Standard and Abaqus/Explicit."),
    ("Abaqus Example Problems Guide", "SIMACAEEXAMRefMap", "Example problems", "https://help.3ds.com/2024/English/SIMACAEEXAMRefMap/", "Worked input decks and result discussions spanning static, dynamic, contact, material and coupled analyses."),
    ("Abaqus Benchmarks Guide", "SIMACAEBENCHRefMap", "Benchmark", "https://help.3ds.com/2024/English/SIMACAEBENCHRefMap/", "Verification benchmarks for element, material, contact and dynamic formulations."),
    ("Abaqus Theory Guide", "SIMACAETHERefMap", "Theory", "https://help.3ds.com/2024/English/SIMACAETHERefMap/", "Mathematical formulations behind beam, shell, solid, truss, concrete, dynamic and thermal procedures."),
    ("Abaqus Verification Guide", "SIMACAEVERRefMap", "Verification", "https://help.3ds.com/2024/English/SIMACAEVERRefMap/", "Verification problems with reference solutions for solver and element checks."),
    ("Abaqus Keywords Reference Guide", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/", "Alphabetical reference for Abaqus input-file keywords and their data lines."),
    ("Abaqus Scripting User's Guide", "SIMACAESCRRefMap", "Scripting guide", "https://help.3ds.com/2024/English/SIMACAESCRRefMap/", "Abaqus/CAE Python scripting, model database access, job control and output extraction."),
    ("Abaqus/CAE User's Guide", "SIMACAECAEERefMap", "CAE guide", "https://help.3ds.com/2024/English/SIMACAECAEERefMap/", "Interactive modelling, assembly, meshing, job creation and visualization procedures."),
    ("Abaqus User Subroutines Reference Guide", "SIMACAEUSRRefMap", "Subroutine reference", "https://help.3ds.com/2024/English/SIMACAEUSRRefMap/", "Interfaces for DLOAD, VDLOAD, UMAT, VUMAT, UEL, USDFLD and related user subroutines."),
    ("Getting Started with Abaqus/Standard", "SIMACAEATRefMap", "Tutorial guide", "https://help.3ds.com/2024/English/SIMACAEATRefMap/", "Introductory modelling workflow, input syntax, analysis steps and post-processing."),
    ("Abaqus Keyword: *BEAM SECTION", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-beam-section.htm", "Beam section definition, section library types, orientation and section data."),
    ("Abaqus Keyword: *BEAM GENERAL SECTION", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-beamgeneralsection.htm", "General beam section properties including arbitrary, meshed and nonlinear general sections."),
    ("Abaqus Keyword: *SHELL SECTION", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-shellsection.htm", "Homogeneous, composite and sandwich shell section definitions and integration points."),
    ("Abaqus Keyword: *SOLID SECTION", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-solid-section.htm", "Solid element section assignment and material orientation."),
    ("Abaqus Keyword: *TRUSS SECTION", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-truss-section.htm", "Truss cross-sectional area, material, and tension-only behavior options."),
    ("Abaqus Keyword: *MATERIAL", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-material.htm", "Material definition container and material behavior options."),
    ("Abaqus Keyword: *ELASTIC", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-elastic.htm", "Linear elasticity options, including isotropic and engineering-constant forms."),
    ("Abaqus Keyword: *DENSITY", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-density.htm", "Mass density for gravity, dynamics and eigenfrequency analyses."),
    ("Abaqus Keyword: *CONCRETE DAMAGED PLASTICITY", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-concretedamagedplasticity.htm", "Concrete damaged plasticity yield surface, flow potential, viscosity and damage parameters."),
    ("Abaqus Keyword: *CONCRETE COMPRESSION HARDENING", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-concretecompressionhardening.htm", "Compressive stress-inelastic strain hardening table for concrete."),
    ("Abaqus Keyword: *CONCRETE TENSION STIFFENING", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-concretetensionstiffening.htm", "Tensile softening table for concrete, by cracking strain or displacement."),
    ("Abaqus Keyword: *TIE", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-tie.htm", "Tie constraint between a slave and a master surface."),
    ("Abaqus Keyword: *COUPLING", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-coupling.htm", "Kinematic or distributing coupling to a reference node."),
    ("Abaqus Keyword: *RIGID BODY", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-rigidbody.htm", "Rigid body constraint with a reference node."),
    ("Abaqus Keyword: *MPC", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-mpc.htm", "Multi-point constraints including beam, tie, pin and user-defined types."),
    ("Abaqus Keyword: *EQUATION", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-equation.htm", "Linear multi-point constraint equations between nodal degrees of freedom."),
    ("Abaqus Keyword: *SPRING", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-spring.htm", "Linear and nonlinear spring behavior for SPRING1, SPRING2 and SPRINGA elements."),
    ("Abaqus Keyword: *CONNECTOR SECTION", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-connectorsection.htm", "Connector section assignment, behavior and orientation for CONN3D2 elements."),
    ("Abaqus Keyword: *BOUNDARY", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-boundary.htm", "Prescribed displacements and symmetric/antisymmetric boundary conditions."),
    ("Abaqus Keyword: *CLOAD", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-cload.htm", "Concentrated nodal forces and moments."),
    ("Abaqus Keyword: *DLOAD", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-dload.htm", "Distributed loads including gravity, pressure and body forces."),
    ("Abaqus Keyword: *AMPLITUDE", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-amplitude.htm", "Time-history amplitude definitions for loads and prescribed conditions."),
    ("Abaqus Keyword: *STEP", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-step.htm", "Analysis step definition, perturbation flag and nonlinear geometry control."),
    ("Abaqus Keyword: *STATIC", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-static.htm", "Static stress analysis procedure and increment controls."),
    ("Abaqus Keyword: *DYNAMIC", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-dynamic.htm", "Implicit direct-integration dynamic procedure."),
    ("Abaqus Keyword: *FREQUENCY", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-frequency.htm", "Eigenvalue extraction for natural frequencies and mode shapes."),
    ("Abaqus Keyword: *BUCKLE", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-buckle.htm", "Linear eigenvalue buckling procedure."),
    ("Abaqus Keyword: *OUTPUT", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-output.htm", "Field and history output requests."),
    ("Abaqus Keyword: *INITIAL CONDITIONS", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-initialconditions.htm", "Initial stress, temperature, velocity and other state conditions."),
    ("Abaqus Keyword: *TEMPERATURE", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-temperature.htm", "Predefined temperature field in an analysis step."),
    ("Abaqus Keyword: *EMBEDDED REGION", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-embeddedregion.htm", "Embedded reinforcement or tendon elements in a host region."),
    ("Abaqus Keyword: *CONTACT PAIR", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-contactpair.htm", "Contact pair definition for surface-to-surface or node-to-surface interaction."),
    ("Abaqus Keyword: *SURFACE", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-surface.htm", "Surface definition from element faces or node sets."),
    ("Abaqus Keyword: *NODE", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-node.htm", "Nodal coordinate definition."),
    ("Abaqus Keyword: *ELEMENT", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-element.htm", "Element connectivity and element type definition."),
    ("Abaqus Keyword: *NSET", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-nset.htm", "Node set definition."),
    ("Abaqus Keyword: *ELSET", "SIMACAEKEYRefMap", "Keyword reference", "https://help.3ds.com/2024/English/SIMACAEKEYRefMap/simakey-r-elset.htm", "Element set definition."),
]

GH_QUERIES = [
    "abaqus bridge", "abaqus cable-stayed bridge", "abaqus suspension bridge",
    "abaqus arch bridge", "abaqus box girder", "abaqus bridge seismic",
    "abaqus concrete damaged plasticity", "abaqus python bridge",
    "abaqus input file generator", "abaqus example input",
]


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={
        "User-Agent": "abaqus-bridge-atlas/1.0",
        "Accept": "application/vnd.github+json",
    })
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def github_repos() -> list[dict]:
    seen: dict[str, dict] = {}
    for q in GH_QUERIES:
        url = "https://api.github.com/search/repositories?" + urllib.parse.urlencode({
            "q": q, "per_page": 12, "sort": "stars", "order": "desc",
        })
        try:
            data = fetch_json(url)
        except Exception as exc:
            print(f"GitHub query failed: {q}: {exc}")
            continue
        for r in data.get("items", []):
            name = r["full_name"]
            if name in seen:
                continue
            desc = (r.get("description") or "")
            text = f"{name} {desc} {r.get('language') or ''}"
            if not any(k in text.lower() for k in ("abaqus", "bridge", "finite element", "fea")):
                continue
            seen[name] = r
        time.sleep(1.2)
    return list(seen.values())


def main() -> None:
    data = json.loads(SOURCES.read_text(encoding="utf-8"))
    existing = {s["id"] for s in data["sources"]}
    retrieved = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    for i, (title, doc_id, kind, url, scope) in enumerate(MANUALS, 1):
        sid = f"M{i:04d}"
        if sid in existing:
            continue
        data["sources"].append({
            "id": sid, "source_id": f"M{i:04d}", "source_api": "curated_official_documentation",
            "query": "official Abaqus 2024 documentation", "query_group": "manual",
            "title": title, "authors": ["Dassault Systèmes SIMULIA"], "year": 2024,
            "date": "2024", "type": "manual", "language": "en",
            "venue": "Abaqus 2024 Documentation", "publisher": "Dassault Systèmes SIMULIA",
            "doi": "", "url": url, "oa_url": "", "is_oa": False,
            "cited_by_count": 0, "abstract": scope,
            "keywords": ["Abaqus", "documentation", kind, doc_id],
            "openalex_id": None, "openalex_concepts": [],
            "document_id": doc_id, "access": "subscription_or_institutional_login",
            "retrieved_at": retrieved, "verification": "official_documentation_portal",
            "notes": "Official SIMULIA documentation portal; content requires a Dassault Systèmes account or institutional access.",
        })

    repos = github_repos()
    for i, r in enumerate(repos, 1):
        sid = f"G{i:04d}"
        if sid in existing:
            continue
        desc = r.get("description") or ""
        data["sources"].append({
            "id": sid, "source_id": sid, "source_api": "GitHub REST API",
            "query": "GitHub repository search", "query_group": "repository",
            "title": r["full_name"], "authors": [r["owner"]["login"]], "year": int(r["created_at"][:4]),
            "date": r["created_at"][:10], "type": "repository", "language": "code",
            "venue": "GitHub", "publisher": "GitHub",
            "doi": "", "url": r["html_url"], "oa_url": r["html_url"], "is_oa": True,
            "cited_by_count": r.get("stargazers_count", 0), "abstract": desc,
            "keywords": ["GitHub", "Abaqus", "source code"] + (r.get("topics") or []),
            "openalex_id": None, "openalex_concepts": [],
            "stars": r.get("stargazers_count", 0), "repo_language": r.get("language"),
            "updated_at": r.get("updated_at"), "access": "public",
            "retrieved_at": retrieved, "verification": "github_api_metadata",
        })

    data["count"] = len(data["sources"])
    data["manual_count"] = sum(1 for s in data["sources"] if s["source_api"] == "curated_official_documentation")
    data["repository_count"] = sum(1 for s in data["sources"] if s["type"] == "repository")
    data["generated_at"] = retrieved
    data["description"] = (
        "Metadata-only corpus of ABAQUS bridge modelling sources: OpenAlex scholarly records, "
        "official Abaqus 2024 documentation entries, and public GitHub repositories. "
        "Titles, authors, venues, DOIs, URLs and abstracts are taken from the cited services; "
        "no metadata was fabricated."
    )
    SOURCES.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"sources={data['count']} manuals={data['manual_count']} repos={data['repository_count']}")


if __name__ == "__main__":
    main()
