---
title: "Healthcare Knowledge Graphs"
subtitle: "A vendor-neutral reference: evidence, open standards, schemas, automated schema discovery and tooling"
author: "Reference architecture study"
date: "2026"
lang: en-GB
---

# About this document

**Purpose.** This is a reference for architects, data engineers, clinical informaticians and decision-makers who plan to build a knowledge graph (KG) over healthcare data. It is **product-neutral**: it does not describe any one platform. It collects the published evidence, the open standards, the work already done by public projects, the available tooling (including NVIDIA's and comparable LLM-based tools), and turns them into a recommended structure for a healthcare KG with **automated schema discovery**.

**How to read it.**

| If you want to know… | Read |
|---|---|
| Why healthcare KGs are worth building, and what is proven | Chapters 3, 4 and 5 |
| Which standards to build on, and how to structure the graph | Chapters 6 and 7 |
| How to build it, including automated schema discovery and LLM extraction | Chapters 8, 9 and 10 |
| Which tools exist (NVIDIA and others) and how to choose | Chapter 11 |
| How to serve, regulate, deploy and govern it | Chapters 12 to 15 |
| Where to start, what is open, and the sources | Chapters 16 to 19 |

**Evidence convention.**

- ✔ means the figure or claim was checked against the primary source (paper abstract, official page or repository README) while this document was written.
- *(unverified)* marks secondary knowledge that must be re-checked before it is quoted externally.
- Public KGs and tools change quickly. Every size is given with its year, and product statements describe the state at the time of writing.

**Data convention.** All examples use **synthetic** patients and **public identifiers** of well-known concepts (for example type 2 diabetes mellitus: ICD-10 E11.9, SNOMED CT 44054006, MONDO:0005148). No real patient data appears in this document. No licensed terminology content is reproduced beyond single public codes.

**Diagrams.** Every diagram is a draw.io PNG with the editable diagram embedded. Open the PNG (or the `.drawio` file next to it) in draw.io / diagrams.net to edit it; the picture in this Word document can be replaced with the re-exported PNG.

# Executive summary

1. **Healthcare KGs are a proven pattern, not an experiment.** Large public graphs exist and are maintained: SPOKE (27 M nodes, 53 M edges, 41 databases ✔), RTX-KG2 (70 knowledge sources, Biolink model ✔), the Clinical Knowledge Graph (~20 M nodes, 220 M relationships ✔), Monarch, Hetionet and PrimeKG (now superseded by OptimusKG ✔).
2. **The strongest evidence is in drug repurposing and grounded question answering.** TxGNN, trained on a medical KG, improves indication prediction by 49.2 % and contraindication prediction by 35.1 % over eight methods for 17,080 diseases ✔. KG-RAG on SPOKE needs over 50 % fewer tokens and improves Llama-2 by up to 71 % on a biomedical multiple-choice set ✔. Prospective clinical-outcome evidence is still sparse.
3. **Terminology is the spine.** Every successful healthcare KG anchors its nodes to curated, versioned code systems (SNOMED CT, ICD, LOINC, ATC, HPO, Mondo). LLM-generated graphs work in medicine only when their entities are anchored to such vocabularies.
4. **Open standards cover almost every layer.** RDF/OWL/SPARQL and ISO GQL for the graph; Biolink for biomedical semantics; FHIR, OMOP and openEHR for clinical data; SSSOM for mappings; PROV-O for provenance; SHACL/ShEx for validation; LinkML for schema-as-code; DCAT for catalogues. A new KG should **compose these, not invent a model**.
5. **Automated schema discovery is feasible and should be standard.** Profiling, semantic-type detection, code-system fingerprinting and matching (classical, embedding-based and LLM-based) can propose most of the source-to-model mapping. Humans approve; nothing becomes "truth" without review.
6. **LLM and GPU tooling (NVIDIA including Auto Ontology, Microsoft, Neo4j, LlamaIndex, OntoGPT and others) are accelerators, not the foundation.** NVIDIA Auto Ontology is the most useful of them for automated schema discovery over relational sources, but it has no clinical code-system awareness. They are best used as candidate generators feeding a review queue, and for retrieval at serving time. In healthcare, the curated, coded and versioned layer stays the source of truth.
7. **Europe changes the deployment model.** The European Health Data Space (Regulation (EU) 2025/327, in force since 26 March 2025 ✔; secondary-use rules will only start to apply in March 2029 ✔) favours federated, aggregate-only patterns. A KG that drives clinical decisions is likely a medical device under the MDR and high-risk under the AI Act.
8. **Recommended structure.** Five layers (terminology, biomedical knowledge, clinical, metadata/provenance, serving), one LinkML schema generating all artefacts, SSSOM mappings, PROV-O provenance, bitemporal time, a hybrid RDF + property-graph storage, and a staged roadmap whose first deliverable is the terminology spine.

# Why healthcare knowledge graphs

Healthcare data is unusually **code-heavy, multi-standard and multi-scale**. One hospital stay is described by diagnosis codes, procedure codes, laboratory codes, medication codes and free text. Research questions range from molecules (genes, proteins, drugs) to patients and whole populations.

A knowledge graph connects these naturally, for four reasons:

1. **Meaning lives in relationships.** "is-a", "has finding site", "treats", "contraindicated with", "maps to". Terminologies such as SNOMED CT are already graphs (description-logic hierarchies), and so are code crosswalks.
2. **Integration across sources.** A KG gives every concept one identity and records where each assertion came from, independent of the source schema.
3. **Explainability.** A path through the graph (patient → diagnosis → disease → drug target) is an auditable argument, unlike an embedding or a language-model answer.
4. **AI grounding.** Since 2023, KGs are the leading technique for grounding large language models (LLMs) in verified medical knowledge (chapter 5).

## Five families of healthcare KGs

![Five families of healthcare knowledge graphs](diagrams/01-kg-families.drawio.png){width=16.5cm}

| Family | Represents | Typical users |
|---|---|---|
| 1. Terminology and ontology graphs | Code systems with hierarchies, definitions and cross-maps | Coding, interoperability, every other layer |
| 2. Biomedical and research graphs | Genes, proteins, pathways, drugs, diseases, phenotypes, literature | Drug discovery, repurposing, rare disease |
| 3. Clinical and patient-level graphs | Patients, encounters, diagnoses, procedures, observations, medications over time | Cohorts, patient similarity, quality, research |
| 4. Enterprise and operational graphs | Metadata, master data, identity, lineage | Data platforms, governance, audit |
| 5. LLM-era graphs | Entity graphs extracted from text, community summaries, retrieval subgraphs | Question answering, search, assistants |

Mature programmes combine families 1, 2 and 3 and add 5 on top. Family 4 is where many enterprise data platforms start.

# Work done so far: the landscape

## Terminology and ontology resources

| Resource | What it is | Notes |
|---|---|---|
| **SNOMED CT** | Clinical terminology defined in description logic (EL++). IS-A hierarchy plus attribute relationships. Distributed as RF2 and as an OWL refset; queried with ECL. | Licence via member country or affiliate. 55 member countries ✔ (Germany is a member ✔). |
| **UMLS Metathesaurus** | NLM's cross-vocabulary layer: concept unique identifiers (CUIs) across 100+ vocabularies plus a semantic network | Free but licensed; some sources restricted; US-centric |
| **OBO Foundry** (GO, ChEBI, UBERON, HPO, Mondo …) | Open OWL ontologies with shared principles and persistent identifiers | Mondo merges disease ontologies (OMIM, Orphanet, DOID, NCIt); HPO is the phenotype vocabulary for rare disease |
| **ICD-11** | Foundation Component is an ontology-like semantic network; MMS and other linearisations are derived from it | Many countries still bill with national ICD-10 modifications |
| **OMOP standardised vocabularies** (Athena) | `concept`, `concept_relationship`, `concept_ancestor`: a graph stored relationally | De facto crosswalk for observational research (OHDSI) |
| **LOINC, ATC, RxNorm, UCUM** | Laboratory/observation codes, drug classification, US clinical drugs, units | Licences differ: check per country and use |

## Public biomedical and research KGs

| KG | Scope and purpose | Size (year) | Model / licence |
|---|---|---|---|
| **Hetionet** | Drug repurposing (Project Rephetio) | 47,031 nodes (11 types), 2,250,197 edges (24 types), 29 sources (2017) ✔ | Neo4j/JSON; CC0, upstream terms apply |
| **SPOKE** (UCSF) | Broad precision-medicine KG; used by KG-RAG | 27 M nodes (21 types), 53 M edges (55 types), 41 databases, 11 ontologies (2023) ✔ | Neo4j; mixed *(unverified)* |
| **PrimeKG** (Harvard, Zitnik lab) | Disease-centric precision medicine with guideline text | 17,080 diseases, 4,050,249 relationships, 20 resources, ten biological scales (2023) ✔ | CSV; MIT code ✔; **superseded by OptimusKG** ✔ |
| **RTX-KG2** (NCATS Translator) | ETL of 70 knowledge sources into a Biolink graph with provenance; served by API ✔ (2022) | Millions *(unverified)* | Biolink; TSV/Neo4j/API; mixed (includes UMLS) |
| **Clinical Knowledge Graph** | Clinical proteomics interpretation | ~20 M nodes, 220 M relationships (2022) ✔ | Neo4j; open-source code |
| **DRKG** | Drug repurposing incl. COVID-19, for embeddings | ~97 k entities, ~5.9 M triples *(unverified)* | Triples; Apache-2.0 repository ✔ |
| **Monarch KG** | Gene–phenotype–disease across species; backs Exomiser | *(unverified)*; Monarch 2024 paper ✔ | Biolink, KGX, Neo4j; open |
| **SemMedDB** | NLP-extracted predications from PubMed (SemRep) | > 100 M predications *(unverified)* | Relational; UMLS licence |
| **Wikidata (medical subset)** | Crowd- and bot-curated open graph | Very large; uneven quality | CC0 |

## Programmes and consortia

| Programme | What it contributed |
|---|---|
| **NCATS Biomedical Data Translator** (US) ✔ | Federated reasoning across many knowledge providers that all speak the **Biolink Model** and the TRAPI API; produced RTX-KG2, KGX and much of the Biolink tooling |
| **Monarch Initiative** | Cross-species phenotype integration, HPO, Mondo, KGX/Koza pipelines, Exomiser |
| **OBO Foundry / OBO Academy** | Ontology design principles, ODK and ROBOT tooling, community curation practice |
| **OHDSI and EHDEN** | OMOP CDM, Athena vocabularies, ATLAS, WhiteRabbit/Rabbit-in-a-Hat/Usagi, federated network studies; EHDEN mapped data partners across Europe to OMOP |
| **KG-Hub** | Template and practice for building reproducible KGs with KGX, Koza and LinkML; Bioinformatics 2023 paper ✔ |
| **Open Targets** | Target–disease association platform for drug discovery; NAR 2025 ✔ |
| **Every Cure (MATRIX)** | Open drug-repurposing pipeline, actively released (Dec 2026) ✔; scope details *(unverified)* |
| **Medical Informatics Initiative** (Germany) | Core dataset as FHIR profiles, Data Integration Centres, the national research portal (FDPG) |
| **European Health Data Space** | Legal frame for primary and secondary use across the EU; HealthData@EU infrastructure |

## Published reviews worth reading

| Review | Why read it |
|---|---|
| Hogan et al., "Knowledge Graphs", *ACM Computing Surveys* 2021 | General definitions, quality dimensions, construction methods |
| "Constructing knowledge graphs and their biomedical applications", *Comput Struct Biotechnol J* 2020 ✔ | Construction methods and biomedical applications |
| "A review of biomedical datasets relating to drug discovery: a knowledge graph perspective", *Brief Bioinform* 2022 ✔ | Which public datasets feed biomedical KGs |
| "Healthcare knowledge graph construction: a systematic review of the state-of-the-art, open issues, and opportunities", *J Big Data* 2023 ✔ | Clinical KG construction specifically |
| "Scoping review of knowledge graph applications in biomedical and healthcare sciences", *Wellcome Open Research* 2025 ✔ | Breadth of applications |
| Review of biomedical KG and LLM integration strategies for clinical applications, *J Biomed Inform* 2026 ✔ | KG + LLM patterns |
| "Biolink Model: a universal schema for knowledge graphs in clinical, biomedical, and translational science", *Clin Transl Sci* 2022 ✔ | The shared schema |
| "Progress toward a universal biomedical data translator", *Clin Transl Sci* 2022 ✔ | Federated reasoning at scale |
| "KG-Hub: building and exchanging biological knowledge graphs", *Bioinformatics* 2023 ✔ | Reproducible KG engineering practice |
| "Open Targets Platform", *Nucleic Acids Research* 2025 ✔ | Target–disease evidence integration |
| "Advancing real-world evidence through a federated health data network (EHDEN)", *JMIR* 2025 ✔ | Federated OMOP network in Europe |

# Evidence by use case

| Use case | Evidence | Maturity |
|---|---|---|
| **Drug repurposing** | Project Rephetio on Hetionet (eLife 2017). **TxGNN** (Nature Medicine 2024): GNN over a medical KG ranks indications and contraindications for 17,080 diseases; +49.2 % indications, +35.1 % contraindications vs eight methods, zero-shot ✔; many new predictions match existing off-label prescribing; multi-hop rationales for expert review ✔. DRKG and network-medicine screens for COVID-19. | Strongest evidence base |
| **Rare-disease diagnosis** | Monarch + HPO + Exomiser rank variants by cross-species phenotype similarity; GA4GH Phenopackets standardise the case input | In clinical genomics use |
| **Clinical QA and decision support** | KG-RAG on SPOKE: > 50 % fewer tokens, up to 71 % improvement for Llama-2 on biomedical MCQ ✔. MedGraphRAG: triple graph linking documents → literature → vocabularies; better than state of the art on 9 medical QA and 2 fact-checking benchmarks ✔. | Benchmarks only; prospective clinical evidence is sparse |
| **Knowledge from EHR data** | Rotmensch et al. 2017: disease–symptom graph learned from 273,174 de-identified records; noisy-OR precision 0.85 at recall 0.6 ✔ | Research |
| **Pharmacovigilance** | Decagon polypharmacy side-effect prediction (2018); OMOP safety studies | Research to early use |
| **Cohort discovery and trial matching** | OHDSI ATLAS over OMOP vocabularies; national feasibility portals; LLM + KG trial matching emerging *(details unverified)* | Production (cohorts); research (LLM matching) |
| **Coding, documentation and data quality** | Entity linking to SNOMED/ICD (MedCAT and commercial services), code validation against versions, plausibility rules | High practical value, little published |
| **Integration, lineage and governance** | CKG integrates sources with provenance; DCAT/FAIR catalogues; lineage graphs for audit and data-use agreements | Production in data platforms |

**Reading of the evidence.** The KG itself is rarely the end product. The value comes from three properties: a shared identity for concepts, explicit provenance, and paths that can be explained. Every successful case above relies on curated vocabularies.

# Open standards by layer

A healthcare KG should be **composed from open standards**. The table lists them by layer; chapter 7 shows how they fit together.

![Open standards by layer](diagrams/05-standards-map.drawio.png){width=16.5cm}

| Layer | Standard | Role | Status / licence |
|---|---|---|---|
| Graph model | **RDF 1.1 / RDF 1.2, OWL 2, SPARQL 1.1 / 1.2** (W3C) | Global IRIs, formal semantics, reasoning, federation | RDF 1.1 / SPARQL 1.1 / OWL 2 are Recommendations. RDF 1.2 is a Candidate Recommendation draft ✔ and SPARQL 1.2 a Working Draft ✔ (Dec 2026); RDF 1.2 adds triple terms (statements about statements) |
| | **Labelled property graph**, **ISO/IEC 39075:2024 GQL**, openCypher | Properties on edges, fast traversal, developer ergonomics | ISO/IEC 39075:2024 GQL is officially published ✔; the first ISO graph query language |
| Biomedical schema | **Biolink Model** | Shared classes (`biolink:Disease`) and predicates (`biolink:treats`) with qualifiers and knowledge-level/agent-type provenance | Apache-2.0; release v4.6.0 (Dec 2026) ✔; used by Translator and Monarch ✔ |
| | **KGX** | Biolink-compliant node/edge exchange format (TSV, JSON Lines) and tools | BSD-style licence; v2.8.0 (Oct 2026) ✔ |
| Ontologies | **OBO Foundry** ontologies (GO, ChEBI, UBERON, HPO, Mondo, …) | Open reference ontologies with persistent IDs | Mostly CC BY / CC0 |
| Clinical exchange | **HL7 FHIR R4 / R5**, **FHIR RDF + ShEx**, HL7 v2, IHE profiles | Modern source of clinical facts; RDF serialisation for semantic use | R5 (5.0.0) is the current published version ✔; R4 (4.0.1) is the deployed base; R6 is in ballot, not yet published ✔ |
| Clinical analytics | **OMOP CDM v5.4** (v5.5.0 tagged Oct 2026 ✔) + Athena vocabularies | Standard concepts, source-to-standard mapping, federated studies | Open; vocabularies have per-source licences |
| Clinical modelling | **openEHR** archetypes, templates, AQL | Persistent, clinician-modelled data structures | Open specifications |
| Trials | **CDISC** SDTM, ODM | Clinical-trial data | CDISC terms of use |
| Genomics / rare disease | **GA4GH Phenopackets** (ISO 4454:2022 *(unverified)*) | Case phenotypes (HPO) + variants | Open; Nature Biotechnology 2022 paper ✔ |
| Terminologies | SNOMED CT (RF2, OWL, ECL), ICD-10 national modifications, ICD-11, LOINC, UCUM, ATC, RxNorm, HPO, Mondo, Orphanet | Concept backbone | Licences differ; SNOMED CT requires membership/affiliate licence |
| Terminology services | **FHIR CodeSystem / ValueSet / ConceptMap** and the `$lookup`, `$expand`, `$translate`, `$subsumes` operations | Standard API for terminology | Open spec |
| Identifiers | **Bioregistry** (prefixes, CURIEs), identifiers.org, W3ID | Global, resolvable identifiers | Bioregistry: MIT, v0.16.0 ✔ |
| Ontology lookup | **EBI OLS4**, BioPortal | Search and API across ontologies | OLS4 serves 296 ontologies ✔ |
| Mappings | **SSSOM** | Mapping metadata: predicate (exactMatch, broadMatch …), justification, confidence, author, tool | Spec v1.0.0 (Nov 2026), BSD-3 ✔; Database 2022 paper ✔ |
| Provenance | **W3C PROV-O**, nanopublications | Who asserted what, from which source, when, by which activity | W3C Recommendation |
| Validation | **SHACL**, **ShEx** | Shape constraints on graph data | SHACL: W3C Recommendation 2017 ✔ (SHACL 1.2 draft exists); ShEx: community spec |
| Schema as code | **LinkML** | One YAML schema → OWL, SHACL, ShEx, JSON Schema, SQL DDL, Pydantic, docs | Apache-2.0, v1.12.2 (Dec 2026) ✔ |
| Catalogue / FAIR | **DCAT 3**, FAIR principles, Croissant (ML datasets) | Dataset discovery, licence and distribution metadata | DCAT 3: W3C Recommendation, 22 Aug 2024 ✔; Croissant v1.1.1, Apache-2.0 ✔ |
| Semantic-model exchange | **Apache Ossie** (YAML exchange format for semantic models / semantic layers) | Portable concepts, mappings, joins and metrics between BI, semantic-layer and ontology tools (e.g. NVIDIA Auto Ontology) | Apache project with converters ✔; maturity *(unverified)* |
| Mapping languages | **R2RML**, **RML / YARRRML** | Declarative row/document → triple mappings; drive materialisation or virtual KGs | R2RML: W3C Recommendation; RML: community spec ✔; Morph-KGC Apache-2.0 ✔ |

**Rules that cut across all layers.**

1. Identifiers are global IRIs or CURIEs from a prefix registry.
2. Every mapping has a predicate, a confidence and a justification (SSSOM).
3. Every assertion has a source, a version, a licence and time (PROV-O + bitemporal).
4. Shapes (SHACL/ShEx) validate every release before it is published.

# How to structure the graph

## Reference architecture: five layers

![Reference architecture of a healthcare knowledge graph](diagrams/02-reference-architecture.drawio.png){width=16.5cm}

| Layer | Content | Source of truth | Change rate |
|---|---|---|---|
| **L1 Terminology** | Code systems, versions, concepts, hierarchies, value sets, crosswalks | Official releases (national bodies, SNOMED International, Regenstrief, WHO, OBO) | Release cycles (half-yearly / yearly) |
| **L2 Biomedical knowledge** | Diseases, phenotypes, drugs, genes, pathways, evidence | Licence-checked subsets of public KGs (Monarch, OptimusKG/PrimeKG, Open Targets …) | Versioned imports |
| **L3 Clinical** | Pseudonymised patients, encounters and coded events over time | FHIR / OMOP / openEHR stores | Continuous |
| **L4 Metadata and provenance** | Sources, datasets, mappings, lineage, licences, consent, quality | Generated by the pipeline | Every load |
| **L5 Serving and AI** | APIs, KG-RAG, embeddings, graph ML, cohort and feasibility services | Derived | On demand |

The rule that makes this work is: **every L2 and L3 node anchors to an L1 concept.** Terminology is the spine.

## The terminology spine

![The terminology spine: one condition seen through several code systems](diagrams/03-terminology-spine-example.drawio.png){width=16.5cm}

The diagram follows a single synthetic patient (PSN-7F3A) with a type 2 diabetes diagnosis coded in a national ICD-10 modification (E11.9), a laboratory result (LOINC 4548-4, HbA1c) and a medication (ATC A10BA02, metformin). Each source code resolves to a concept in an immutable code-system version. Crosswalks link it to SNOMED CT (44054006) and to the open disease ontology (MONDO:0005148), which in turn connects to biomedical knowledge (CHEBI:6801 metformin, HP:0003074 hyperglycaemia). Clinical facts never link directly to biomedical knowledge; they always go through the spine.

**Design rules for the spine.**

- One node per (code system, version, code). Versions are immutable; corrections create a new version.
- A version-independent "concept identity" node links all versions of the same code, with history relations (replaced-by, retired).
- Hierarchies are stored as edges and **materialised as a transitive closure** for fast subsumption queries (the OMOP `concept_ancestor` pattern).
- Value sets are versioned and may be intensional (ECL, filters) or extensional (enumerated).
- Crosswalks are mappings with SSSOM metadata, never bare equivalences.

## The core meta-model

![Core meta-model (schema) of a healthcare knowledge graph](diagrams/04-core-meta-model.drawio.png){width=16.5cm}

| Element | Key properties | Aligned with |
|---|---|---|
| `CodeSystemVersion` | system URI, version, release date, licence, checksum | FHIR CodeSystem, DCAT Distribution |
| `Concept` | system, code, display (per language), status, definition | FHIR Coding, OMOP concept, SKOS Concept |
| `ValueSet` | URL, version, compose (intensional) / expansion | FHIR ValueSet |
| `Mapping` | subject, predicate, object, confidence, justification, author, tool, date | SSSOM, FHIR ConceptMap |
| `Patient` (pseudonym) | pseudonym, sex, year of birth band | FHIR Patient (minimal), OMOP person |
| `Encounter` | period, type, organisational unit | FHIR Encounter, OMOP visit_occurrence |
| Clinical events | Condition, Procedure, Observation (value + UCUM unit), Medication use, Specimen/Imaging, each time-stamped and `CODED_AS` a Concept | FHIR resources, OMOP domain tables |
| L2 classes | Disease, PhenotypicFeature, Drug/ChemicalEntity, Gene/Protein, Pathway/BiologicalProcess, Publication | Biolink Model classes |
| `Assertion` | reified edge or edge properties: knowledge level, agent type, evidence | Biolink edge properties, nanopublication |
| Provenance | Source dataset (`prov:wasDerivedFrom`), Activity (`prov:wasGeneratedBy`), Agent (`prov:wasAttributedTo`), licence, valid time, recorded time | PROV-O, DCAT, bitemporal model |

## Aligning to Biolink, FHIR and OMOP at once

Healthcare KGs sit between three communities. The practical answer is **one internal model with declared mappings to all three**, not a choice of one:

| Concern | Biolink | FHIR | OMOP | Recommendation |
|---|---|---|---|---|
| Disease / condition | `biolink:Disease` | `Condition.code` | `condition_occurrence` + standard concept | L2 node `Disease` (Biolink) anchored to concept; L3 event `Condition` (FHIR semantics) coded as concept |
| Drug | `biolink:Drug`, `ChemicalEntity` | `Medication`, `MedicationStatement` | `drug_exposure` (RxNorm/ATC) | ATC or national drug codes in L1; ChEBI/DrugBank IDs in L2 *(licence check)* |
| Lab result | `biolink:ClinicalMeasurement` *(check current class)* | `Observation` with LOINC + UCUM | `measurement` | L3 `Observation` coded with LOINC; unit normalised to UCUM |
| Provenance | knowledge_level, agent_type, primary_knowledge_source | `Provenance` resource | `*_type_concept_id` | PROV-O in L4, mapped to each |

## Schema as code with LinkML

![Schema as code: one model, many generated artefacts](diagrams/08-schema-as-code.drawio.png){width=16.5cm}

Maintaining OWL, SHACL, JSON Schema, SQL DDL, graph constraints and API types by hand guarantees drift. **LinkML** solves this: the schema is written once in YAML (classes, slots, enums bound to value sets, mappings to Biolink/FHIR/OMOP terms) and generators produce every other artefact. Changing the target (another database, RDF, a Spark job) means adding a generator, not rewriting the model.

A minimal, synthetic excerpt:

```yaml
id: https://example.org/hckg
name: hckg
prefixes:
  biolink: https://w3id.org/biolink/vocab/
  sct: http://snomed.info/id/
classes:
  ConditionEvent:
    class_uri: hckg:ConditionEvent
    exact_mappings: [fhir:Condition, omop:condition_occurrence]
    slots: [patient, code, onset, recorded]
slots:
  code:
    range: Concept
    required: true
  onset:
    range: datetime
```

## Provenance, time and mappings

![Provenance model for every assertion](diagrams/09-provenance-model.drawio.png){width=16.5cm}

- **Provenance on every edge**: source dataset and version, activity (pipeline run, model and prompt version for LLM output), agent (curator, pipeline, model), licence, evidence. Stored as edge properties in a property graph; exported as PROV-O (RDF 1.2 triple terms or named graphs).
- **Bitemporal time**: *valid time* (when it was true in the world) and *recorded time* (when the graph learned it). This is what makes "what did we know on date X?" answerable for audit.
- **Mappings are first-class data** with SSSOM metadata. A mapping without a predicate and a confidence is a liability, because downstream users cannot tell `exactMatch` from `broadMatch`.

## RDF or property graph?

| Criterion | RDF / OWL | Labelled property graph | Recommendation |
|---|---|---|---|
| Global identity and federation | Native (IRIs) | Needs conventions | RDF for exchange |
| Formal semantics, reasoning | OWL/RDFS reasoners (ELK for SNOMED) | Application logic | Reason in RDF, materialise results |
| Edge properties (provenance) | RDF 1.2 triple terms / named graphs | Native | Either |
| Developer ergonomics, traversal speed | SPARQL, fewer developers | Cypher/GQL, large ecosystem | Property graph for serving |
| Standards | W3C | ISO GQL (2024) | Both standardised |

**Most serious projects use both**: RDF as the exchange and semantic format (FHIR RDF, PROV-O, SSSOM, Biolink RDF) and a property graph for serving and analytics. The LinkML schema keeps both consistent.

# Construction pipeline

![Construction pipeline](diagrams/06-construction-pipeline.drawio.png){width=16.5cm}

| Step | Practice | Lessons |
|---|---|---|
| **1. Ingest** | ETL from databases, FHIR, HL7 v2 and public KGs (RTX-KG2: 70 sources ✔; SPOKE: 41 ✔); NLP and LLM extraction over text | NLP/LLM output is the noisiest input; keep it in a candidate tier |
| **2. Discover** | Automated schema and semantic-type discovery (chapter 9) | Propose automatically, approve manually |
| **3. Normalise** | Local codes → standard systems; units → UCUM; identifiers → CURIEs; terminology versions resolved | Version every terminology; codes retire and meanings drift |
| **4. Align** | Entity resolution; code mapping (Usagi-style, ontology matchers); SSSOM records | A mapping without predicate and confidence is a liability |
| **5. Assert** | Typed edges with provenance, licence and time | Without provenance a KG cannot support clinical use |
| **6. Validate** | SHACL/ShEx; quality dimensions (accuracy, completeness, consistency, timeliness); expert samples | Link-prediction metrics are not clinical utility |
| **7. Publish** | Versioned release + manifest (KGX, RDF, dumps) | Reproducible rebuilds beat silent incremental drift |
| **8. Serve** | APIs, KG-RAG, analytics, federated export | Serve only what the licence and consent allow |

**Patient identity.** Master patient index / probabilistic matching (IHE PIX/PDQ); in research settings pseudonymisation through a trusted third party. Identity merges must be reversible and audited.

**Learning and inference.** Reasoners (ELK for SNOMED CT's EL++ profile, HermiT for full OWL DL), embeddings (TransE, node2vec, DGL-KE), graph neural networks (R-GCN, TxGNN). Materialise only stable inferences and label inferred edges as inferred.

# Automated schema discovery

## Why automate it

Every new source system (a laboratory database, a FHIR server, an HL7 v2 feed, a CSV export) must be understood before it can be mapped. Done by hand, this is the slowest part of building a clinical KG: OHDSI's experience with OMOP conversions, and the EHDEN programme's funding of mapping work across European data partners, show that source-to-standard mapping dominates effort *(qualitative, unverified as a figure)*. Automated discovery turns weeks of reading data dictionaries into a review of ranked proposals.

## The twelve-step discovery pipeline

![Automated schema discovery and mapping into the graph](diagrams/07-automated-schema-discovery.drawio.png){width=16.5cm}

| Phase | Step | Technique | Output |
|---|---|---|---|
| Discover | 1. Harvest metadata | `information_schema` / JDBC catalogue; FHIR `CapabilityStatement` and StructureDefinitions; HL7 v2 message structure; file headers | Raw schema inventory |
| | 2. Profile | Row and distinct counts, null rate, value patterns, top values **for code and term columns only** | Column profiles |
| | 3. Detect semantic type | Regex + check-digit rules (ICD, OPS, LOINC, PZN …); **code-system fingerprinting** (share of distinct values that resolve in each code system on a terminology server); ML column-type detection (Sherlock/Sato-style) | Candidate code system per column, with confidence |
| | 4. Infer structure | Keys and foreign keys (inclusion dependencies); patient and encounter grain; time columns | Entity/relationship skeleton |
| Match | 5. Schema matching | Name and structure matchers (COMA-style); embedding similarity; instance overlap; benchmark against Valentine | Ranked source→target candidates |
| | 6. LLM proposal | LLM ranks target classes/slots given the column profile and **retrieved** target schema (Biolink, FHIR, OMOP, LinkML) | Ranked proposals with rationale |
| | 7. Value mapping | Local codes → standard concepts (Usagi-style string + embedding search); ontology matching (LogMap, AML, BERTMap) | SSSOM candidates |
| | 8. Ensemble and score | Combine matchers; calibrated confidence; explain evidence | Scored proposal set |
| Approve | 9. Review | Four-eyes approval; accept / edit / reject; rejections become training data | Approved mappings |
| | 10. Mapping specification | SSSOM (codes), LinkML (schema), RML/YARRRML (row → triple) | Declarative, versioned specs |
| | 11. Generate | Loaders, SHACL shapes, DDL, virtual KG (Ontop) or materialised ETL | Runnable pipeline |
| | 12. Load, validate, monitor | Shape checks, metrics, **schema-drift detection → re-scan** | Live, monitored mapping |

## Existing products for the generic steps

The generic, non-clinical steps of this pipeline are now available as open products. **NVIDIA Auto Ontology** (Apache-2.0 ✔, chapter 11) covers steps 1, 2, 4, 5, 6 and 9 for relational sources: catalog harvest, value sampling, foreign-key and junction-table inference confirmed against the data, LLM-written column descriptions and terms, and an expert certification loop, with export as Apache Ossie YAML. The healthcare-specific steps (3 code-system fingerprinting, 7 value mapping to standard terminologies, 10 SSSOM/LinkML/RML specifications) are not covered by such tools and remain the core of a healthcare discovery pipeline. Apply the privacy constraint below to any such tool: by default they sample column values.

## Code-system fingerprinting

The most reliable healthcare-specific signal is not the column name but **whether the values are valid codes**. For each candidate code column the profiler takes a bounded sample of *distinct* values and asks a terminology service which code systems (and versions) recognise them:

| Signal | Example (synthetic) | Interpretation |
|---|---|---|
| Pattern | `^[A-Z]\d{2}(\.\d{1,2})?$` matches 98 % | ICD-10-like |
| Resolution rate | 96 % of distinct values resolve in ICD-10 version *v*, 71 % in version *v–3* | ICD-10, most likely version *v* |
| Check digit | Mod-10 check passes on 100 % | LOINC-like (LOINC codes carry a check digit) |
| Hierarchy spread | Values fall under chapters E, I, N | Diagnosis column, not procedure |
| Co-occurrence | Column next to a `*_date` and a patient key | Event table at patient grain |

Version detection matters: codes are retired and re-used, and the version with the highest resolution rate is the best guess for the source's coding period.

## Privacy constraint for discovery

Discovery must not become a back door to patient data:

- Profile **only columns classified as code or term**. Do not read, store or send to an LLM the values of identifying, free-text or measurement columns; use only their metadata (name, type, null rate).
- Send **distinct codes**, never rows, to the terminology service.
- Keep LLMs used for proposals **inside the data boundary** (self-hosted), and send them metadata and code-system names, not values.
- Store profiles as aggregates (counts, rates, pattern classes), never per-row values.

## Accuracy you can expect

| Technique | What the literature shows | Caveat |
|---|---|---|
| Classical matchers (COMA, Similarity Flooding, Cupid) | Good on clean names; weak on cryptic legacy column names *(qualitative)* | Benchmark with Valentine (arXiv 2010.07386 ✔; Apache-2.0 ✔) on your own sources |
| ML column-type detection (Sherlock, Sato) | High accuracy on web-table semantic types | Healthcare codes need domain fingerprints |
| Ontology matching (LogMap, AML, BERTMap) | BERTMap "can often perform better than the leading" systems on three biomedical alignment tasks ✔ (arXiv 2112.02682); OAEI runs yearly evaluations ✔ | "Often", not always; precision varies by ontology pair |
| LLM matchers (Magneto, ReMatch and similar) | Retrieve-then-rerank designs: Magneto (small-model retrieval + LLM rerank, arXiv 2412.08194 ✔); ReMatch needs no training and no access to source data (arXiv 2403.01567 ✔). An experimental study on a **health-domain benchmark** found quality suffers from both too little and too much context (arXiv 2407.11852 ✔) | Must be calibrated; hallucinated targets must be rejected by schema validation |
| Usagi-style code mapping | Standard OHDSI practice; human-in-the-loop ✔ | Usagi's last release is 2021 ✔ (dormant); the pattern matters more than the tool |

Published accuracy figures are benchmark-specific and were not all verified for this document. Whatever the tool, **measure precision and recall on a held-out, reviewed set of your own sources** before trusting a threshold.

## Schema drift

Sources change: a new column appears, a code list switches version, an interface is re-configured. The discovery pipeline therefore runs continuously:

1. Fingerprint every loaded source (schema hash + code-system/version distribution per code column).
2. On change, re-run steps 1–8 for the changed part only.
3. Route new or changed proposals to review; keep the last approved mapping active until a new one is approved.
4. Alert on resolution-rate drops (a sign of a new code version or a broken interface).

# LLM-assisted knowledge extraction

![LLM extraction anchored to terminology, with a candidate tier and review](diagrams/10-llm-extraction-anchored.drawio.png){width=16.5cm}

Free text (guidelines, literature, de-identified notes) holds knowledge that no code system contains. LLMs and clinical NLP can extract it, but in medicine they must be **anchored**:

1. **Named entity recognition and linking** (scispaCy, MedCAT, cTAKES, or an LLM with constrained output) maps mentions to **concept IDs from the spine**. Mentions that do not link are dropped or queued, never invented as new nodes.
2. **Relation extraction** is constrained to the predicates the schema allows (Biolink predicates, LinkML slots). Schema-constrained generation (OntoGPT/SPIRES-style templates, JSON Schema from LinkML) prevents free-form relation types.
3. Every extracted triple carries **provenance**: document, span, model and prompt version, confidence.
4. Extracted triples land in a **candidate tier**, separate from curated knowledge, and are promoted only after **human review** or after passing agreed automatic thresholds for low-risk relation types.
5. Rejections become prompt examples and the evaluation set for the extractor.

The research evidence (KG-RAG, MedGraphRAG) is consistent: LLM-era graphs work in medicine when the LLM output is tied to curated vocabularies, and fail when the LLM is allowed to invent the ontology.

# Tooling: NVIDIA and comparable tools

The question "can a tool such as NVIDIA's build our healthcare ontology automatically?" comes up in every KG programme. This chapter answers it from primary sources (repository READMEs, release feeds and papers, checked December 2026).

![Tool landscape mapped to pipeline stages](diagrams/11-tool-landscape.drawio.png){width=16.5cm}

## NVIDIA tooling

| Tool | What it is (verified) | Licence | Status | Role in a healthcare KG |
|---|---|---|---|---|
| **txt2kg** (DGX Spark playbook) | A **playbook** in `NVIDIA/dgx-spark-playbooks`, not a product. Extracts subject–predicate–object triples with local LLM inference (Ollama; vLLM with Neo4j added), stores them in ArangoDB and visualises them in the browser. The README states that embeddings and GraphRAG are *planned* ✔ | Apache-2.0 ✔ | Active demo (Dec 2026) ✔ | Candidate-triple generator from text; output must be anchored to terminology and reviewed |
| **NeMo Retriever Library** (formerly NV-Ingest) | Scalable extraction of text, tables, charts and images from documents, with embeddings ✔ | Apache-2.0 ✔ | Active (26.08 line) ✔ | Ingest guidelines, SmPCs and literature PDFs before extraction |
| **NeMo Curator** | GPU pipelines to filter, de-duplicate and transform large text/image/audio datasets for AI training ✔ | Apache-2.0 ✔ | Active ✔ | Corpus cleaning before extraction or model fine-tuning; does not build graphs |
| **NIM microservices** | Containerised inference for LLM and embedding models ✔ (docs exist) | NVIDIA terms *(unverified)* | Active | Self-hosted inference for extraction, matching and KG-RAG; **self-hosted only for patient data** |
| **RAG Blueprint** | Reference vector-RAG pipeline on NIM and NeMo Retriever, optional agentic mode. **Deprecated October 2026: "new production use is not recommended"** ✔ | NVIDIA copyright *(licence unverified)* | Deprecated ✔ | Reference only |
| **cuGraph** (RAPIDS) | GPU-accelerated graph analytics; separate `cugraph-gnn` repository ✔ | Apache-2.0 ✔ | Active (v26.12) ✔ | Centrality, community detection, embeddings and GNN training on a built graph |
| **BioNeMo** (now recipes) | Training recipes and checkpoints for biological foundation models (ESM2, Evo2) ✔ | *(unverified)* | Active ✔ | Molecules and sequences; can enrich L2 (protein/drug embeddings), not EHR or ontology building |
| **Healthcare AI Blueprints** | Biomedical AI-Q research agent, ambient healthcare agents, genomics analysis ✔ | Apache-2.0 ✔ | Active ✔ | Adjacent use cases; none is a KG or ontology builder |
| **MONAI** (with NVIDIA) | Medical imaging framework ✔ | Open source | Active (1.6.2) ✔ | Imaging features as L3 observations; not a KG tool |
| **NVIDIA Auto Ontology** | Open library that **drafts an ontology (semantic layer) from relational sources**: schemas, keys, query history and sampled values; experts certify it; agents query it via MCP, REST or skills for text-to-SQL ✔. See the next section | Apache-2.0 ✔ | Active, ~20.7k stars, 2,000+ commits (Dec 2026) ✔ | **Schema discovery and semantic layer over relational clinical data**; not a terminology or biomedical ontology |

**Assessment.** NVIDIA provides strong **acceleration** for five stages: document extraction, triple extraction, **schema discovery over relational sources (Auto Ontology)**, inference serving and graph analytics. It provides **no curated terminology, no ontology alignment to SNOMED CT, LOINC, Biolink or OMOP, and no RDF/OWL output**. txt2kg produces unconstrained triples whose predicates are invented by the LLM, which is exactly the failure mode the medical literature warns against (chapter 10). Auto Ontology is better grounded (every term is mapped to real tables and columns and certified by experts) but models *business* concepts, not clinical codes. NVIDIA tools are therefore a good fit **around and in front of** an ontology-anchored KG, and a poor fit as its foundation.

**Data residency.** The NVIDIA RAG blueprint documents deployment "with and without NVIDIA hosted endpoints". Patient data may only go to **self-hosted** NIM, vLLM or Ollama containers inside the data boundary. Whether hosted-API terms permit health data is *(unverified)*; assume they do not.

## NVIDIA Auto Ontology in detail

Auto Ontology (`github.com/NVIDIA/auto-ontology`, Apache-2.0 ✔) is the NVIDIA tool closest to the question "can it build our ontology automatically?". Its README describes it as "a Python framework for building semantic, graph-based reasoning layers over data" that "drafts an ontology from existing context (schemas, metadata, query history), reconciles definitions across systems, and serves it to any agent harness through MCP, CLI, and API" ✔. Its first use case is text-to-SQL; NVIDIA reports #1 on the BEAVER and #2 on the BIRD-Interact leaderboards ✔ (self-reported badges).

| Aspect | What it does (from README and `docs/architecture.md` ✔) |
|---|---|
| Ontology elements | **Concept** (term, description, synonyms), **Mapping** (term → tables/columns), **Relationship** (declared and inferred joins, bridge tables), **Metric** (reviewed SQL attributes), **Lineage** (term → source columns; each answer returns its SQL), **Certification** (expert-reviewed elements) |
| Build pipeline | Catalog ingest (SQL: tables, columns, keys, views, query history; optional rules + LLM PII detection; embeddings) → per-table pass (SQL: sample and distinct values, date formats; LLM: foreign-key candidates, junction tables, column descriptions, terms) → cross-table pass (term families, semantic foreign keys **confirmed against the data**, SQL attributes from query history) → certify loop |
| Storage and exchange | Postgres 17 + pgvector; import/export as **Apache Ossie YAML** (open semantic-model exchange format) via the Ossie converter ✔ |
| Serving | MCP server (read-only tools such as `search_terms`, `ask_question`), REST API, agent skills; answer loop `retrieve` → `run_sql` → `submit` with catalog checks |
| Sources | 13 connectors including PostgreSQL, Oracle, Snowflake, Databricks, BigQuery, Trino, DuckDB ✔ |
| Models | Four roles (reasoning, non-reasoning, embed, rerank); defaults to NVIDIA Nemotron NIM, **any OpenAI-compatible endpoint can be set**, so it can run fully self-hosted ✔ |
| Deployment | Docker Compose and a Helm chart in the repository ✔ |
| Evaluation | Separate `auto-ontology-eval` repository measures accuracy lift with and without the ontology on NeMo Gym ✔ |

**Fit for a healthcare KG.**

| Strength | Gap or risk in healthcare |
|---|---|
| Automates steps 1, 2, 4, 5, 6 and 9 of the discovery pipeline (chapter 9): harvest, profile, infer keys and joins, name concepts, certify | **No code-system awareness**: it does not fingerprint ICD-10/LOINC/SNOMED CT columns (step 3) or map local codes to standard concepts (step 7); no SSSOM output |
| Data-confirmed join inference and query-history mining find real relationships faster than reading data dictionaries | Output is a **business semantic layer** (Ossie YAML in Postgres), not RDF/OWL, Biolink, FHIR or OMOP; the clinical model must still be aligned (chapter 7) |
| Expert certification and lineage per term match the four-eyes governance in chapter 15 | The per-table pass **samples values and distinct values** and sends column context to an LLM. On patient data this needs a self-hosted model, PII detection on, and ideally a run against a **schema-only or synthetic copy**; whether sampling can be restricted to code/term columns is *(unverified)* |
| Self-hostable, Apache-2.0, MCP-native: easy to place inside the data boundary | Optional KumoRFM predictions send table rows to an external endpoint (off by default ✔); keep it off for patient data |
| Ossie exchange keeps the draft portable | Young project with fast churn (deprecations happen, see the RAG Blueprint); pin versions |

**Recommended use.** Run Auto Ontology as the **relational schema-discovery and text-to-SQL front-end**: let it draft concepts, joins and metrics over a source, export the certified draft as Ossie YAML, and import it into the KG's metadata layer (L4) as a reviewed, versioned artefact. Add the healthcare-specific steps it lacks (code-system fingerprinting, SSSOM value mapping, Biolink/FHIR/OMOP alignment) around it. It complements the terminology-anchored KG; it does not replace it.

## Comparable LLM-based KG and ontology tools

| Tool | Produces | Licence / status | Healthcare suitability |
|---|---|---|---|
| **Microsoft GraphRAG** | LLM-extracted entity graph + community summaries for "global" questions over a corpus (arXiv 2404.16130 ✔) | MIT; v3.3.0 Oct 2026 ✔ | Generic; an index for RAG, not a curated KG. Useful over guideline and policy corpora |
| **Neo4j LLM Knowledge Graph Builder** | Documents → Neo4j graph, optional schema | Apache-2.0; v0.8.7 Jul 2026 ✔ | Generic; restrict to an allowed schema and link entities to the spine |
| **LlamaIndex** (property-graph index) | Graph indexes for RAG | MIT; v0.14.26 Nov 2026 ✔ | Generic framework |
| **LangChain experimental** (LLM graph transformer) | Text → graph documents | MIT; slow-moving (May 2026) ✔ | Generic |
| **KGGen** | Text → KG with entity clustering; MINE benchmark (arXiv 2502.09956 ✔) | *(licence not checked)* | Generic |
| **OntoGPT / SPIRES** | Schema-driven (LinkML) extraction, **grounded to ontology identifiers** (Bioinformatics 2024 ✔) | v1.2.0 Sep 2026 ✔; licence text *(unverified)* | **Best fit for biomedicine**: the template is the schema, and output is grounded to ontology IDs |
| **Managed cloud services** (AWS Neptune + Comprehend Medical; Google and Microsoft health NLP) | Managed graph DB + clinical entity linking | Proprietary *(unverified details)* | Possible where the cloud contract and data residency allow; check deprecation notices |

## Open semantic and schema tooling

| Tool | Purpose | Version / licence ✔ |
|---|---|---|
| **LinkML** | Schema as code; generators for OWL, SHACL, JSON Schema, SQL, Pydantic | v1.12.2, Apache-2.0 |
| **Biolink Model** | Biomedical classes and predicates | v4.6.0, Apache-2.0 |
| **KGX** | Biolink-compliant KG exchange and validation | v2.8.0 |
| **Koza** | Declarative ingest of sources into KGX | v2.7.0, BSD-3 |
| **Ontology Access Kit (OAK)** | Uniform Python access to ontologies, lexical matching | v0.7.5, Apache-2.0 |
| **ROBOT** / **ODK** | Ontology build, reasoning, release automation | ROBOT v1.9.11; ODK v1.6.1 (BMC Bioinf 2019, Database 2022 papers ✔) |
| **SSSOM + sssom-py** | Mapping standard and toolkit | spec v1.0.0 BSD-3; sssom-py v0.4.23 MIT |
| **Bioregistry** | Prefix and identifier registry | v0.16.0, MIT |
| **EBI OLS4 / BioPortal** | Ontology lookup services | OLS4: 296 ontologies |
| **Snowstorm** | SNOMED CT terminology server (Elasticsearch) | 12.0.1, Apache-2.0 |
| **HAPI FHIR** | FHIR server and terminology operations | 8.12.2 |
| **Ontoserver** | FHIR terminology server | Commercial *(unverified)* |
| **ELK / HermiT** | OWL 2 EL / OWL DL reasoners | Repositories exist ✔ |
| **Ontop** | Virtual KG: SPARQL over relational data via mappings | v5.5.0 |
| **Morph-KGC** | RML materialisation engine | 2.11.0, Apache-2.0 |

## Schema discovery and mapping tools

| Tool | Automates | Status ✔ |
|---|---|---|
| **OHDSI WhiteRabbit / Rabbit-in-a-Hat** | Profiles source databases; designs OMOP ETL | WhiteRabbit v1.0.0 (Sep 2026), Apache-2.0 |
| **OHDSI Usagi** | Source code → standard concept mapping | Last release 2021 (dormant) |
| **Valentine** | Benchmark and implementations of schema matchers | v1.1.1, Apache-2.0 |
| **Sherlock / Sato** | Deep-learning column semantic-type detection | Papers ✔ (arXiv 1905.10688, 1911.06311) |
| **SemTab challenge** | Table-to-KG matching; 2025 edition focuses on LLMs | ✔ |
| **Magneto, ReMatch, Matchmaker, KG-RAG4SM, LLMatch …** | LLM-based schema matching | Papers 2024–2025 ✔ (titles/abstracts) |
| **BERTMap / DeepOnto** | Ontology matching with language models | DeepOnto v0.9.3, Apache-2.0 |
| **LogMap / AML** | Ontology matching (OAEI participants) | LogMap project page ✔; AML *(unverified)* |
| **MedCAT** | Clinical concept recognition and linking | v1.16.0 (Apr 2025), Apache-2.0; activity slowed |

## Tool selection guidance

| Need | Choose | Avoid |
|---|---|---|
| Schema and generated artefacts | LinkML (+ Biolink, FHIR, OMOP mappings) | Hand-maintained OWL + DDL + JSON Schema |
| Code mappings | SSSOM files + terminology server + Usagi-style review | Bare equivalence tables without predicates |
| Source understanding | WhiteRabbit-style profiling + code-system fingerprinting + ensemble of matchers | LLM-only column guessing |
| Text extraction | OntoGPT/SPIRES-style schema-driven extraction; GPU extraction (NeMo Retriever) for volume | Unconstrained text-to-triples (txt2kg, generic GraphRAG) as the source of truth |
| Validation | SHACL/ShEx + KGX validation + reasoners | Releasing without shape checks |
| Analytics | cuGraph / graph-DB algorithms on released graphs | Analytics on the candidate tier |
| Inference | Self-hosted NIM, vLLM or TGI inside the boundary | Hosted APIs for patient data |
| Question answering | KG-RAG with citations over curated layers | Free text-to-SQL/Cypher over patient data |

**Principle.** Choose tools per stage, behind stable interfaces (the LinkML schema, SSSOM, KGX, FHIR). Any tool can then be replaced without changing the graph.

# Serving: grounded question answering and analytics

![Grounded question answering (KG-RAG) with citations and guardrails](diagrams/12-kg-rag-serving.drawio.png){width=16.5cm}

1. **Guard** the question (intent, scope, personal-data check).
2. **Link** it to terminology concepts.
3. **Retrieve** a subgraph through **whitelisted, parameterised query templates** plus a vector index over labels.
4. **Assemble** context as facts with edge IDs and sources.
5. **Generate** with a self-hosted LLM that must cite edge IDs.
6. **Verify** that every claim maps to an existing edge; otherwise refuse or ask to rephrase.
7. **Audit** every step.

Analytics on the released graph include subsumption-aware cohort counting (via the transitive closure), path-based explanations, embeddings and graph neural networks. Patient-level results are released only as aggregates above a minimum cell size.

# Europe: regulation and federation

![Federated secondary use (EHDS-ready)](diagrams/13-federation-ehds.drawio.png){width=16.5cm}

| Topic | Facts and implications |
|---|---|
| **European Health Data Space** (Regulation (EU) 2025/327) | Published 5 March 2025; **in force 26 March 2025** ✔. Implementing acts by March 2027. From **March 2029**: patient summaries and ePrescriptions exchanged in all Member States; secondary-use rules apply to most categories. From **March 2031**: images, laboratory results, discharge reports, remaining secondary-use categories (e.g. genomic). From **March 2035**: third countries may join HealthData@EU ✔. Access via Health Data Access Bodies and secure processing environments. |
| **GDPR Art. 9** | Health data is a special category; research exemptions require national law and safeguards. Pseudonymised data is still personal data. |
| **MDR** (Reg. 2017/745) Annex VIII Rule 11 | Software providing information used for diagnostic or therapeutic decisions is at least Class IIa. **A KG that drives clinical decision support is likely a medical device.** |
| **EU AI Act** (Reg. 2024/1689) | AI that is a medical device (or its safety component) is high-risk. |
| **National programmes** | Example: Germany's Medical Informatics Initiative (FHIR core dataset, Data Integration Centres, national research portal); national terminology bodies publish ICD-10 modifications and procedure codes. |
| **Federated networks** | OHDSI/EHDEN (OMOP), DataSHIELD; patient data stays at the source; only aggregates move. |

**Design consequences.** Clinical layer aligned to FHIR (and national profiles); terminology native to the national code systems plus SNOMED CT; pseudonymisation; aggregate-only export; an explicit, documented boundary between analytics/research and clinical decision support.

# Deployment on Kubernetes

![Deployment view on Kubernetes (vendor-neutral options)](diagrams/14-deployment-kubernetes.drawio.png){width=16.5cm}

| Zone | Components | Options |
|---|---|---|
| Ingest and discovery | Source connectors; schema-discovery CronJobs; orchestrator; ETL/mapping workers | Airflow, Argo Workflows, NiFi, Dagster; RML engines, Python, Spark |
| Terminology | Terminology server; release loader (RF2, ClaML, CSV); licence registry; SSSOM mapping store | Snowstorm, HAPI FHIR, Ontoserver |
| Storage | Relational store (bitemporal facts); property graph; RDF store; object store for releases; vector index | PostgreSQL; Neo4j, Memgraph, others; Fuseki, GraphDB, QLever, others |
| Serving | API gateway with OIDC; query APIs (GQL/Cypher, SPARQL, FHIR); KG-RAG service; aggregate/federated export | Any OIDC provider |
| AI | LLM inference; embedding service; GPU graph analytics and GNN training; evaluation harness | NIM, vLLM, TGI; cuGraph |
| Governance | Review/approval UI; DCAT catalogue and lineage; audit, metrics, tracing; secrets in an external vault | OpenTelemetry, Prometheus |

**Practices.** One Helm chart per zone; GPU node pools only for the AI zone; network policies so that only export and serving zones talk outward; secrets only from an external vault; release artefacts (KGX, RDF, manifest) in immutable object storage; GitOps for schema and mapping specs.

# Governance and lifecycle

![Lifecycle of schema elements, mappings and extracted facts](diagrams/15-governance-lifecycle.drawio.png){width=16.5cm}

Every schema element, mapping and extracted fact moves through the same lifecycle: **proposed** (scored) → **auto-validated** (shapes, terminology checks) → **under review** (four-eyes) → **released** (versioned, immutable) → **deprecated / superseded**. A correction never edits a released version; it creates a new version, so earlier analyses stay reproducible.

| Role | Responsibility |
|---|---|
| Terminology steward | Loads and versions code systems; owns licences |
| Data steward per source | Approves discovered schemas and mappings |
| Clinical/domain reviewer | Approves extracted knowledge and high-risk mappings |
| KG release manager | Runs validation, signs the release manifest |
| Data protection officer | Approves profiling scope, export rules and federated contracts |

**Quality metrics per release**: terminology resolution rate per source; share of edges with full provenance; shape-violation count; mapping coverage and reviewed precision; extraction precision on review samples; timeliness (age of each source version).

# Maturity roadmap

![Maturity roadmap](diagrams/16-maturity-roadmap.drawio.png){width=16.5cm}

| Phase | Deliverables | Exit criterion |
|---|---|---|
| 0. Inventory | Source catalogue, licence inventory, terminology versions in use | Catalogue complete; licences known |
| 1. Terminology spine | Versioned code systems, hierarchies, crosswalks (SSSOM) | ≥ 95 % of coded values resolve to a concept |
| 2. Clinical projection | Automated schema discovery, mapping specs, pseudonymised patient graph, lineage | Releases pass shapes; lineage end-to-end |
| 3. Knowledge enrichment | Licence-checked public KG subsets; LLM candidate extraction with review | Measured precision on review samples |
| 4. AI and federation | KG-RAG with citations, embeddings/GNN, aggregate federated export | Citation coverage 100 %; EHDS-ready export |

Each phase delivers value on its own. Later phases depend on the terminology spine, never the other way round.

# Risks and open questions

| Risk | Mitigation |
|---|---|
| **Licensing**: SNOMED CT, UMLS, LOINC, DrugBank and others carry terms; an "open" public KG inherits its sources' restrictions | Licence per node and edge; enforce at export; licence review before importing any public KG |
| **Terminology drift**: codes retire, meanings change | Immutable versions, history maps, drift alerts |
| **Scale**: public KGs reach tens of millions of nodes | Import subsets relevant to local data |
| **Privacy**: patient graphs are highly re-identifiable | Pseudonymisation, separation of layers, aggregate-only export, profiling restricted to code/term columns |
| **LLM hallucination** | Anchoring to the spine, schema-constrained extraction, candidate tier, citation verification |
| **Bias** in literature-derived graphs | Report coverage; do not treat absence of an edge as evidence |
| **Evaluation**: no standard clinical KG benchmark | Reviewed samples, own held-out sets, published QA benchmarks only as a secondary signal |
| **Regulation**: MDR/AI Act boundary | Documented decision; legal review before any clinical-facing feature |
| **Tool churn**: blueprints deprecate (NVIDIA RAG blueprint ✔), tools go dormant (Usagi ✔), resources are superseded (PrimeKG → OptimusKG ✔) | Stable standard interfaces; tools replaceable per stage |

**Open questions to resolve per programme**

1. Which national code systems and SNOMED CT licence apply, and which public KGs are licensed for the intended (possibly commercial) use?
2. RDF, property graph or both for serving: driven by the team's skills and the federation partners.
3. Which LLMs are approved to run inside the data boundary, and with which evaluation thresholds?
4. Where is the boundary between analytics and clinical decision support, and who signs it off?
5. Which figures marked *(unverified)* in this document matter for the decision, and need checking?

# Glossary

| Term | Meaning |
|---|---|
| **Biolink Model** | Shared schema of classes and predicates for biomedical KGs |
| **Bitemporal** | Storing both valid time (true in the world) and recorded time (known to the system) |
| **CURIE** | Compact URI, e.g. `MONDO:0005148` |
| **ECL** | SNOMED CT Expression Constraint Language |
| **EHDS** | European Health Data Space regulation |
| **GQL** | ISO/IEC 39075 graph query language |
| **KG-RAG / GraphRAG** | Retrieval-augmented generation that retrieves graph facts or subgraphs |
| **KGX** | Biolink KG exchange format and tools |
| **LinkML** | Linked-data modelling language; schema as code |
| **OMOP CDM** | OHDSI Common Data Model for observational research |
| **PROV-O** | W3C provenance ontology |
| **SHACL / ShEx** | Shape languages that validate graph data |
| **SSSOM** | Simple Standard for Sharing Ontological Mappings |
| **Terminology spine** | The versioned code-system layer every other node anchors to |
| **UCUM** | Unified Code for Units of Measure |

# Sources

✔ = checked against this source while writing (December 2026). Other entries are standard references to re-check before external use.

**Knowledge graphs and evidence**

1. Hetionet: Himmelstein et al., *eLife* 2017, https://doi.org/10.7554/eLife.26726 ✔
2. SPOKE: Morris et al., *Bioinformatics* 2023, https://doi.org/10.1093/bioinformatics/btad080 ✔
3. KG-RAG: Soman et al., arXiv:2311.17330 ✔
4. PrimeKG: Chandak, Huang, Zitnik, *Scientific Data* 2023, https://doi.org/10.1038/s41597-023-01960-3 ✔; README (OptimusKG note) https://github.com/mims-harvard/PrimeKG ✔
5. RTX-KG2: Wood et al., *BMC Bioinformatics* 2022, https://doi.org/10.1186/s12859-022-04932-3 ✔
6. CKG: Santos et al., *Nature Biotechnology* 2022, https://doi.org/10.1038/s41587-021-01145-6 ✔
7. TxGNN: Huang et al., *Nature Medicine* 2024, https://doi.org/10.1038/s41591-024-03233-x ✔
8. Rotmensch et al., *Scientific Reports* 2017, https://doi.org/10.1038/s41598-017-05778-z ✔
9. MedGraphRAG: Wu et al., arXiv:2408.04187 ✔
10. Monarch Initiative 2024, *NAR*, https://doi.org/10.1093/nar/gkad1082 ✔
11. DRKG, https://github.com/gnn4dr/DRKG ✔ (licence)
12. Open Targets Platform, *NAR* 2025, https://doi.org/10.1093/nar/gkae1128 ✔
13. KG-Hub, *Bioinformatics* 2023, https://doi.org/10.1093/bioinformatics/btad418 ✔
14. Translator: "Progress toward a universal biomedical data translator", *Clin Transl Sci* 2022, https://doi.org/10.1111/cts.13301 ✔
15. EHDEN, *JMIR* 2025, https://doi.org/10.2196/74119 ✔
16. UMLS, *NAR* 2004, https://doi.org/10.1093/nar/gkh061 ✔
17. Wikidata medical, *J Biomed Inform* 2019, https://doi.org/10.1016/j.jbi.2019.103292 ✔
18. Microsoft GraphRAG: Edge et al., arXiv:2404.16130 ✔
19. MedRAG / MIRAGE: Xiong et al., arXiv:2402.13178
20. Decagon: Zitnik et al., *Bioinformatics* 2018, https://doi.org/10.1093/bioinformatics/bty294
21. Gysi et al., *PNAS* 2021, https://doi.org/10.1073/pnas.2025581118
22. Hogan et al., *ACM Computing Surveys* 2021, https://doi.org/10.1145/3447772

**Reviews**

23. Constructing KGs and their biomedical applications, *CSBJ* 2020, https://doi.org/10.1016/j.csbj.2020.05.017 ✔
24. Biomedical datasets for drug discovery: a KG perspective, *Brief Bioinform* 2022, https://doi.org/10.1093/bib/bbac404 ✔
25. Healthcare KG construction: systematic review, *J Big Data* 2023, https://doi.org/10.1186/s40537-023-00774-9 ✔
26. Scoping review of KG applications, *Wellcome Open Res* 2025, https://doi.org/10.12688/wellcomeopenres.23599.1 ✔
27. Biomedical KG and LLM integration for clinical applications, *J Biomed Inform* 2026, https://doi.org/10.1016/j.jbi.2026.105122 ✔

**Standards and schema tooling**

28. Biolink Model, *Clin Transl Sci* 2022, https://doi.org/10.1111/cts.13302 ✔; releases https://github.com/biolink/biolink-model ✔
29. KGX https://github.com/biolink/kgx ✔; Koza https://github.com/monarch-initiative/koza ✔
30. LinkML https://linkml.io/ ✔
31. OAK https://github.com/INCATools/ontology-access-kit ✔; ROBOT, *BMC Bioinformatics* 2019, https://doi.org/10.1186/s12859-019-3002-3 ✔; ODK, *Database* 2022, https://doi.org/10.1093/database/baac087 ✔
32. SSSOM, *Database* 2022, https://doi.org/10.1093/database/baac035 ✔; https://github.com/mapping-commons/sssom ✔
33. W3C SHACL https://www.w3.org/TR/shacl/ ✔; RDF 1.2 Concepts https://www.w3.org/TR/rdf12-concepts/ ✔; SPARQL 1.2 Query https://www.w3.org/TR/sparql12-query/ ✔; DCAT 3 https://www.w3.org/TR/vocab-dcat-3/ ✔; PROV-O https://www.w3.org/TR/prov-o/
34. GQL https://www.gqlstandards.org/ ✔
35. HL7 FHIR versions https://hl7.org/fhir/directory.html ✔; FHIR RDF https://hl7.org/fhir/rdf.html
36. OMOP CDM https://ohdsi.github.io/CommonDataModel/ ✔; Athena https://athena.ohdsi.org ✔
37. GA4GH Phenopackets, *Nature Biotechnology* 2022, https://doi.org/10.1038/s41587-022-01357-4 ✔
38. Bioregistry https://github.com/biopragmatics/bioregistry ✔; OLS4 https://www.ebi.ac.uk/ols4/ ✔
39. Snowstorm https://github.com/IHTSDO/snowstorm ✔; HAPI FHIR https://github.com/hapifhir/hapi-fhir ✔; Ontoserver https://ontoserver.csiro.au/ ✔ (exists)
40. Ontop https://ontop-vkg.org/ ✔; RML https://rml.io/specs/rml/ ✔; Morph-KGC https://github.com/morph-kgc/morph-kgc ✔
41. Croissant https://github.com/mlcommons/croissant ✔

**Schema discovery and matching**

42. Valentine, arXiv:2010.07386 ✔
43. Magneto, arXiv:2412.08194 ✔; ReMatch, arXiv:2403.01567 ✔; LLM schema matching experimental study (health benchmark), arXiv:2407.11852 ✔
44. Sherlock, arXiv:1905.10688 ✔; Sato, arXiv:1911.06311 ✔; SemTab 2025 https://sem-tab-challenge.github.io/2025/ ✔
45. OHDSI WhiteRabbit https://github.com/OHDSI/WhiteRabbit ✔; Usagi https://github.com/OHDSI/Usagi ✔
46. BERTMap, arXiv:2112.02682 ✔; DeepOnto, arXiv:2307.03067 ✔; OAEI https://oaei.ontologymatching.org/ ✔; LogMap https://www.cs.ox.ac.uk/isg/projects/LogMap/ ✔
47. MedCAT https://github.com/CogStack/MedCAT ✔
48. OntoGPT / SPIRES: Caufield et al., *Bioinformatics* 2024, https://doi.org/10.1093/bioinformatics/btae104 ✔; KGGen arXiv:2502.09956 ✔

**NVIDIA and LLM KG builders**

49. txt2kg https://github.com/NVIDIA/dgx-spark-playbooks/tree/main/nvidia/txt2kg ✔
50. NVIDIA RAG Blueprint (deprecation notice) https://github.com/NVIDIA-AI-Blueprints/rag ✔; blueprint organisation https://github.com/orgs/NVIDIA-AI-Blueprints/repositories ✔
51. NeMo Retriever https://github.com/NVIDIA/NeMo-Retriever ✔; NeMo Curator https://github.com/NVIDIA-NeMo/Curator ✔; NIM https://docs.nvidia.com/nim/ ✔ (exists)
52. cuGraph https://github.com/rapidsai/cugraph ✔; BioNeMo recipes https://github.com/NVIDIA-BioNeMo/bionemo-recipes ✔; MONAI https://github.com/Project-MONAI/MONAI ✔
53. Microsoft GraphRAG https://github.com/microsoft/graphrag ✔; Neo4j LLM Graph Builder https://github.com/neo4j-labs/llm-graph-builder ✔; LlamaIndex https://github.com/run-llama/llama_index ✔; LangChain experimental https://github.com/langchain-ai/langchain-experimental ✔

**Europe and regulation**

54. EHDS, European Commission, https://health.ec.europa.eu/ehealth-digital-health-and-care/european-health-data-space-regulation-ehds_en ✔; Regulation (EU) 2025/327
55. SNOMED International members https://www.snomed.org/members ✔
56. EU AI Act, Regulation (EU) 2024/1689; MDR, Regulation (EU) 2017/745 Annex VIII Rule 11; MDCG 2019-11
57. GDPR Art. 9, Regulation (EU) 2016/679; DataSHIELD https://www.datashield.org/ ; EHDEN https://www.ehden.eu/
58. Medical Informatics Initiative https://www.medizininformatik-initiative.de/ ; GitHub organisation https://github.com/medizininformatik-initiative ✔
59. NVIDIA Auto Ontology https://github.com/NVIDIA/auto-ontology ✔ (README, docs/architecture.md); evaluation https://github.com/NVIDIA/auto-ontology-eval ✔
60. Apache Ossie https://ossie.apache.org/ ✔; Auto Ontology converter https://github.com/apache/ossie-converters/tree/main/nvidia ✔
