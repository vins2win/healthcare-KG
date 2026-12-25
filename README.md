# Healthcare knowledge graph reference (vendor-neutral)

A standalone reference on healthcare knowledge graphs. It does not describe Forge and can be shared outside the project.

## License

This work is licensed under the [Creative Commons Attribution 4.0 International License](LICENSE).

| File | Content |
|---|---|
| [Healthcare-Knowledge-Graph-Reference.docx](./Healthcare-Knowledge-Graph-Reference.docx) | Word version (table of contents, numbered chapters, 16 diagrams) |
| [Healthcare-Knowledge-Graph-Reference.md](./Healthcare-Knowledge-Graph-Reference.md) | Markdown source of the Word document |
| [diagrams/](./diagrams/) | `NN-name.drawio.png` (editable PNG, draw.io model embedded) and `NN-name.drawio` |
| [paper/](./paper/) | Research paper (LaTeX): `main.tex`, `sections/`, `references.bib`, generated tables in `generated/`, compiled `main.pdf` |
| [hckg/](./hckg/), [tests/](./tests/) | HCKG-Bench: synthetic, licence-free benchmark for the paper's evaluation (stdlib only) |
| [tools/](./tools/) | Python generator for the diagrams (`dio.py`, `diagrams.py`), `export.sh`, and `style_docx.py` (table styling of the Word file) |

**Chapters:** about this document · executive summary · why healthcare KGs · work done so far (public KGs, programmes, reviews) · evidence by use case · open standards by layer · how to structure the graph (five layers, terminology spine, meta-model, Biolink/FHIR/OMOP alignment, LinkML, provenance, RDF vs property graph) · construction pipeline · automated schema discovery · LLM-assisted extraction · NVIDIA and comparable tools with selection guidance · serving (KG-RAG) · Europe (EHDS, GDPR, MDR, AI Act) · Kubernetes deployment · governance · maturity roadmap · risks and open questions · glossary · sources.

**Evidence convention:** ✔ = checked against the primary source in December 2026; *(unverified)* = re-check before external use. Examples are synthetic and use only public identifiers of well-known concepts.

## Editing diagrams

- Open any `diagrams/*.drawio.png` or `*.drawio` in draw.io / diagrams.net, edit, and export as PNG with "Include a copy of my diagram" enabled. The images in the Word file are the same PNGs, so they can also be opened in draw.io after saving them out of Word.
- To regenerate from code: `tools/export.sh` (all) or `tools/export.sh 04 11` (selected). Requires the draw.io desktop app; set `DRAWIO_BIN` if it is not in `/Applications`.

## Rebuilding the Word document

```bash
cd docs/knowledge-graph/healthcare-kg-reference
pandoc Healthcare-Knowledge-Graph-Reference.md -f markdown+pipe_tables+yaml_metadata_block \
  -o Healthcare-Knowledge-Graph-Reference.docx --toc --toc-depth=2 --number-sections \
  --resource-path=. --reference-doc=<optional-style-template.docx>
```

Then apply the table styling (2 cm margins, grey borders, dark header row, 9 pt): `python3 tools/style_docx.py` (needs `python-docx`).

## Research paper and benchmark

The paper *Terminology as the Spine: A Vendor-Neutral Reference Architecture for Healthcare Knowledge Graphs with Privacy-Bounded Automated Schema Discovery* turns this reference into a research article. It adds a reproducible evaluation (HCKG-Bench) with three experiments:

- **E1:** privacy-gated code-system and version fingerprinting.
- **E2:** drift monitoring against terminology releases.
- **E3:** anchored versus unconstrained LLM extraction, using a simulated extractor.

All data are synthetic. Only public code formats and check-digit algorithms are used; no licensed terminology is needed.

```bash
python3 -m hckg.experiment --seeds 10        # ~1 min; writes results/ and paper/generated/
python3 -m hckg.experiment --latex-only      # regenerate LaTeX from results/summary.json
python3 -m unittest tests.test_hckg          # unit tests
cd paper && pdflatex main && bibtex main && pdflatex main && pdflatex main
```

The paper includes the diagrams directly from `diagrams/` (`\graphicspath{{../diagrams/}}`).
