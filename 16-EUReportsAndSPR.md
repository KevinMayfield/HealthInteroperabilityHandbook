# EU Reports and the NHS England Single Patient Record

*An executive view: how imaging, pathology and genomic reports could reach the NHS Single Patient Record in the same European formats*

> **Early view.** The NHS Single Patient Record (SPR) has not yet published its
> report formats. This chapter sets out the current working belief: that the SPR
> will follow the HL7 Europe report standards, as described below. It will be
> updated as the position firms up.

## One pattern, three reports

[Chapter 14: Shared Care Records and the SPR](14-SharedCareRecordsAndSPR.md) described reports leaving the
running line and being delivered to the depots: regional shared care records
and the SPR. It asked how each report should arrive: as a PDF, as a readable
HTML document, or as a readable document with structured data.

The answer now looks likely to come from Europe. HL7 Europe has written report
standards for the European Health Data Space (EHDS), and the SPR's approach is
believed to be similar. Three report sources are in view:

| Source | What it sends | Standard it is expected to follow |
|---|---|---|
| **NIR**, the National Imaging Registry | Imaging reports | [HL7 Europe Imaging Report](https://hl7.eu/fhir/imaging/1.0.0-ballot/en/index.html) (1.0.0 ballot) |
| **NHS Pathology** | Pathology reports and results | [HL7 Europe Laboratory Report](https://build.fhir.org/ig/hl7-eu/laboratory/) (continuous build) |
| **UGR**, the Unified Genomic Record | Genomic test reports | [HL7 Europe Laboratory Report](https://build.fhir.org/ig/hl7-eu/laboratory/), with genomic content added |

NIR already has most of its infrastructure in place (see
[Chapter 13: National Imaging Registry](13-APIImplementationPatterns.md#radiology-national-imaging-registry)).
However, an Imaging Report has **not yet been specified for NIR**: current work
is looking at sharing the images themselves through the National Record
Locator (NRL). The HL7 Europe Imaging Report is shown here as the likely
direction for the report, not an agreed one. Pathology and genomics share one
standard.

![EU reports for the Single Patient Record: imaging, pathology and genomics](images/eu-reports-spr.svg)

Each report is sent as a **FHIR Document**. These match the two sidings at the
SPR depot: the document is found through the **National Record Locator
(NRL)**, and its data is held by the **Patient Data Manager (PDM)**.

## The models behind the reports

Each report is built from the same informatics models: a **composition** (the readable report,
divided into standard sections) with **archetypes** attached as structured entries. How each of
the three reports is built, section by section, and how its narrative and results travel in HL7
v2 today, is in
[Chapter 26: Diagnostic Informatics Models](26-OrderEntryForm.md#3-reports-compositions):

- [Imaging](26-OrderEntryForm.md#imaging-nir), [pathology reports](26-OrderEntryForm.md#pathology-reports-nhs-pathology)
  and [genomics](26-OrderEntryForm.md#genomics-ugr): the narrative sections.
- [Reports built in layers](26-OrderEntryForm.md#reports-built-in-layers): the archetypes on each section.
- [The narrative in HL7 v2](26-OrderEntryForm.md#the-narrative-in-hl7-v2): one coded `OBX` per section.

## Beyond diagnostics: discharge reports and patient summaries

The same pattern of narrative sections, with structured entries attached by
archetypes, applies to clinical documents generally. Two EHDS priority
documents show it well. Both are built on the same Composition as the
diagnostic reports, and both have a results section where those reports
reappear.

### The EU Hospital Discharge Report

![EU Hospital Discharge Report: each section and the archetypes of its entries](images/hdr-archetypes.svg)

The [HL7 Europe Hospital Discharge Report](https://build.fhir.org/ig/hl7-eu/hdr/en/StructureDefinition-composition-eu-hdr.html)
(HDR) is a set of LOINC-coded headings covering admission, the stay and
discharge. Every section is optional, but each report must have a discharge
summary or a hospital course. In England, NHS England's Transfer of Care
specifications define discharge summaries as FHIR Documents, but in practice many are still
sent in other formats, such as Kettering XML (see
[Introduction: the right standard in the wrong context](00-Introduction.md#summary-avoiding-snake-oil-and-evangelism)
and [Chapter 14](14-SharedCareRecordsAndSPR.md#diagnostic-reports-for-single-patient-record)).

Most sections carry entries: diagnoses and problems (`Condition`), procedures,
devices, medicines, allergies, immunisations and the care plan. Some stay
narrative only: the admission evaluation, discharge summary, hospital course,
synthesis, history and discharge details. These are the clinician's own
account, as the surgical pathology narrative is in a pathology report. The
**significant medical test results** section can carry the diagnostic reports
themselves (`DiagnosticReport`) and their results (`Observation`).

### The International Patient Summary

> **In progress for the SPR.** A patient summary is believed to be in progress
> for the Single Patient Record. It may follow the international IPS profiles
> rather than the European ones shown here; the two are closely aligned.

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

The archetypes are shared across documents: a diagnosis is the same `Condition`
in a cancer pathology report, a discharge report and a patient summary, and the
discharge report and patient summary can both include the diagnostic report
itself. That is the point of building every document on the same base and the
same archetypes.

## What this means

- **One pattern for all diagnostic reports, and beyond.** Imaging, pathology
  and genomics reach the SPR the same way: a readable document with standard
  sections, and structured data alongside. Clinicians find the same headings
  whichever organisation sent the report. Discharge reports and patient
  summaries follow the same pattern, and can include the diagnostic reports.
- **Narrative first, structure in steps.** A report can start as readable,
  coded sections and add structured entries as systems allow, as described in
  [Chapter 14: Shared Care Records and the SPR](14-SharedCareRecordsAndSPR.md#the-three-questions-in-railway-terms).
  The Composition doesn't change; more of its sections carry data.
- **The narrative needs to arrive in sections.** Today's HL7 v2 reports carry
  the narrative as one PDF or as lines of text. Sending the same text with each
  section coded lets each section fill the Composition directly (see
  [Chapter 26](26-OrderEntryForm.md#the-narrative-in-hl7-v2)).
- **Most of it exists already.** The EU standards are written and openly
  published. The NHS adapts them rather than starting again, and stays aligned
  with our European partners.
- **Two gaps need NHS work.** Histopathology and genomics are outside the
  current EU laboratory standard. The Cancer Pathology Report proof of concept
  and the NW Genomics Genomic Report show how they could be filled, ideally in a
  way the NHS can offer back to HL7 Europe.
- **The content comes from the running line.** Every section is filled from data
  that already travels the network: the order, the specimen, the results and
  the attested report. The better that data is coded on the way
  ([Chapter 8](08-CoreDataModel.md)), the less work at the depot gate.
- **Imaging is the least settled.** NIR has the infrastructure, but its
  current work is on sharing images through the NRL. The report format is still
  to be specified.
- **The standards are still moving.** The imaging standard is at ballot and the
  laboratory standard is a continuous build. The detail in the diagrams may
  change; the shape is unlikely to.

## Worked examples

Notebooks that work through this chapter's ideas, shown with their saved outputs:

- [Pathology notebook 02: From a FHIR Message to the FHIR Document for the NHS England Pathology Reporting API](https://github.com/KevinMayfield/PathologyAndLaboratory/blob/main/notebooks/02-fhir-message-to-fhir-document.ipynb), from the [Pathology and Laboratory guide](https://kevinmayfield.github.io/PathologyAndLaboratory/): the document NHS England stores in Patient Data Manager

## Further reading

- [Chapter 26: Diagnostic Informatics Models](26-OrderEntryForm.md): the order entry form, results and report for pathology, genomics and imaging
- [Chapter 25: Compositions, the record as documents](25-InformaticsModels.md#compositions-the-record-as-documents)
- [Chapter 14: Shared Care Records and the SPR](14-SharedCareRecordsAndSPR.md), including [the Composition wagon](14-SharedCareRecordsAndSPR.md#the-composition-wagon)
- [Chapter 15: A Genomic Clinical Repository](15-GenomicClinicalRepository.md)
- [UGR Delivery](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/UGRDelivery.md)
- [HL7 Europe Imaging Report](https://hl7.eu/fhir/imaging/1.0.0-ballot/en/index.html) (1.0.0 ballot)
- [HL7 Europe Laboratory Report](https://build.fhir.org/ig/hl7-eu/laboratory/) (continuous build)
- [Cancer Pathology Report](https://kevinmayfield.github.io/CancerPathologyReport/en/) (proof of concept)
- [NW Genomics Composition Genomic Report](https://nw-gmsa.github.io/en/StructureDefinition-Composition-GenomicReport.html)
- [HL7 Genomics Reporting](https://hl7.org/fhir/uv/genomics-reporting/)
- [HL7 Europe Hospital Discharge Report](https://build.fhir.org/ig/hl7-eu/hdr/en/)
- [HL7 Europe Patient Summary](https://hl7.eu/fhir/eps/) (1.0.0 ballot) and the [HL7 International Patient Summary](https://hl7.org/fhir/uv/ips/)
- [European Health Data Space (EHDS)](https://health.ec.europa.eu/ehealth-digital-health-and-care/european-health-data-space-regulation-ehds_en)
