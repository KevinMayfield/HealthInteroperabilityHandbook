# Health Record Informatics Models: Patient Summary and Discharge Report

<div class="alert alert-danger" role="alert">
Draft chapter. This is currently being elaborated and subject to change.
</div>

*This chapter is written for clinical informaticians, business analysts and integration
engineers: the informatics models of the patient record, using the International Patient Summary
and the Hospital Discharge Report as examples.*

[Chapter 26](26-OrderEntryForm.md) followed one diagnostic test through three informatics models:
the order entry form (template), the results (archetypes) and the report (composition). The
patient record is built from the same three models. What changes is what the composition records:
not one test, but **one stay in hospital**, or **the patient's essentials at any time**.

| Model | Diagnostics ([Chapter 26](26-OrderEntryForm.md)) | Health records (this chapter) |
|---|---|---|
| **Template** | The order entry form | The forms the record is captured in: admission, the stay, discharge; or the rules for assembling a summary |
| **Archetype** | Results: a laboratory result, a variant, an imaging finding | Problems and diagnoses, allergies, medicines, procedures, devices, and the diagnostic results themselves |
| **Composition** | The diagnostic report | The **Hospital Discharge Report** and the **Patient Summary** |
{:.grid}

![Health record informatics models: templates, archetypes and compositions for the discharge report and the patient summary](images/health-record-models.svg)

[Chapter 25](25-InformaticsModels.md#bounded-contexts) places the two in different bounded
contexts: **diagnostic informatics** produces the reports, and **clinical informatics** holds the
patient record, sending the orders and receiving the reports. Both use the same kinds of model.

> **Railway analogy:** [Chapter 1: Depots and yards](01-DiagnosticRailNetwork.md#depots-and-yards-where-the-ugr-fits)

## 1. Capturing the record (templates)

Diagnostic data starts on an order entry form. The patient record starts in the EPR, as the
clinician writes up the admission, the stay and the discharge. A template constrains the
archetypes for each of those uses, in the same way as an order entry form:

- **PRSB standards** set the clinical headings for England, such as those for discharge
  summaries, agreed with clinicians and patients (see
  [Chapter 25: compositions](25-InformaticsModels.md#compositions-the-record-as-documents)).
- **openEHR templates** define both the capture form and how the data is stored, as
  [Chapter 25](25-InformaticsModels.md#templates) describes.
- A **FHIR Questionnaire** can also define a capture form, as it does for an order
  ([Chapter 26: from paper to electronic forms](26-OrderEntryForm.md#from-paper-to-electronic-forms)).

The two compositions in this chapter are built differently:

- **A discharge report is written.** A clinician writes it at the end of a stay. Much of it can
  be pre-populated from the record, such as the diagnoses, procedures and medicines, and the
  clinician adds the narrative: the hospital course and the plan.
- **A patient summary is assembled.** Nobody fills it in. It is generated from what the record
  already holds, when it is needed. Its template is the set of rules for what to include. A
  diagnostic report is assembled in the same way, from the data that travelled the network
  ([Chapter 14: assembling the document from the wagons](14-SharedCareRecordsAndSPR.md#assembling-the-document-from-the-wagons)).

## 2. What the record holds (archetypes)

The entries in both compositions are archetypes: problems and diagnoses (`Condition`),
procedures, medicines, allergies and intolerances, immunisations, devices and care plans.
**Inside the patient record** they are shared: the discharge report and the patient summary use
the same `Condition`, medicines and allergies, because both sit in clinical informatics.

**Between diagnostics and the record**, they are not simply the same. A diagnostic report supplies
evidence, such as a histology result or a genomic diagnostic implication; the clinician records
the `Condition` in the EPR, linked back to that evidence. Each side keeps its own model, and what
crosses is agreed in a data contract (see
[Chapter 25: data contracts, Example 1](25-InformaticsModels.md#data-contracts)). A pathologist's
diagnosis in a pathology report, such as a primary cancer condition, is the pathologist's
evidence in the same way.

Both also carry the **diagnostic results**: a results section that holds the diagnostic reports
themselves (`DiagnosticReport`) and their results (`Observation`). This is where the two
bounded contexts meet. The diagnostic report is a composition in its own right
([Chapter 26](26-OrderEntryForm.md#3-reports-compositions)), and is referenced from the record,
not copied into it.

## 3. The record as documents (compositions)

### The EU Hospital Discharge Report

![EU Hospital Discharge Report: each section and the archetypes of its entries](images/hdr-archetypes.svg)

The [HL7 Europe Hospital Discharge Report](https://build.fhir.org/ig/hl7-eu/hdr/en/StructureDefinition-composition-eu-hdr.html)
(HDR) is a set of LOINC-coded headings covering admission, the stay and
discharge. Every section is optional, but each report must have a discharge
summary or a hospital course. In England, NHS England's Transfer of Care
specifications define discharge summaries as FHIR Documents
([Chapter 14](14-SharedCareRecordsAndSPR.md#diagnostic-reports-for-single-patient-record)), but
in practice many are still sent in other formats, such as Kettering XML (see
[Introduction: the right standard in the wrong context](00-Introduction.md#summary-avoiding-snake-oil-and-evangelism)).

Most sections carry entries: diagnoses and problems (`Condition`), procedures,
devices, medicines, allergies, immunisations and the care plan. Some stay
narrative only: the admission evaluation, discharge summary, hospital course,
synthesis, history and discharge details. These are the clinician's own
account, as the surgical pathology narrative is in a pathology report. The
**significant medical test results** section can carry the diagnostic reports
themselves (`DiagnosticReport`) and their results (`Observation`).

### The International Patient Summary

> **For the Single Patient Record**, see [Chapter 16](16-EUReportsAndSPR.md#beyond-diagnostics-discharge-reports-and-patient-summaries).

![EU Patient Summary: each section and the archetypes of its entries](images/eps-archetypes.svg)

The [HL7 Europe Patient Summary](https://hl7.eu/fhir/eps/) (1.0.0 ballot) is the
European version of the HL7
[International Patient Summary](https://hl7.org/fhir/uv/ips/) (IPS): its
Composition also conforms to the IPS Composition. A patient summary is not a
record of one event, but the essentials anyone treating the patient needs,
especially someone who doesn't know them.

Five sections are required: **problems**, **allergies and intolerances**,
**medication summary**, **history of procedures** and **medical devices**. If
there is nothing to record, the section says so. The rest are optional, from
immunisations and results to advance directives, pregnancy, social and travel
history. As [Chapter 14: Diagnostic Reports for Single Patient Record](14-SharedCareRecordsAndSPR.md#are-laboratory-and-imaging-reports-next-in-line-for-the-move-from-pdf-to-html)
noted, the IPS puts problems before allergies.

Almost every section has entries, so the patient summary leans most towards
structured data. Its **results** section uses the same `DiagnosticReport` and
`Observation` as the diagnostic reports and the discharge report.

### The same patterns

| Pattern | Diagnostic reports | Hospital Discharge Report | Patient Summary |
|---|---|---|---|
| **What it records** | One test or examination | One hospital stay | The patient's essentials, at any time |
| **Base** | HL7 Europe Imaging or Laboratory Report | HL7 Europe Hospital Discharge Report | HL7 Europe Patient Summary, conforming to the IPS |
| **Sections** | Clinical headings, coded in LOINC | Clinical headings, coded in LOINC | Clinical headings, coded in LOINC |
| **Narrative-only sections** | Surgical pathology headings, comments | Discharge summary, hospital course, synthesis | Few |
| **Structured entries** | Specimen, variants, findings, TNM stage | Diagnoses, procedures, medicines, allergies | Problems, allergies, medicines, procedures, devices |
| **Diagnostic results** | The report itself | Significant medical test results section | Results section |

Inside the record, the discharge report and the patient summary share the same archetypes, and
both can include the diagnostic report itself, by reference. Between the diagnostic reports and
the record, what is shared is agreed at the boundary, as [above](#2-what-the-record-holds-archetypes).

## 4. A cancer record: the start of the analysis

<div class="alert alert-warning" role="alert">
<b>Early analysis.</b> This section is a starting point, not a model: the first step of finding
the domains, subdomains and bounded contexts of a cancer record.
</div>

A cancer record brings Chapters 26 and 27 together: the diagnosis, stage and tumour markers from
the diagnostic services, and the patient, treatments and outcomes from the clinical teams.
Internationally this is modelled by
[mCODE](https://build.fhir.org/ig/HL7/fhir-mCODE-ig/) (minimal Common Oncology Data Elements,
HL7 US, version 4.0.0, STU4), which organises around 40 FHIR profiles into six groups: patient
information, disease characterisation, health assessment, genomics, treatments and outcomes.

**Neither source is split by domain.** mCODE says its groups are for teaching only. The
[Cancer Pathway](https://kevinmayfield.github.io/CancerPathway/en/index.html) proof of concept
collates what is known about the pathway for analysis: screening, imaging, pathology, genomics, the
MDT, palliative care and patient-reported outcomes, in one guide. Both are the **input** to the
analysis. Neither is a set of bounded contexts.

### Re-cutting by who owns the data

The first step is to ask, for each item, which service produces it and owns it: its
[bounded context](25-InformaticsModels.md#bounded-contexts). The diagram keeps mCODE's groups,
and colours each item by its candidate owner:

![mCODE's six groups, with each item coloured by the bounded context that owns it: pathology, imaging, genomics, the clinical team and MDT, the treating teams, or patient administration. Only genomics has an operational model today](images/cancer-record-groups.svg)

| Candidate bounded context | Items (from mCODE's groups) | Operational plane model today |
|---|---|---|
| **Pathology laboratory** | Specimen, histology and grade, pathological TNM, tumour markers (immunohistochemistry), laboratory results | None. The content is collated in the Cancer Pathway proof of concept, with COSD Pathology as its requirements source; the producer side has no NHS owner ([Chapter 28, R18](28-InformaticsIssues.md#recommendations)) |
| **Imaging** | Clinical TNM, imaging findings, tumour size and response | None; no Imaging Report is specified for NIR yet ([Chapter 16](16-EUReportsAndSPR.md#one-pattern-three-reports)) |
| **Genomic laboratory** | Genomic report, variants, region studied, diagnostic and therapeutic implications, tumour mutation burden, microsatellite instability | The [NW Genomics Implementation Guide](https://nw-gmsa.github.io/en/) |
| **Clinical team and MDT** | Cancer condition (the diagnosis), integrated stage, performance status, comorbidities, vital signs, disease status | None beyond the EPR |
| **Treating teams** | Systemic anti-cancer therapy, surgery, radiotherapy | None |
| **Patient administration** (generic) | The patient, date of death | The core wagons ([Chapter 8](08-CoreDataModel.md)) and the national patient demographics |
{:.grid}

**One mCODE concept can span several contexts.** Stage is the clearest example: the pathological
stage comes from pathology, the clinical stage from imaging, and the integrated stage from the MDT.
mCODE's disease characterisation group holds all three; in the operational plane each has its own
owner, and the MDT's decision uses the other two as evidence. The same is true of the cancer
condition itself, as [section 2](#2-what-the-record-holds-archetypes) describes.

**Europe has a conceptual model, not yet a FHIR one.** The
[HL7 Europe Common Cancer Model](https://build.fhir.org/ig/hl7-eu/cancer-common/) (1.0.0 ballot)
describes the cancer journey as evidence collected, assessed and acted on, in a loop, with new
records at each time point rather than updates. Its FHIR mapping is still to be done, and its
first release leaves out genomics and the treatment plan. The Cancer Pathway proof of concept
[maps the pathology content to it](https://kevinmayfield.github.io/CancerPathway/en/CancerPathway.html#hl7-europe-common-cancer-model).

### One operational plane per bounded context

The NW Genomics Implementation Guide is a model of the **operational plane** for one bounded
context, the genomic laboratory: the orders, results and reports exchanged while the patient is on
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

- The patient record uses the same three informatics models as a diagnostic test: templates,
  archetypes and compositions.
- A discharge report is written at the end of a stay, pre-populated from the record. A patient
  summary is assembled from the record when it is needed.
- The archetypes are shared: a diagnosis, a medicine or a result means the same thing in a
  diagnostic report, a discharge report and a patient summary.
- The diagnostic reports reappear in the record's results sections, referenced rather than
  copied.
- A cancer record spans both chapters. mCODE's groups and the Cancer Pathway proof of concept
  are the input to the analysis, not bounded contexts. Re-cut by owner, only the genomic
  laboratory has an operational plane model today. Each context owns its model, and over time
  publishes archetypes, not compositions, as data products.
- In England, discharge summaries are defined as FHIR Documents by NHS England's Transfer of Care
  specifications, but many are still sent in other formats.

## Further reading

- [Chapter 26: Diagnostic Informatics Models](26-OrderEntryForm.md): the same models for pathology, genomics and imaging
- [Chapter 25: Informatics Models](25-InformaticsModels.md): templates, archetypes and compositions in general
- [Chapter 16: EU Reports and the NHS England Single Patient Record](16-EUReportsAndSPR.md)
- [Chapter 14: Shared Care Records and the SPR](14-SharedCareRecordsAndSPR.md)
- [HL7 Europe Hospital Discharge Report](https://build.fhir.org/ig/hl7-eu/hdr/en/)
- [HL7 Europe Patient Summary](https://hl7.eu/fhir/eps/) (1.0.0 ballot) and the [HL7 International Patient Summary](https://hl7.org/fhir/uv/ips/)
- [PRSB Standards](https://theprsb.org/standards/)
- [mCODE](https://build.fhir.org/ig/HL7/fhir-mCODE-ig/) (HL7 US, 4.0.0 STU4) and the [HL7 Europe Common Cancer Model](https://build.fhir.org/ig/hl7-eu/cancer-common/) (1.0.0 ballot)
- [Cancer Pathway Interoperability](https://kevinmayfield.github.io/CancerPathway/en/index.html) (proof of concept) and the [NW Genomics Implementation Guide](https://nw-gmsa.github.io/en/)
- [Chapter 20: Data Engineering Patterns](20-DataEngineeringPatterns.md): the operational and analytical planes, domain ownership and data products
