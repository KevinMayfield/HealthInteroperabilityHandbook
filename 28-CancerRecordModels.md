# Cancer Record Informatics Models: the Start of an Analysis

<div class="alert alert-danger" role="alert">
Draft chapter. This is currently being elaborated and subject to change.
</div>

*This chapter is written for clinical informaticians, business analysts and data engineers: the
first step in finding the bounded contexts of a cancer record, using mCODE as the input.*

<div class="alert alert-warning" role="alert">
<b>Early analysis.</b> This chapter is a starting point, not a model: the first step of finding
the domains, subdomains and bounded contexts of a cancer record.
</div>

A cancer record brings [Chapter 26](26-OrderEntryForm.md) and
[Chapter 27](27-HealthRecordModels.md) together: the diagnosis, stage and tumour markers from the
diagnostic services, and the patient, treatments and outcomes from the clinical teams.
Internationally this is modelled by
[mCODE](https://build.fhir.org/ig/HL7/fhir-mCODE-ig/) (minimal Common Oncology Data Elements,
HL7 US, version 4.0.0, STU4), which organises around 40 FHIR profiles into six groups: patient
information, disease characterisation, health assessment, genomics, treatments and outcomes.

**Neither source is split by domain.** mCODE says its groups are for teaching only. The
[Cancer Pathway](https://kevinmayfield.github.io/CancerPathway/en/index.html) proof of concept
collates what is known about the pathway for analysis: screening, imaging, pathology, genomics, the
MDT, palliative care and patient-reported outcomes, in one guide. Both are the **input** to the
analysis. Neither is a set of bounded contexts.

## Re-cutting by who owns the data

The first step is to ask, for each item, which service produces it and owns it: its
[bounded context](25-InformaticsModels.md#bounded-contexts). The diagram keeps mCODE's groups,
and colours each item by its candidate owner:

![mCODE's six groups, with each item coloured by the bounded context that owns it: pathology, imaging, the laboratory (genomics), the clinical team and MDT, the treating teams, or patient administration. Only genomics has an operational model today](images/cancer-record-groups.svg)

| Candidate bounded context | Items (from mCODE's groups) | Operational plane model today |
|---|---|---|
| **Pathology laboratory** | Specimen, histology and grade, pathological TNM, tumour markers (immunohistochemistry), laboratory results | None. The content is collated in the Cancer Pathway proof of concept, with COSD Pathology as its requirements source; the producer side has no NHS owner ([Chapter 29, R18](29-InformaticsIssues.md#recommendations)). Sources for the archetypes: the [RCPath cancer datasets](https://www.rcpath.org/profession/publications/cancer-datasets.html) for the content, tumour by tumour, with SNOMED CT codes; openEHR archetypes for part of it, such as [pathological TNM](https://ckm.openehr.org/ckm/archetypes/1013.1.4191) and tumour-specific grading and microscopy (mostly drafts); and generic laboratory profiles in UK Core and the [NHS England Pathology FHIR IG](https://simplifier.net/guide/pathology-fhir-implementation-guide), not specific to cancer |
| **Imaging** | Clinical TNM, imaging findings, tumour size and response | None; no Imaging Report is specified for NIR yet ([Chapter 16](16-EUReportsAndSPR.md#one-pattern-three-reports)) |
| **Laboratory** | [Genomic report](https://hl7.org/fhir/uv/genomics-reporting/StructureDefinition-genomic-report.html), [variants](https://hl7.org/fhir/uv/genomics-reporting/StructureDefinition-variant.html), [region studied](https://hl7.org/fhir/uv/genomics-reporting/StructureDefinition-region-studied.html), [diagnostic](https://hl7.org/fhir/uv/genomics-reporting/StructureDefinition-diagnostic-implication.html) and [therapeutic implications](https://hl7.org/fhir/uv/genomics-reporting/StructureDefinition-therapeutic-implication.html), [tumour mutation burden](https://hl7.org/fhir/uv/genomics-reporting/StructureDefinition-tmb.html), [microsatellite instability](https://hl7.org/fhir/uv/genomics-reporting/StructureDefinition-msi.html) | [HL7 FHIR Genomics Reporting](https://hl7.org/fhir/uv/genomics-reporting/), profiled for the NHS in the [NW Genomics Implementation Guide](https://nw-gmsa.github.io/en/) |
| **Clinical team and MDT** | Cancer condition (the diagnosis), integrated stage, performance status, comorbidities, vital signs, disease status | None beyond the EPR |
| **Treating teams** | Systemic anti-cancer therapy, surgery, radiotherapy | None |
| **Patient administration** (generic) | The patient, date of death | The core wagons ([Chapter 8](08-CoreDataModel.md)) and the national patient demographics |
{:.grid}

**One mCODE concept can span several contexts.** Stage is the clearest example: the pathological
stage comes from pathology, the clinical stage from imaging, and the integrated stage from the MDT.
mCODE's disease characterisation group holds all three; in the operational plane each has its own
owner, and the MDT's decision uses the other two as evidence. The same is true of the cancer
condition itself, as [Chapter 27](27-HealthRecordModels.md#2-what-the-record-holds-archetypes) describes.

**Europe has a conceptual model, not yet a FHIR one.** The
[HL7 Europe Common Cancer Model](https://build.fhir.org/ig/hl7-eu/cancer-common/) (1.0.0 ballot)
describes the cancer journey as evidence collected, assessed and acted on, in a loop, with new
records at each time point rather than updates. Its FHIR mapping is still to be done, and its
first release leaves out genomics and the treatment plan. The Cancer Pathway proof of concept
[maps the pathology content to it](https://kevinmayfield.github.io/CancerPathway/en/CancerPathway.html#hl7-europe-common-cancer-model).

## One operational plane per bounded context

The NW Genomics Implementation Guide is a model of the **operational plane** for one bounded
context, the laboratory: the orders, results and reports exchanged while the patient is on
the pathway, not the copies used later for analysis
([Chapter 20: the great divide of data](20-DataEngineeringPatterns.md#the-great-divide-of-data)).
Pathology and imaging need the same, and so, in time, do the clinical and treating teams.

This follows [Domain Driven Design](25-InformaticsModels.md#bounded-contexts) and
[Data Mesh](20-DataEngineeringPatterns.md#1-domain-ownership-the-source-owns-the-data): **the
source owns its data**. Each context defines its own operational model, and a cancer record is
assembled from them rather than designed as one model for everything, which would
[boil the ocean](05-ProcessModels.md#anti-pattern-boil-the-ocean). Over time, each context's
concepts settle into **archetypes**, defined once and reused, and each context publishes them as
**data products** to a contract
([Chapter 20: data as a product](20-DataEngineeringPatterns.md#2-data-as-a-product-published-to-a-contract)).

**The data products are archetypes, not compositions.** A stage, a variant or a histology result
is a data product; a pathology report, a discharge report or a patient summary is not. A
composition is a **read model**
([Chapter 25: mapping the three views](25-InformaticsModels.md#mapping-the-three-views)): a
document assembled from the archetypes for a reader at a point in time, in the same way a patient
summary is assembled from the record. Treating a document as the data product would tie every
consumer to one report's layout and date. The analytical plane (NDRS and COSD) and operational
management (FDP Cancer 360) read the archetypes, not copies re-keyed from documents for each
purpose.

## Summary

- mCODE's six groups and the Cancer Pathway proof of concept are the input to the analysis, not
  bounded contexts: mCODE's groups are for teaching, and the proof of concept collates the pathway
  for analysis.
- Re-cut by who owns the data, a cancer record spans six candidate bounded contexts: pathology,
  imaging, the laboratory, the clinical team and MDT, the treating teams, and patient
  administration.
- One concept can span several contexts. Stage is pathological, clinical and integrated, each
  with its own owner.
- Only the laboratory has an operational plane model today: HL7 FHIR Genomics Reporting, profiled
  for the NHS in the NW Genomics Implementation Guide. Pathology and imaging need the same.
- Each context owns its model, and over time publishes archetypes, not compositions, as data
  products. Compositions are read models.

## Further reading

- [Chapter 25: Informatics Models](25-InformaticsModels.md#bounded-contexts): bounded contexts and data contracts
- [Chapter 26: Diagnostic Informatics Models](26-OrderEntryForm.md) and [Chapter 27: Health Record Informatics Models](27-HealthRecordModels.md)
- [Chapter 20: Data Engineering Patterns](20-DataEngineeringPatterns.md): the operational and analytical planes, domain ownership and data products
- [mCODE](https://build.fhir.org/ig/HL7/fhir-mCODE-ig/) (HL7 US, 4.0.0 STU4) and the [HL7 Europe Common Cancer Model](https://build.fhir.org/ig/hl7-eu/cancer-common/) (1.0.0 ballot)
- [Cancer Pathway Interoperability](https://kevinmayfield.github.io/CancerPathway/en/index.html) (proof of concept) and the [NW Genomics Implementation Guide](https://nw-gmsa.github.io/en/)
