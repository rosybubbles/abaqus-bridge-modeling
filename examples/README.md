# Examples

Each JSON brief in `specs/` generates a complete starter model in `outputs/`:

```bash
python scripts/generate_model.py examples/specs/girder_2x30.json \
  --out-dir examples/outputs --name girder_2x30
```

| Spec | Archetype | Nodes | Elements | Audit |
|---|---|---:|---:|---|
| `girder_2x30.json` | Girder grillage | 130 | 168 | pass |
| `box_girder_40.json` | Box-girder shell | 82 | 78 | pass |
| `cable_stayed_100-300-100.json` | Cable-stayed | 154 | 247 | pass |
| `suspension_200-800-200.json` | Suspension | 172 | 279 | pass |
| `arch_120.json` | Arch | 72 | 120 | pass |
| `truss_100.json` | Truss | 55 | 176 | pass |
| `pier_foundation.json` | Pier + foundation | 82 | 85 | pass |

Generated files per model:

- `<name>.inp` — Abaqus input deck;
- `<name>_model_card.md` — assumptions, unknowns, provenance, verification status;
- `<name>_spec_used.json` — merged specification;
- `<name>_source_trace.json` — concept/rule/source IDs;
- `<name>_validate.json` — static checks;
- `<name>_audit.json` — physical-realism audit.

The decks have not been solved in Abaqus. Run them in the target release and check reactions, frequencies, cable forces, convergence, and mesh sensitivity.
