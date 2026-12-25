from dio import D

ALL = []


def reg(f):
    ALL.append(f)
    return f


# ---------------------------------------------------------------- 01
@reg
def d01():
    d = D("01-kg-families", 1400, 720, "Five families of healthcare knowledge graphs")
    rows = [
        ("l5", "5 · LLM-era graphs", "Graphs built or used to ground language models: entity graphs extracted from text, community summaries, subgraph retrieval for question answering.", "Microsoft GraphRAG · KG-RAG on SPOKE · MedGraphRAG · vendor text-to-KG blueprints"),
        ("n", "4 · Enterprise / operational graphs", "Metadata, master data, identity and lineage: which source carries which concept, who owns it, how it flows.", "Data catalogues (DCAT) · lineage graphs · EMPI identity graphs · data-product graphs"),
        ("l3", "3 · Clinical / patient-level graphs", "Patients, encounters, diagnoses, procedures, observations and medications over time, coded with standard terminologies.", "FHIR RDF · OMOP projections · EHR-derived disease–symptom graphs · temporal patient graphs"),
        ("l2", "2 · Biomedical / research graphs", "Genes, proteins, pathways, drugs, diseases, phenotypes and literature integrated from public databases.", "Hetionet · SPOKE · PrimeKG/OptimusKG · RTX-KG2 · Monarch KG · CKG · DRKG"),
        ("l1", "1 · Terminology & ontology graphs", "Coded vocabularies with hierarchies, definitions and cross-maps; the shared spine that all other layers anchor to.", "SNOMED CT · ICD-10-GM/ICD-11 · LOINC · OPS · ATC · HPO · Mondo · UMLS · OMOP vocabularies"),
    ]
    d.text(40, 55, 380, 24, "<b>Family</b>", 13, "left")
    d.text(450, 55, 480, 24, "<b>What it represents</b>", 13, "left")
    d.text(960, 55, 400, 24, "<b>Typical examples</b>", 13, "left")
    for k, (kind, a, b, c) in enumerate(rows):
        y = 85 + k * 120
        d.box(f"f{k}", 40, y, 380, 100, a, kind, 15, bold=True)
        d.box(f"d{k}", 450, y, 480, 100, b, "w", 12, extra="align=left;spacingLeft=8;")
        d.box(f"e{k}", 960, y, 400, 100, c, "w", 12, extra="align=left;spacingLeft=8;")
    d.text(40, 690, 1320, 24, "Mature programmes combine families 1 + 2 + 3 and add 5 on top; family 4 is where many enterprise data platforms start.", 12, "left", "#444444")
    return d


# ---------------------------------------------------------------- 02
@reg
def d02():
    d = D("02-reference-architecture", 1400, 940, "Reference architecture: five layers with terminology as the spine")
    cons = ["Clinical decision support<br>(regulated, gated)", "Researchers &amp;<br>cohort tools", "Data scientists<br>(embeddings, GNN)", "LLM assistants<br>(cited answers)", "Federated networks<br>(EHDS, OHDSI)"]
    for k, c in enumerate(cons):
        d.box(f"u{k}", 40 + k * 270, 60, 240, 56, c, "w", 12)
    d.group("L5", 30, 135, 1340, 120, "L5 · Serving &amp; AI", "l5")
    srv = ["Query APIs<br>Cypher/GQL · SPARQL · FHIR", "GraphRAG / KG-RAG<br>with edge citations", "Embeddings &amp; GNN<br>link prediction", "Cohort &amp; feasibility<br>queries", "Aggregate / federated<br>export"]
    for k, c in enumerate(srv):
        d.box(f"s{k}", 50 + k * 265, 170, 240, 64, c, "w", 12)
    d.group("L4", 30, 275, 1340, 120, "L4 · Metadata, provenance &amp; governance (cross-cutting)", "l4")
    meta = ["Provenance<br>PROV-O", "Mappings<br>SSSOM", "Licence &amp;<br>consent", "Versions &amp;<br>bitemporal time", "Shapes<br>SHACL / ShEx", "Catalogue<br>DCAT"]
    for k, c in enumerate(meta):
        d.box(f"m{k}", 50 + k * 220, 310, 200, 64, c, "w", 12)
    d.group("L3", 30, 420, 430, 250, "L3 · Clinical data", "l3")
    d.group("L2", 485, 420, 430, 250, "L2 · Biomedical knowledge", "l2")
    d.group("L1", 940, 420, 430, 250, "L1 · Terminology (spine)", "l1")
    for k, c in enumerate(["FHIR / OMOP source of truth", "Pseudonymised patient–event projection", "Temporal facts (valid + recorded time)"]):
        d.box(f"c{k}", 50, 455 + k * 68, 390, 54, c, "w", 12)
    for k, c in enumerate(["Licence-checked subsets of public KGs", "Normalised to Biolink classes / predicates", "Drug · gene · disease · phenotype · pathway"]):
        d.box(f"b{k}", 505, 455 + k * 68, 390, 54, c, "w", 12)
    for k, c in enumerate(["SNOMED CT · ICD-10-GM · OPS · LOINC · ATC", "HPO · Mondo · Orphanet · OMOP vocabularies", "Versioned releases, hierarchies, crosswalks"]):
        d.box(f"t{k}", 960, 455 + k * 68, 390, 54, c, "w", 12)
    d.group("SRC", 30, 720, 1340, 190, "Sources", "n")
    src = ["HIS / EHR<br>(HL7 v2, CSV, DB)", "FHIR servers<br>(MII profiles)", "OMOP CDM<br>databases", "Public KGs<br>(KGX, TSV, RDF)", "Literature &amp;<br>clinical text", "Terminology<br>releases (RF2, ClaML)"]
    for k, c in enumerate(src):
        d.cyl(f"r{k}", 55 + k * 220, 765, 190, 110, c, "w")
    d.edge("r0", "L3", "ingest", exit="t", entry=(0.3, 1))
    d.edge("r1", "L3", "", exit="t", entry=(0.75, 1))
    d.edge("r3", "L2", "subset import", exit="t", entry=(0.5, 1))
    d.edge("r4", "L2", "extract (candidate)", dashed=True, exit="t", entry=(0.85, 1))
    d.edge("r5", "L1", "load versions", exit="t", entry=(0.5, 1))
    d.text(700, 18, 670, 30, "<b>Rule: every L2 and L3 node anchors to an L1 concept</b>", 13, "right", "#6C8EBF")
    for k in range(5):
        d.edge(f"s{k}", f"u{k}", exit="t", entry="b")
    return d


# ---------------------------------------------------------------- 03
@reg
def d03():
    d = D("03-terminology-spine-example", 1400, 760, "Terminology as the spine: one synthetic patient linked to shared knowledge")
    d.group("G3", 30, 70, 380, 640, "L3 · Clinical (synthetic, pseudonymised)", "l3")
    d.group("G1", 470, 70, 440, 640, "L1 · Terminology", "l1")
    d.group("G2", 970, 70, 400, 640, "L2 · Biomedical knowledge", "l2")
    d.box("p", 60, 120, 320, 56, "<b>Patient</b> PSN-7F3A<br>(pseudonym, synthetic)", "w")
    d.box("e", 60, 230, 320, 56, "<b>Encounter</b> E-01<br>inpatient, 2026-03", "w")
    d.box("c", 60, 340, 320, 56, "<b>Condition</b><br>coded ICD-10-GM E11.9", "w")
    d.box("o", 60, 450, 320, 56, "<b>Observation</b> HbA1c 8.1 %<br>coded LOINC 4548-4", "w")
    d.box("m", 60, 560, 320, 56, "<b>Medication use</b><br>coded ATC A10BA02", "w")
    d.box("icd", 500, 120, 380, 56, "<b>ICD-10-GM E11.9</b><br>Type 2 diabetes mellitus without complications", "w", 11)
    d.box("sct", 500, 230, 380, 56, "<b>SNOMED CT 44054006</b><br>Diabetes mellitus type 2", "w", 11)
    d.box("mondo", 500, 340, 380, 56, "<b>MONDO:0005148</b><br>type 2 diabetes mellitus", "w", 11)
    d.box("loinc", 500, 450, 380, 56, "<b>LOINC 4548-4</b><br>Hemoglobin A1c (blood)", "w", 11)
    d.box("atc", 500, 560, 380, 56, "<b>ATC A10BA02</b><br>metformin", "w", 11)
    d.box("drug", 1000, 450, 340, 56, "<b>Drug</b> metformin<br>CHEBI:6801", "w")
    d.box("hp", 1000, 230, 340, 56, "<b>Phenotype</b> Hyperglycemia<br>HP:0003074", "w")
    d.box("gene", 1000, 600, 340, 56, "<b>Gene / target</b><br>e.g. AMPK subunit genes", "w")
    d.edge("p", "e", "had encounter")
    d.edge("e", "c", "recorded")
    d.edge("c", "icd", "coded as", exit="r", entry="l")
    d.edge("o", "loinc", "coded as", exit="r", entry="l")
    d.edge("m", "atc", "coded as", exit="r", entry="l")
    d.edge("icd", "sct", "skos:broadMatch (SSSOM)", color="#6C8EBF")
    d.edge("sct", "mondo", "skos:exactMatch (SSSOM)", color="#6C8EBF")
    d.edge("atc", "drug", "maps to", color="#6C8EBF", exit="r", entry=(0, 0.8))
    d.edge("drug", "mondo", "biolink:treats", color="#82B366", exit="l", entry="r")
    d.edge("mondo", "hp", "has phenotype", color="#82B366", exit="r", entry="l")
    d.edge("drug", "gene", "affects", color="#82B366", exit="b", entry="t")
    d.text(30, 718, 1340, 30, "Every edge carries provenance (source, version, licence, confidence, time). Codes are public identifiers; the patient is synthetic.", 12, "left", "#444444")
    return d


# ---------------------------------------------------------------- 04
@reg
def d04():
    d = D("04-core-meta-model", 1400, 880, "Core meta-model (schema) of a healthcare knowledge graph")
    d.group("GC", 30, 70, 420, 560, "Clinical (L3)", "l3")
    d.box("pat", 60, 110, 360, 50, "<b>Patient</b> (pseudonym only)", "w")
    d.box("enc", 60, 200, 360, 50, "<b>Encounter</b> (period, type, unit)", "w")
    d.group("EV", 50, 285, 380, 330, "Clinical events (all time-stamped)", "w")
    for k, c in enumerate(["Condition", "Procedure", "Observation (value, unit UCUM)", "Medication use", "Specimen / Imaging study"]):
        d.box(f"ev{k}", 70, 320 + k * 58, 340, 44, c, "l3", 12)
    d.group("GT", 500, 70, 400, 560, "Terminology (L1)", "l1")
    d.box("csv", 530, 110, 340, 50, "<b>CodeSystemVersion</b> (immutable)", "w")
    d.box("con", 530, 210, 340, 70, "<b>Concept</b><br>system · code · display · status", "w", 13)
    d.box("vs", 530, 350, 160, 90, "<b>ValueSet</b><br>versioned,<br>ECL / intensional", "w", 11)
    d.box("map", 710, 350, 160, 90, "<b>Mapping</b> (SSSOM)<br>predicate · confidence · justification", "w", 11)
    d.box("isa", 530, 500, 340, 60, "IS-A / part-of hierarchy<br>(transitive closure materialised)", "w", 11)
    d.group("GK", 950, 70, 420, 560, "Biomedical knowledge (L2, Biolink classes)", "l2")
    for k, c in enumerate(["Disease", "PhenotypicFeature", "Drug / ChemicalEntity", "Gene / Protein", "Pathway / BiologicalProcess", "Publication (evidence)"]):
        d.box(f"k{k}", 980, 105 + k * 72, 360, 50, f"<b>{c}</b>", "w")
    d.text(970, 545, 390, 70, "every L2 node → <b>ANCHORED_TO / EQUIVALENT_TO</b> a Concept", 12, "center", "#6C8EBF")
    d.group("GM", 30, 660, 1340, 190, "Metadata &amp; provenance (L4): attached to every node and edge", "l4")
    for k, c in enumerate(["<b>Assertion</b><br>edge reified or edge properties", "<b>Source dataset</b><br>name · version · DCAT<br>(prov:wasDerivedFrom)", "<b>Activity</b><br>load run · pipeline · model id<br>(prov:wasGeneratedBy)", "<b>Agent</b><br>curator · pipeline · LLM<br>(prov:wasAttributedTo)", "<b>Licence</b><br>terms · redistribution", "<b>Time</b><br>valid · recorded (bitemporal)"]):
        d.box(f"g{k}", 50 + k * 220, 710, 200, 110, c, "w", 12)
    d.edge("pat", "enc", "HAS_ENCOUNTER")
    d.edge("enc", "EV", "HAS_EVENT")
    d.edge("EV", "con", "CODED_AS", exit="r", entry="l", color="#6C8EBF", width=2)
    d.edge("con", "csv", "IN_VERSION", exit="t", entry="b")
    d.edge("vs", "con", "includes", exit="t", entry=(0.23, 1))
    d.edge("map", "con", "subject / object", exit="t", entry=(0.77, 1))
    d.edge("isa", "vs", "", exit=(0.23, 0), entry="b", dashed=True, arrow="none")
    d.edge("GK", "con", "", exit="l", entry="r", color="#6C8EBF", width=2)
    return d

# ---------------------------------------------------------------- 05
@reg
def d05():
    d = D("05-standards-map", 1400, 860, "Open standards by layer")
    cols = [
        ("l1", "Terminology", ["SNOMED CT (RF2, OWL, ECL)", "ICD-10-GM · ICD-11 Foundation", "OPS · Alpha-ID-SE", "LOINC · UCUM", "ATC · RxNorm", "HPO · Mondo · Orphanet", "FHIR CodeSystem / ValueSet / ConceptMap"]),
        ("l2", "Biomedical knowledge", ["Biolink Model", "KGX exchange format", "OBO Foundry ontologies", "GO · ChEBI · UBERON", "Bioregistry (prefixes / CURIEs)", "Phenopackets (ISO 4454:2022)"]),
        ("l3", "Clinical data", ["HL7 FHIR R4 / R5", "FHIR RDF + ShEx", "HL7 v2 · IHE profiles", "OMOP CDM v5.4", "openEHR (archetypes, AQL)", "CDISC SDTM / ODM", "MII core dataset (FHIR)"]),
        ("l4", "Metadata &amp; provenance", ["W3C PROV-O", "SSSOM (mappings)", "DCAT v3 (catalogue)", "SHACL · ShEx (shapes)", "LinkML (schema as code)", "FAIR principles"]),
        ("l5", "Graph model &amp; query", ["RDF 1.1 / 1.2 · OWL 2", "SPARQL 1.1 / 1.2", "Labelled property graph", "ISO/IEC 39075:2024 GQL", "openCypher", "FHIR REST / Search"]),
    ]
    for c, (kind, head, items) in enumerate(cols):
        x = 30 + c * 272
        d.box(f"h{c}", x, 70, 256, 50, head, kind, 14, bold=True)
        for r, it in enumerate(items):
            d.box(f"i{c}_{r}", x, 135 + r * 70, 256, 56, it, "w", 12)
    d.group("X", 30, 650, 1340, 180, "Cross-cutting rules", "n")
    rules = ["Identifiers: global IRIs / CURIEs from a prefix registry", "Every mapping has a predicate, confidence and justification", "Every assertion has source, version, licence and time", "Shapes validate every release before publishing"]
    for k, r in enumerate(rules):
        d.box(f"x{k}", 50 + k * 330, 695, 310, 100, r, "w", 12)
    return d


# ---------------------------------------------------------------- 06
@reg
def d06():
    d = D("06-construction-pipeline", 1500, 600, "Construction pipeline")
    st = [
        ("Ingest", "ETL from DBs, FHIR, HL7 v2, public KGs; NLP / LLM over text"),
        ("Discover", "schema &amp; semantic-type discovery of each source"),
        ("Normalise", "code systems, versions, units (UCUM), identifiers"),
        ("Align", "entity resolution; code mapping; SSSOM records"),
        ("Assert", "typed edges with provenance, licence, time"),
        ("Validate", "SHACL / ShEx, quality metrics, expert samples"),
        ("Publish", "versioned release + manifest (KGX, RDF, dumps)"),
        ("Serve", "APIs, RAG, analytics, federated export"),
    ]
    for k, (a, b) in enumerate(st):
        x = 30 + k * 182
        kind = "l1" if k < 4 else ("l4" if k < 7 else "l5")
        d.box(f"s{k}", x, 120, 160, 150, f"<b>{k + 1}. {a}</b><br><br>{b}", kind, 12)
        if k:
            d.edge(f"s{k - 1}", f"s{k}", exit="r", entry="l")
    d.box("cand", 400, 360, 360, 80, "<b>Candidate tier</b><br>NLP/LLM output and low-confidence mappings, kept apart from curated edges", "y", 12)
    d.box("rev", 860, 360, 300, 80, "<b>Human review</b><br>four-eyes for schema, mappings, extracted facts", "y", 12)
    d.edge("s3", "cand", "low confidence", exit=(0.3, 1), entry=(0.75, 0), dashed=True)
    d.edge("cand", "rev", exit="r", entry="l")
    d.edge("rev", "s4", "approved", exit=(0.2, 0), entry="b")
    d.edge("s5", "s3", "fail → fix mapping", exit="t", entry="t", dashed=True, color="#B85450")
    d.box("ev", 30, 500, 1440, 60, "<b>Event-driven incremental updates</b> (new terminology version, new source, approved mapping) <b>+ periodic reproducible full rebuild</b> from the manifest", "n", 12)
    return d

# ---------------------------------------------------------------- 07
@reg
def d07():
    d = D("07-automated-schema-discovery", 1500, 900, "Automated schema discovery and mapping into the graph")
    d.group("A", 30, 60, 1440, 250, "Discover (automatic)", "l1")
    a = [
        ("1 · Harvest metadata", "information_schema / JDBC catalog · FHIR CapabilityStatement &amp; profiles · HL7 v2 message structure · file headers"),
        ("2 · Profile", "row counts · distinct counts · null rate · patterns · top values (code / term columns only)"),
        ("3 · Detect semantic type", "regex + check-digit rules (ICD, OPS, LOINC, PZN) · code-system fingerprinting against terminology server · ML (Sherlock/Sato-style)"),
        ("4 · Infer structure", "keys &amp; foreign keys (inclusion dependencies) · patient / encounter grain · time columns"),
    ]
    for k, (h, t) in enumerate(a):
        d.box(f"a{k}", 50 + k * 355, 100, 335, 60, f"<b>{h}</b>", "w", 13)
        d.box(f"at{k}", 50 + k * 355, 170, 335, 120, t, "w", 11)
        if k:
            d.edge(f"a{k - 1}", f"a{k}", exit="r", entry="l")
    d.group("B", 30, 340, 1440, 250, "Match &amp; propose (automatic, scored)", "l4")
    b = [
        ("5 · Schema matching", "name / structure matchers (COMA-style, Valentine benchmark) · embedding similarity · instance overlap"),
        ("6 · LLM proposal", "LLM ranks target classes / slots given column profile + retrieved target schema (Biolink, FHIR, OMOP, LinkML)"),
        ("7 · Value mapping", "local codes → standard concepts (Usagi-style) · ontology matching (LogMap, BERTMap)"),
        ("8 · Ensemble &amp; score", "combine matchers · calibrated confidence · explain evidence"),
    ]
    for k, (h, t) in enumerate(b):
        d.box(f"b{k}", 50 + k * 355, 380, 335, 60, f"<b>{h}</b>", "w", 13)
        d.box(f"bt{k}", 50 + k * 355, 450, 335, 120, t, "w", 11)
        if k:
            d.edge(f"b{k - 1}", f"b{k}", exit="r", entry="l")
    d.group("C", 30, 620, 1440, 250, "Approve &amp; generate", "l5")
    c = [
        ("9 · Review", "four-eyes approval UI; accept / edit / reject; rejections become training feedback"),
        ("10 · Mapping spec", "SSSOM (codes) + LinkML (schema) + RML / YARRRML (row → triple)"),
        ("11 · Generate", "loaders, SHACL shapes, DDL, virtual KG (Ontop) or materialised ETL"),
        ("12 · Load, validate, monitor", "shape checks · metrics · schema-drift detection → re-scan"),
    ]
    for k, (h, t) in enumerate(c):
        d.box(f"c{k}", 50 + k * 355, 660, 335, 60, f"<b>{h}</b>", "w", 13)
        d.box(f"ct{k}", 50 + k * 355, 730, 335, 120, t, "w", 11)
        if k:
            d.edge(f"c{k - 1}", f"c{k}", exit="r", entry="l")
    d.edge("A", "B", "", exit="b", entry="t", width=3)
    d.edge("B", "C", "", exit="b", entry="t", width=3)
    return d


# ---------------------------------------------------------------- 08
@reg
def d08():
    d = D("08-schema-as-code", 1400, 760, "Schema as code: one model, many generated artefacts")
    ins = ["Biolink Model (classes, predicates)", "FHIR StructureDefinitions / MII profiles", "OMOP CDM table definitions", "Discovered source schemas (approved)", "Local extensions (e.g. German billing codes)"]
    for k, t in enumerate(ins):
        d.box(f"i{k}", 30, 90 + k * 115, 330, 80, t, "l1", 12)
    d.box("hub", 520, 260, 360, 200, "<b>Healthcare KG schema</b><br>(LinkML YAML, versioned in Git)<br><br>classes · slots · enums bound to ValueSets · mappings to Biolink / FHIR / OMOP", "nv", 13)
    outs = ["OWL ontology", "SHACL / ShEx shapes", "JSON Schema / Pydantic", "SQL DDL (PostgreSQL, Snowflake, …)", "Graph DB constraints (Cypher / GQL)", "RML / YARRRML mappings", "GraphQL / API types", "Documentation site"]
    for k, t in enumerate(outs):
        d.box(f"o{k}", 1040, 70 + k * 82, 330, 62, t, "l2", 12)
        d.edge("hub", f"o{k}", exit="r", entry="l", color="#82B366")
    for k in range(len(ins)):
        d.edge(f"i{k}", "hub", exit="r", entry="l", color="#6C8EBF")
    d.text(30, 700, 1340, 40, "Changing the target (another database, RDF, a Spark job) means adding a generator, not rewriting the model.", 12, "left", "#444444")
    return d


# ---------------------------------------------------------------- 09
@reg
def d09():
    d = D("09-provenance-model", 1400, 720, "Provenance, mapping metadata and time on every assertion")
    d.box("s", 60, 300, 260, 70, "<b>metformin</b><br>CHEBI:6801", "l2")
    d.box("o", 1080, 300, 260, 70, "<b>type 2 diabetes mellitus</b><br>MONDO:0005148", "l2")
    d.box("a", 520, 290, 360, 90, "<b>Assertion</b> A-000123<br>predicate: biolink:treats", "nv", 13)
    d.edge("s", "a", "subject", exit="r", entry="l")
    d.edge("a", "o", "object", exit="r", entry="l")
    boxes = [
        ("p1", 60, 80, "<b>PROV-O</b><br>wasDerivedFrom: source dataset vX<br>wasGeneratedBy: load run #482<br>wasAttributedTo: pipeline / curator", "l4"),
        ("p2", 540, 80, "<b>Biolink edge metadata</b><br>knowledge_level: knowledge_assertion<br>agent_type: manual_agent<br>publications: [PMID …]", "l2"),
        ("p3", 1020, 80, "<b>Licence</b><br>source licence id<br>redistribution allowed? yes / no<br>attribution text", "y"),
        ("p4", 60, 500, "<b>Bitemporal time</b><br>valid_from / valid_to (real world)<br>recorded_at / superseded_at (system)", "l1"),
        ("p5", 540, 500, "<b>SSSOM (for mappings)</b><br>mapping_justification (semapv:…)<br>confidence · author_id · reviewer_id", "l4"),
        ("p6", 1020, 500, "<b>Quality</b><br>confidence 0–1 · evidence count<br>status: candidate / approved / deprecated", "n"),
    ]
    for i, x, y, t, k in boxes:
        d.box(i, x, y, 320, 120, t, k, 12, extra="align=left;spacingLeft=10;")
    d.edge("a", "p1", dashed=True, exit=(0.1, 0), entry="b")
    d.edge("a", "p2", dashed=True, exit="t", entry="b")
    d.edge("a", "p3", dashed=True, exit=(0.9, 0), entry="b")
    d.edge("a", "p4", dashed=True, exit=(0.1, 1), entry="t")
    d.edge("a", "p5", dashed=True, exit="b", entry="t")
    d.edge("a", "p6", dashed=True, exit=(0.9, 1), entry="t")
    d.text(60, 660, 1280, 40, "In a property graph these are edge properties; in RDF they become RDF-star annotations, named graphs or PROV-O resources on export.", 12, "left", "#444444")
    return d


# ---------------------------------------------------------------- 10
@reg
def d10():
    d = D("10-llm-extraction-anchored", 1500, 640, "LLM-assisted extraction, anchored to curated terminology")
    steps = [
        ("t", "Text sources<br>papers · guidelines · (de-identified) notes", "n"),
        ("ch", "Chunk &amp; detect language", "w"),
        ("ner", "Entity &amp; relation extraction<br>LLM (self-hosted) · scispaCy · MedCAT", "l5"),
        ("el", "Entity linking<br>to ontology IDs (OLS/OAK, terminology server)", "l1"),
        ("tr", "Typed triple candidate<br>+ evidence span + model id", "y"),
    ]
    for k, (i, t, kind) in enumerate(steps):
        d.box(i, 30 + k * 295, 100, 255, 90, t, kind, 12)
        if k:
            d.edge(steps[k - 1][0], i, exit="r", entry="l")
    d.box("cand", 1210, 260, 255, 90, "<b>Candidate graph</b><br>(separate tier)", "y", 12)
    d.box("chk", 900, 260, 255, 90, "<b>Automatic checks</b><br>domain/range (Biolink) · SHACL · duplicates · contradictions", "l4", 11)
    d.box("rev", 590, 260, 255, 90, "<b>Expert review</b><br>sampled or full, four-eyes", "y", 12)
    d.box("cur", 280, 260, 255, 90, "<b>Curated graph</b><br>approved edges with provenance", "l2", 12)
    d.edge("tr", "cand", exit="b", entry="t")
    d.edge("cand", "chk", exit="l", entry="r")
    d.edge("chk", "rev", "pass", exit="l", entry="r")
    d.edge("rev", "cur", "approve", exit="l", entry="r")
    d.box("fb", 590, 420, 255, 80, "Rejections become prompt examples and the evaluation set for the extractor", "n", 11)
    d.edge("rev", "fb", "reject", exit="b", entry="t", dashed=True, color="#B85450")
    d.box("rule", 30, 540, 1440, 60, "<b>Rule:</b> an extracted entity that cannot be linked to a curated concept never enters the curated graph; it becomes a terminology candidate instead.", "n", 12)
    return d


@reg
def d11():
    d = D("11-tool-landscape", 1600, 980, "Tool landscape mapped to pipeline stages (open source unless noted)")
    stages = ["Ingest &amp; extract", "Discover &amp; map", "Model &amp; schema", "Build &amp; validate", "Store &amp; analyse", "Serve &amp; RAG"]
    fams = [
        ("NVIDIA", "g", ["NeMo Retriever Library (doc extraction) · txt2kg demo (triples)", "<b>Auto Ontology</b>: catalog harvest, value sampling, join inference, LLM terms, certify", "Auto Ontology semantic layer (concepts, mappings, metrics) · Apache Ossie YAML", "NeMo Curator (corpus cleaning)", "cuGraph (GPU analytics) · BioNeMo (molecular models)", "NIM (self-hosted inference) · Auto Ontology MCP / text-to-SQL · RAG blueprint (deprecated)"]),
        ("LLM KG builders", "l5", ["MS GraphRAG · Neo4j LLM Graph Builder · LlamaIndex · LangChain · KGGen", "LLM matchers (Magneto, ReMatch)", "OntoGPT / SPIRES (schema-driven)", "—", "—", "GraphRAG · KG-RAG patterns"]),
        ("Open semantic tooling", "l1", ["Koza (ingest to KGX)", "SSSOM + sssom-py", "LinkML · Biolink Model · ODK · ROBOT · OAK", "KGX · SHACL / ShEx · ELK / HermiT", "RDF stores · property graphs (GQL / Cypher)", "SPARQL · Ontop (virtual KG)"]),
        ("Schema discovery &amp; mapping", "l4", ["WhiteRabbit (profiling)", "Valentine · Sherlock / Sato · Usagi · BERTMap / DeepOnto · LogMap", "Rabbit-in-a-Hat (ETL design)", "RML / YARRRML · Morph-KGC", "—", "—"]),
        ("Terminology &amp; clinical", "l3", ["HAPI FHIR · MedCAT / scispaCy", "Terminology server lookups (fingerprinting)", "FHIR profiles · OMOP CDM", "Snowstorm · Ontoserver (commercial)", "OMOP / FHIR stores · Athena vocabularies", "FHIR terminology operations"]),
    ]
    cw, x0, rh, y0 = 215, 250, 150, 120
    for j, s_ in enumerate(stages):
        d.box(f"h{j}", x0 + j * (cw + 10), 70, cw, 40, f"<b>{s_}</b>", "nv", 12)
    for i, (name, kind, cells) in enumerate(fams):
        y = y0 + i * (rh + 10)
        d.box(f"f{i}", 30, y, 210, rh, f"<b>{name}</b>", kind, 13)
        for j, c in enumerate(cells):
            d.box(f"c{i}{j}", x0 + j * (cw + 10), y, cw, rh, c, "w" if c != "—" else "n", 11)
    d.text(30, y0 + 5 * (rh + 10) + 5, 1540, 40, "NVIDIA (incl. Auto Ontology for relational schema discovery) and LLM builders accelerate extraction, discovery, inference and analytics; none is code-system aware. Open semantic tooling and terminology services provide the schema, mappings and validation that healthcare requires.", 12, "left", "#555555")
    return d


# ---------------------------------------------------------------- 12
@reg
def d12():
    d = D("12-kg-rag-serving", 1500, 720, "Grounded question answering (KG-RAG) with citations and guardrails")
    seq = [
        ("q", "User question", "n"),
        ("g", "Guard<br>intent · scope · PII check", "l4"),
        ("l", "Concept linking<br>to terminology IDs", "l1"),
        ("r", "Subgraph retrieval<br>templated Cypher/SPARQL + vector index on labels", "l2"),
        ("c", "Context assembly<br>facts with edge IDs &amp; sources", "w"),
        ("m", "LLM (self-hosted)<br>answer must cite edge IDs", "l5"),
        ("v", "Citation verifier<br>every claim → existing edge", "l4"),
    ]
    for k, (i, t, kind) in enumerate(seq):
        d.box(i, 30 + k * 210, 90, 185, 90, t, kind, 12)
        if k:
            d.edge(seq[k - 1][0], i, exit="r", entry="l")
    d.box("ans", 1335, 250, 140, 80, "<b>Answer + citations</b>", "l2", 12)
    d.edge("v", "ans", "pass", exit=(0.8, 1), entry=(0.6, 0))
    d.box("ref", 1010, 250, 220, 80, "Refuse or ask to rephrase<br>if unsupported", "y", 12)
    d.edge("v", "ref", "fail", exit=(0.1, 1), entry="r", dashed=True, color="#B85450")
    d.box("aud", 30, 370, 1440, 50, "<b>Audit log</b>: every step records question · retrieved edge IDs · model id · answer", "n", 12)
    d.group("GR", 30, 450, 1440, 240, "Guardrails", "y")
    gr = ["No free text-to-query on patient data: only whitelisted query templates", "Patient-level data only as k-anonymous aggregates (k ≥ threshold)", "Model hosted inside the data boundary (no patient data to external APIs)", "Clinical recommendations are out of scope unless the product is certified (MDR / AI Act)"]
    for k, t in enumerate(gr):
        d.box(f"gr{k}", 50 + k * 355, 495, 335, 160, t, "w", 12)
    return d

# ---------------------------------------------------------------- 13
@reg
def d13():
    d = D("13-federation-ehds", 1400, 800, "Federated secondary use (EHDS-ready)")
    d.box("hdab", 480, 70, 440, 90, "<b>Health Data Access Body</b><br>permits · secure processing environment · HealthData@EU", "nv", 12)
    d.box("res", 1030, 75, 330, 80, "Researcher / policy user<br>(holds a data permit)", "n", 12)
    d.edge("res", "hdab", "request", exit="l", entry="r")
    for k, n in enumerate(["Hospital A", "Hospital B", "Hospital C"]):
        x = 40 + k * 450
        d.group(f"H{k}", x, 260, 420, 340, f"{n} (patient data never leaves)", "l3")
        d.box(f"an{k}", x + 20, 300, 380, 80, "Federated analysis node<br>aggregate-only (DataSHIELD / OHDSI-style)", "l4", 12)
        d.box(f"kg{k}", x + 20, 440, 180, 120, "Local KG<br>clinical layer + shared terminology", "w", 12)
        d.cyl(f"db{k}", x + 220, 440, 180, 120, "Clinical sources<br>FHIR / OMOP", "w")
        d.edge(f"db{k}", f"kg{k}", exit="l", entry="r")
        d.edge(f"kg{k}", f"an{k}", exit="t", entry=(0.25, 1))
        d.edge(f"an{k}", "hdab", "aggregates only" if k == 1 else "", exit=(0.88, 0), entry=(0.2 + 0.3 * k, 1))
    d.box("sh", 40, 650, 1320, 90, "<b>Shared artefacts, distributed to every node</b><br>terminology releases · KG schema (LinkML) · licence-checked public knowledge subsets · approved query templates", "l1", 12)
    for k in range(3):
        d.edge("sh", f"H{k}", dashed=True, color="#6C8EBF", exit=(0.17 + 0.33 * k, 0), entry="b")
    return d

# ---------------------------------------------------------------- 14
@reg
def d14():
    d = D("14-deployment-kubernetes", 1500, 880, "Deployment view on Kubernetes (vendor-neutral options)")
    ns = [
        ("ing", 30, 70, 470, 330, "ns: ingestion &amp; discovery", "l3", ["Source connectors (JDBC, FHIR, HL7 v2, files)", "Schema-discovery jobs (CronJob)", "Orchestrator: Airflow / Argo Workflows / NiFi", "ETL / mapping workers (RML, Python, Spark)"]),
        ("ter", 515, 70, 470, 330, "ns: terminology", "l1", ["Terminology server (Snowstorm / HAPI FHIR / Ontoserver)", "Release loader (RF2, ClaML, CSV)", "Licence registry", "Mapping store (SSSOM)"]),
        ("sto", 1000, 70, 470, 330, "ns: storage (StatefulSets)", "n", ["Relational store (bitemporal facts)", "Property graph (Neo4j / Memgraph / …)", "RDF store (Fuseki / GraphDB / QLever / …)", "Object store (releases) · vector index"]),
        ("srv", 30, 430, 470, 300, "ns: serving", "l5", ["API gateway + OIDC", "Query APIs (GQL/Cypher, SPARQL, FHIR)", "KG-RAG service", "Aggregate / federated export"]),
        ("ai", 515, 430, 470, 300, "ns: AI (GPU node pool)", "g", ["LLM inference (NIM / vLLM / TGI)", "Embedding service", "GPU graph analytics (cuGraph) · GNN training", "Evaluation harness"]),
        ("gov", 1000, 430, 470, 300, "ns: governance &amp; ops", "l4", ["Review / approval UI", "Catalogue (DCAT) &amp; lineage", "Audit log · metrics · tracing", "Secrets (external vault)"]),
    ]
    for i, x, y, w, h, t, k, items in ns:
        d.group(i, x, y, w, h, t, k, 13, dashed=False)
        for j, it in enumerate(items):
            d.box(f"{i}{j}", x + 20, y + 45 + j * 62, w - 40, 50, it, "w", 12)
    d.box("ci", 30, 760, 1440, 90, "<b>Delivery:</b> container images built in CI · Helm charts / Kustomize overlays per environment · GitOps (Argo CD / Flux) · NetworkPolicies isolate patient-data namespaces · no patient data leaves the cluster", "n", 12)
    d.edge("ing", "ter", exit="r", entry="l")
    d.edge("ter", "sto", exit="r", entry="l")
    d.edge("srv", "ai", exit="r", entry="l", both=True)
    d.edge("sto", "srv", exit=(0.2, 1), entry=(0.8, 0))
    return d


# ---------------------------------------------------------------- 15
@reg
def d15():
    d = D("15-governance-lifecycle", 1400, 520, "Lifecycle of schema elements, mappings and extracted facts")
    st = [("dis", "Discovered"), ("pro", "Proposed<br>(scored)"), ("val", "Auto-validated"), ("rev", "Under review<br>(four-eyes)"), ("app", "Approved"), ("rel", "Released<br>(versioned, immutable)"), ("dep", "Deprecated /<br>superseded")]
    for k, (i, t) in enumerate(st):
        kind = "y" if k < 4 else ("l2" if k < 6 else "n")
        d.box(i, 30 + k * 195, 140, 170, 80, f"<b>{t}</b>", kind, 13, shape="rounded=1;arcSize=40")
        if k:
            d.edge(st[k - 1][0], i, exit="r", entry="l")
    d.box("rej", 615, 330, 170, 80, "<b>Rejected</b><br>→ feedback", "l5", 13, shape="rounded=1;arcSize=40")
    d.edge("rev", "rej", "reject", exit="b", entry="t", color="#B85450")
    d.edge("val", "pro", "fail", exit=(0.5, 0), entry=(0.5, 0), dashed=True, color="#B85450")
    d.edge("rej", "pro", "re-propose", exit="l", entry="b", dashed=True)
    d.text(30, 450, 1340, 50, "A correction never edits a released version: it creates a new version and marks the old one superseded, so earlier analyses stay reproducible.", 12, "left", "#444444")
    return d


# ---------------------------------------------------------------- 16
@reg
def d16():
    d = D("16-maturity-roadmap", 1500, 620, "Maturity roadmap")
    ph = [
        ("0 · Inventory", "Source catalogue · licence inventory · terminology versions in use", "Catalogue complete; licences known"),
        ("1 · Terminology spine", "Versioned code systems · hierarchies · crosswalks (SSSOM)", "≥ 95 % of coded values resolve to a concept"),
        ("2 · Clinical projection", "Automated schema discovery · mapping specs · pseudonymised patient graph · lineage", "Releases pass shapes; lineage end-to-end"),
        ("3 · Knowledge enrichment", "Licence-checked public KG subsets · LLM candidate extraction with review", "Measured precision on review samples"),
        ("4 · AI &amp; federation", "KG-RAG with citations · embeddings / GNN · aggregate federated export", "Citation coverage 100 %; EHDS-ready export"),
    ]
    kinds = ["n", "l1", "l3", "l2", "l5"]
    for k, (a, b, c) in enumerate(ph):
        x = 30 + k * 292
        d.box(f"p{k}", x, 90, 270, 70, f"<b>{a}</b>", kinds[k], 14, shape="shape=step;perimeter=stepPerimeter;fixedSize=1;size=20")
        d.box(f"b{k}", x, 180, 270, 170, b, "w", 12)
        d.box(f"c{k}", x, 370, 270, 120, f"<b>Exit criterion</b><br>{c}", "y", 12)
    d.text(30, 520, 1440, 60, "Each phase delivers value on its own; later phases depend on the terminology spine, never the other way round.", 12, "left", "#444444")
    return d


if __name__ == "__main__":
    import sys
    only = set(sys.argv[1:])
    for f in ALL:
        dd = f()
        if not only or dd.name[:2] in only:
            dd.save()
            print(dd.name)
