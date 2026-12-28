PYTHON ?= python3

.PHONY: test graph docs examples serve check clean

test:
	$(PYTHON) -m unittest discover -s tests -v

graph:
	$(PYTHON) scripts/build_knowledge_base.py

docs:
	$(PYTHON) scripts/render_reference_index.py
	$(PYTHON) scripts/render_diagrams.py

examples:
	@for spec in examples/specs/*.json; do \
		name=$$(basename "$$spec" .json); \
		$(PYTHON) scripts/generate_model.py "$$spec" --out-dir examples/outputs --name "$$name"; \
	done

serve:
	$(PYTHON) scripts/serve_atlas.py --port 8000

check:
	$(PYTHON) scripts/validate_inp.py examples/outputs/girder_2x30.inp
	$(PYTHON) scripts/audit_realism.py examples/outputs/girder_2x30.inp examples/outputs/girder_2x30_spec_used.json

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
