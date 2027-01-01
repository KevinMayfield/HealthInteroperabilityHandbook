# The Order Entry Form

<div class="alert alert-danger" role="alert">
Draft chapter. This is currently being elaborated and subject to change.
</div>

Before a load went by rail, the sender filled in a **consignment note**, and a
copy travelled with the goods. Everything the railway needed to know about
the load, and everything the receiving station needed to check it on
arrival, came from that one piece of paper.

For a diagnostic test, the consignment note is the **order entry form**
(also called the test request form). It is where the order starts: the
clinician fills it in, and everything in the order, the patient, the test,
the specimen and the reason for testing, comes from it. This chapter is about
the form, and how its answers are loaded into the wagons described in
[Chapter 8: Core Data Model](08-CoreDataModel.md).

> **Railway analogy:** [Chapter 8: Core Data Model](08-CoreDataModel.md) (the consignment note and the wagons)

## The form travels with the specimen

In genomics, each laboratory defines its own request forms, usually as a
**PDF or Microsoft Word document**: a general form, and forms for particular
tests such as whole genome sequencing, cancer or haemato-oncology. The form
is filled in, **printed, and sent with the specimen**. At the laboratory, its
answers are typed into the LIMS by hand.

```mermaid
flowchart LR
    EPR["EPR or order comms<br/>(optional)"]
    FORM["Order form<br/>(paper)"]
    SPEC["Sent with<br/>the specimen"]
    LIMS["Typed into<br/>the LIMS"]
    MSG["HL7 v2 OML_O21<br/>or FHIR Message O21"]
    EPR -. "prints" .-> FORM
    FORM --> SPEC --> LIMS --> MSG
```

The order can still become a message at the end, but it is only ever as
complete as the paper was: **a field missing from the form is missing from
the message too**. The NW Genomics Implementation Guide compares twelve of the
NW GLH paper request forms side by side, and finds the gaps
([NW GLH paper test request forms](https://nw-gmsa.github.io/en/StructureDefinition-GenomicTestOrder.html#nw-glh-paper-test-request-forms)):

- **No Order Placer Number or spell number.** These are assigned by the
  hospital's systems when an order is placed electronically. A paper form is
  filled in before that, so it can't carry them, and the report can't close
  the loop (see [Chapter 5: the closed loop](05-ProcessModels.md#the-closed-loop)).
- **The clinician by name only.** None of the forms asks for the clinician's
  professional code (GMC or other registration number), so it has to be looked
  up later.
- **Fields some forms have and others don't**, such as gender identity, a
  second person to copy the report to, who took the specimen, phenotype
  (HPO) terms for whole genome sequencing, and why the NHS Number is missing.

## From paper to electronic forms

Many EPR and order comms systems turn the laboratory's form into an
**electronic order entry form**: the clinician fills it in on screen, and the
order is sent electronically. Each system usually builds its own copy of the
form from the PDF or Word document, and keeps it up to date by hand as the
laboratory changes it.

The form can be defined once instead, in a computable form that any system can
use:

- a **FHIR Questionnaire**, or
- an **openEHR template**.

Either describes each question, its data type, its codes and the rules
between questions, without deciding how the form looks or how the answers
are sent. From one definition, an EPR or order comms system can build its
electronic form, and the laboratory can still produce the PDF or Word version
for paper ordering. The definition is the **data contract** between the
hospital and the laboratory (see
[Chapter 8: the data contract](08-CoreDataModel.md#the-data-contract)).

The NW Genomics Implementation Guide defines the form in two layers:

- **The core order form**, the
  [Genomic Test Order](https://nw-gmsa.github.io/en/Questionnaire-GenomicTestOrder.html)
  questionnaire: the patient, the period of care, the requester, the test,
  the specimen.
- **Ask At Order Entry** questions: a common set, plus test-specific sets for
  whole genome sequencing, cancer, HLA testing for transplant, chimerism and
  others, added to the core for the test being ordered
  ([order entry questions](https://nw-gmsa.github.io/en/StructureDefinition-GenomicTestOrder.html#order-entry-questions)).

## Pre-populating the form

Much of the form is already known: the patient's details, the period of
care, the requesting clinician, recent results, a pathology report. A
clinician shouldn't have to type them again.

FHIR Structured Data Capture (SDC) defines how a form is
[pre-populated](https://build.fhir.org/ig/HL7/sdc/en/populate.html) from
existing data, through the `$populate` operation, which returns a partly
completed `QuestionnaireResponse`. It offers three mechanisms:

| Mechanism | How it works |
|---|---|
| **Observation-based** | Answers are taken from recent Observations with the same code as the question. The simplest. |
| **Expression-based** | Each question carries an expression (FHIRPath or a FHIR query) that fetches its answer. |
| **StructureMap-based** | A FHIR mapping transforms the source data into the response. The most powerful. |

All of them need somewhere to read the data from: an **EPR or data repository
with a FHIR API**, such as one following the
[EU Health Data API](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/index.html).
EPRs such as Epic and Oracle Health (Cerner) already provide FHIR APIs of
this kind in the US, based on US Core, so the capability exists in the
products many NHS Trusts use.

## From the form to the wagons

When the clinician completes the form, its answers have to be loaded into the
wagons that travel to the laboratory. Most often today, the EPR or order comms
system turns the completed form into an **HL7 v2 `OML_O21`** message for the
Order Filler.

The answers can also be
[extracted](https://build.fhir.org/ig/HL7/sdc/en/extraction.html) into FHIR
resources, through the SDC `$extract` operation, and sent as a **FHIR Message**
(O21). SDC offers four mechanisms: Observation-based, Definition-based,
Template-based and StructureMap-based. Extraction to HL7 v2 is very similar:
the same answers go into the matching segments instead.

![Loading the wagons from the order form: the form is pre-populated from the EPR, completed by the clinician, and each section is extracted into its wagon: Patient (PID), Encounter (PV1), ServiceRequest (ORC, OBR, DG1, NTE), PractitionerRole (ORC-12, ORC-21), Specimen (SPM), Observation (OBX) and DocumentReference (OBX)](images/order_entry_form.svg)

*Each section of the form loads one wagon. The mapping follows the NW Genomics Implementation Guide's [Genomic Test Order](https://nw-gmsa.github.io/en/StructureDefinition-GenomicTestOrder.html#diagnostic-order) page.*

The reverse happens when the report reaches a shared care record: the wagons
are assembled back into one document. See
[Chapter 14: assembling the document from the wagons](14-SharedCareRecordsAndSPR.md#assembling-the-document-from-the-wagons).

| Section of the form | Wagon (FHIR) | HL7 v2 | Owned by |
|---|---|---|---|
| Patient | `Patient` | `PID` | Patient administration (PAS or EPR) |
| Period of care | `Encounter` (Hospital Spell) | `PV1` | Order Placer |
| The test: test code, reason, priority, clinical information | `ServiceRequest` | `ORC`, `OBR`, `DG1`, `NTE` | Order Placer (the Filler Order Number is added by the Order Filler) |
| Requester | `PractitionerRole`, `Practitioner`, `Organization` | `ORC-12`, `ORC-21` | Order Placer |
| Specimen | `Specimen` | `SPM` | Order Placer (collection); Order Filler (receipt) |
| Ask At Order Entry answers | `Observation` (or `RelatedPerson`), linked from `ServiceRequest.supportingInfo` | `OBX` (or `NK1`) | Order Placer |
| Attachments: pathology report, patient summary | `DocumentReference`, or a FHIR Document | `OBX` (`ED` or `RP`) | The organisation that wrote it |

Two rules keep this clean:

- **The form is not the message.** The `Questionnaire` and the completed
  `QuestionnaireResponse` stay with the systems that use them. What travels is
  the wagons: the resources or segments the answers were extracted into.
- **Ask At Order Entry answers are never part of the core.** They travel as
  `Observation`s (`OBX` segments) linked to the order, so each test can add its
  own questions without changing the core wagons.

> **Railway analogy:** [Chapter 1: Steam, diesel and electric](01-DiagnosticRailNetwork.md#steam-diesel-and-electric) (the same wagons, whichever locomotive pulls them)

## What the form can't supply

Some of what the wagons carry doesn't come from the clinician at all. It is
created by the systems when the order is placed electronically:

| On the wagon | Where it comes from |
|---|---|
| Order Placer Number | The order comms system, when the order is placed |
| Hospital Provider Spell Number | The hospital's PAS, when the spell starts |
| MRN, with its ODS code | The hospital's PAS |
| Clinician's professional code | The EPR's user record, or a lookup from the clinician's name and organisation |
| Filler Order Number | The laboratory, when it accepts the order |

That is the strongest argument for electronic ordering. A printed form, filled
in by hand, can't carry these identifiers, and without them the report can't
find its way back to the order, the spell or the right patient record. An
electronic form, pre-populated from the EPR and extracted into the wagons,
carries them automatically.

## Worked examples

Notebooks that work through this chapter's ideas, shown with their saved outputs:

- [Notebook 11: Order entry forms: from a Questionnaire to a FHIR O21 order](notebooks/11-order-entry-forms-questionnaire-to-fhir-o21.ipynb)

## Further reading

- NW Genomics Implementation Guide: [Genomic Test Order](https://nw-gmsa.github.io/en/StructureDefinition-GenomicTestOrder.html) (the logical model, its [diagnostic order](https://nw-gmsa.github.io/en/StructureDefinition-GenomicTestOrder.html#diagnostic-order) extraction, [order entry questions](https://nw-gmsa.github.io/en/StructureDefinition-GenomicTestOrder.html#order-entry-questions) and the [paper test request forms](https://nw-gmsa.github.io/en/StructureDefinition-GenomicTestOrder.html#nw-glh-paper-test-request-forms)), and the [Genomic Test Order questionnaire](https://nw-gmsa.github.io/en/Questionnaire-GenomicTestOrder.html)
- HL7 FHIR Structured Data Capture: [form population](https://build.fhir.org/ig/HL7/sdc/en/populate.html) and [form data extraction](https://build.fhir.org/ig/HL7/sdc/en/extraction.html)
- [EU Health Data API](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/index.html)
- [Chapter 8: Core Data Model](08-CoreDataModel.md): the wagons the form is loaded into
- [Chapter 5: Analysis Patterns](05-ProcessModels.md): where the order goes next
