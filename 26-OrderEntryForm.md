# Diagnostic Informatics Models: Pathology, Genomics and Imaging

<div class="alert alert-danger" role="alert">
Draft chapter. This is currently being elaborated and subject to change.
</div>

*This chapter is written for clinical informaticians, business analysts and integration
engineers: the informatics models of a diagnostic test, from the order to the report, for
pathology, genomics and imaging.*

Before a load went by rail, the sender filled in a **consignment note**, and a copy travelled
with the goods. At the other end, the receiving station checked the load against it, and the
railway wrote up what had arrived and in what condition.

A diagnostic test follows the same loop ([Chapter 5: the closed loop](05-ProcessModels.md#the-closed-loop)),
and each step has its own informatics model, as [Chapter 25](25-InformaticsModels.md#2-health-informatics-models-archetype-template-composition)
describes in general:

| Step | Informatics model | What it is | In this chapter |
|---|---|---|---|
| The order | **Template** | The **order entry form**: the questions asked when the test is requested, built from archetypes and constrained for one use | [Order entry forms](#1-order-entry-forms-templates) |
| The results | **Archetype** | Each **result** or finding, defined once: a laboratory result, a variant, an imaging finding, a TNM stage | [Results](#2-results-archetypes) |
| The report | **Composition** | The **report**: a document with a header and sections under clinical headings, with the results attached as entries | [Reports](#3-reports-compositions) |
{:.grid}

Pathology, genomics and imaging share these models. [Chapter 25](25-InformaticsModels.md#bounded-contexts)
groups them as **diagnostic informatics**: one process model (orders out, reports back) and one
data model, with each discipline adding its own content. This chapter shows where they are the
same, and where they differ.

![Three models, one loop: the order entry form (template), the results (archetypes) and the report (composition), for pathology, genomics and imaging](images/diagnostic-informatics-models.svg)

| | Pathology | Genomics | Imaging |
|---|---|---|---|
| **Order entry form** (template) | Order comms, test catalogue, a few test-specific questions | Laboratory request forms, often paper; core form plus Ask At Order Entry questions | Imaging request: the clinical question, and the data needed to justify the exposure |
| **Results** (archetypes) | Discrete results (coded values, ranges, flags); cancer dataset items | Variants, genotypes and their implications | Imaging findings, measurements, radiation dose |
| **Report** (composition) | Discrete results by specialty; narrative reports under clinical headings, with a synoptic report | ACGS report order: headline result, variant table, interpretation | Study, order, history, procedure, findings, impression, recommendations |
| **EU standard** | EU Laboratory Report (histopathology out of scope) | EU Laboratory Report, genomic content to add | EU Imaging Report (ballot) |
| **HL7 v2 order / report** | `OML_O21` / `ORU_R01` | `OML_O21` / `ORU_R01` | `OMG_O19` / `ORU_R01` |
{:.grid}

> **Railway analogy:** [Chapter 8: Core Data Model](08-CoreDataModel.md) (the consignment note and the wagons)

## 1. Order entry forms (templates)

The **order entry form** (also called the test request form) is where the order starts: the
clinician fills it in, and everything in the order, the patient, the test, the specimen and the
reason for testing, comes from it. This section is about the form, and how its answers are loaded
into the wagons described in [Chapter 8: Core Data Model](08-CoreDataModel.md). Most of the
examples are genomic, where the forms are the most complex; pathology and imaging follow.

### The form travels with the specimen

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

### From paper to electronic forms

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

### Pre-populating the form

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

### From the form to the wagons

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

### What the form can't supply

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

### Pathology order entry

Most pathology tests are ordered through the hospital's or GP's **order comms** system, from a
test catalogue. The form is simpler than a genomic one: the test, the specimen, the clinical
details, and a few test-specific questions for some tests. The same two layers apply, a core form
and Ask At Order Entry questions, and the answers travel in the same wagons, as an `OML_O21`. The
gaps are in the catalogue rather than the form: each laboratory codes its tests locally, which is
why a common test code is one of the national issues (see
[Chapter 29, 1.7: common diagnostic coding](29-InformaticsIssues.md#17-common-diagnostic-coding)).

### Imaging requests

An imaging request differs in one way that matters: for X-ray, CT, fluoroscopy and nuclear
medicine, the patient is exposed to **ionising radiation**, and the request is part of a legal
process. Under the Ionising Radiation (Medical Exposure) Regulations 2017 (IR(ME)R), the referrer
must supply the practitioner with **sufficient medical data** to decide whether the exposure can
be justified (regulation 10(5)), and the practitioner must consider it before justifying the
exposure (regulation 11(4)). Referrers refer in line with the employer's referral criteria
(regulation 6(5)(a)). The government's guidance gives the **clinical question** being asked, and
**pregnancy and breastfeeding** status where known, as examples of that data. MRI and ultrasound
don't use ionising radiation, but have their own questions, such as MRI safety screening.

So the imaging order entry form is built around the question, not the specimen:

| Section of the form | Wagon (FHIR) | HL7 v2 | Note |
|---|---|---|---|
| Patient, period of care, requester | `Patient`, `Encounter`, `PractitionerRole` | `PID`, `PV1`, `ORC-12` | As for a laboratory order |
| The examination: modality, body site, laterality | `ServiceRequest.code`, `bodySite` | `OBR-4` (procedure code) | Coded as an imaging procedure, in SNOMED CT or the national imaging code set |
| The clinical question and history | `ServiceRequest.reasonCode`, `note` | `OBR-31`, `NTE` | The data needed for justification |
| Pregnancy and breastfeeding, safety questions | `Observation`, linked from `ServiceRequest.supportingInfo` | `OBX` | Ask At Order Entry answers, as for genomics |
| No specimen | | no `SPM` | The patient travels, not a specimen |
{:.grid}

In HL7 v2 the imaging order is usually an `OMG_O19` (IHE Radiology Scheduled Workflow, RAD-2);
the RIS, as Order Filler, assigns the **accession number** that links the order to the images and
the report. The order reappears in the report: the EU Imaging Report has an **order** section
carrying the request and its clinical question ([below](#imaging-nir)).

## 2. Results (archetypes)

### Pathology discrete results: structured from the start

![EU Laboratory Report for NHS Pathology discrete results: the Composition and its sections](images/eu-pathology-results-composition.svg)

Discrete results, such as a full blood count or urea and electrolytes, are what
the EU Laboratory Report was designed for. Here the structured data comes
first: the coded values, ranges and flags matter most, and the narrative is
little more than the results laid out as a table.

The report is organised by **specialty**: one section each for clinical
biochemistry, haematology, microbiology and so on, as needed. The EU standard
codes the specialties in SNOMED CT. That suits discrete results, where the
section is a grouping of results, but not reports, whose sections are clinical
headings coded in LOINC. Most of today's NHS Pathology results fit this shape
with little NHS addition.

Each result is an **archetype**: one clinical concept, defined once
([Chapter 25](25-InformaticsModels.md#archetypes)), as a FHIR profile or an openEHR archetype.
The same holds in genomics, where the archetypes are variants, genotypes and their diagnostic and
therapeutic implications, and in imaging, where they are findings, measurements, key images and
the radiation dose. Within a bounded context, a specimen or a laboratory result means the same thing
wherever it is used; between contexts, what is shared is agreed in a data contract
([Chapter 25](25-InformaticsModels.md#data-contracts)).

| | Discrete results | Pathology reports |
|---|---|---|
| **Examples** | Full blood count, urea and electrolytes, a culture and sensitivities | A cancer resection report, a biopsy report |
| **What matters** | The coded values, ranges and flags | The pathologist's narrative and conclusion, with a coded dataset |
| **Sections** | One per **specialty** (coded in SNOMED CT) | Clinical **headings** (coded in LOINC), plus a synoptic report |
| **Covered by the EU standard?** | Yes | No: histopathology is out of scope today |

### Results in HL7 v2

**Discrete results don't change.** A full blood count already travels as coded `OBX` segments of
type `NM`, grouped by the `OBR`, each with its code, value, units, reference range and flag.
Genomic variants travel as a group of coded `OBX` segments (see
[Narrative Reports and Discrete Results](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/proposals/NarrativeAndDiscreteResults.md)).
How results sit alongside a report's narrative is in
[structured data in HL7 v2](#structured-data-in-hl7-v2-results-alongside-the-narrative), below.

## 3. Reports (compositions)

### What a composition is

[Chapter 25](25-InformaticsModels.md#compositions-the-record-as-documents)
introduced the **composition**: the record as a document, with a header (who,
when, where) and sections under agreed clinical headings. Each section has a
code, a title and its **narrative**: the readable text for that heading. In a
FHIR Document the narrative is held in `section.text`, and the EU standards make
it mandatory: every section must have some.

The diagrams below show the narrative sections of each report, using the same
colours as [Chapter 25](25-InformaticsModels.md#compositions-the-record-as-documents). On the left is who or what writes each section. Sections
with a solid border are required by the EU standard, dashed ones are optional,
and **amber** ones are not yet covered by the EU standard, so the NHS would need
to add them. Each section name is followed by its LOINC code in brackets, or
*NW code* where the NW Genomics guide uses its own.

### Imaging (NIR)

> **Not yet specified for NIR.** No Imaging Report has been specified for NIR.
> Current work is looking at sharing images through the NRL. The diagram shows
> what the HL7 Europe Imaging Report would contain if NIR adopts it.

![EU Imaging Report: the narrative sections](images/eu-imaging-report-composition.svg)

The imaging report has the most settled structure. Four sections are always
present: the **imaging study**, the **order**, the **clinical history** and
the **procedure**. The radiologist's **findings**, **impressions**,
**recommendations** and **communications** follow. Content comes from four
places: the RIS, PACS, the EPR and the radiologist's reporting system. A
department not yet ready to split the report can send all the text in a single
section (LOINC LP173421-1) and add sections later.

### Pathology reports (NHS Pathology)

![Cancer pathology report: the narrative sections](images/eu-pathology-report-composition.svg)

The example is a **pathology report**, such as a cancer resection report. It
follows the
[Cancer Pathology Report](https://kevinmayfield.github.io/CancerPathologyReport/en/StructureDefinition-CancerPathologyComposition.html)
proof of concept, which builds on the EU Laboratory Report.

- **Referral and specimen:** why the specimen was sent and the test
  requested, and the specimen itself: type, collection and receipt. These open
  the report in the same way as the genomic report below, so pathology and
  genomic reports start alike. They are not in the proof of concept yet, and
  the Specimen section's code is still to be agreed.
- **Surgical pathology:** the pathologist's narrative report, under the
  headings clinicians already know: clinical history, site of origin, gross
  description, microscopic observation and final diagnosis. The headings use
  the internationally agreed LOINC codes (NAACCR Volume V), also used in the US.
- **Synoptic report:** the dataset items (histology, grade, tumour size, TNM
  stage and tumour markers) as a readable table, following the RCPath datasets.
- **Comments:** the laboratory's comments and advice.

The EU standard explicitly leaves out **histopathology**, so all but the
comments are NHS additions for now. The clinical history heading overlaps with
the referral; whether it stays under surgical pathology is still to be agreed. The proof of concept is not endorsed by NHS England or
HL7; it shows how the gap could be filled.

Pathology's **discrete results**, such as a full blood count, are different:
they are structured data first, with little narrative. They are covered in
[results](#pathology-discrete-results-structured-from-the-start) above.

### Genomics (UGR)

![Genomic report: the narrative sections](images/eu-genomics-report-composition.svg)

The example follows the NW Genomics
[Composition Genomic Report](https://nw-gmsa.github.io/en/StructureDefinition-Composition-GenomicReport.html),
which sets out the report in the order recommended by the ACGS: the referral
and the specimen, the headline result shown first, the variant table, results
from other laboratories, the interpretation, recommendations, and the method
and its limitations.

The EU standard also leaves out **medical genetics**, so the genomic sections
are NHS additions. The NW guide codes most sections in LOINC, with its own codes
where LOINC has none. Its Specimen section uses a SNOMED CT code, which is to be
reviewed.

### The narrative in HL7 v2

#### How the narrative travels today

In the NHS, reports reach EPRs and shared care records as HL7 v2 `ORU_R01`
messages. The narrative is usually in one of two forms:

- **A PDF document**, in an `OBX` of type `ED` (encapsulated data).
- **Plain text**, in `OBX` segments of type `TX` or `ST`, often one segment per
  line of the printed report.

Neither form tells the receiver where one section ends and the next begins. A
PDF is a sealed container, and as the attested report it can't safely be taken
apart (see [Chapter 14](14-SharedCareRecordsAndSPR.md#the-three-questions-in-railway-terms)).
Text lines have headings only as words in capitals, which a receiver would have
to guess at. Neither can fill a Composition's sections reliably.

**Example 1: a cancer pathology report as a PDF (today).** The examples in this
chapter are shortened, use fictitious patients, and are based on the cancer
pathology report above.

```
MSH|^~\&|LIMS|RBV|ROX|699X0|20261215103000+0000||ORU^R01^ORU_R01|PATH-261215-0001|T|2.5.1|||AL
PID|1||9990000026^^^NHS^NH||SALFORD^Ann^^^^^L||19580722|F
ORC|RE|EPR-26-41022^RBV|H26-04117^RBV||CM
OBR|1|EPR-26-41022^RBV|H26-04117^RBV|HIST^Histopathology^L|||20261210091500+0000|||||||||||||||20261215102500+0000||SP|F
OBX|1|ED|1054291000000102^Cellular pathology report^SNM3|1|^application^pdf^Base64^JVBERi0x...||||||F|||20261215102500+0000
```

**Example 2: the same report as text lines (today).** The headings are just
text. Nothing marks *Clinical history* as LOINC `22636-5`.

```
MSH|^~\&|LIMS|RBV|ROX|699X0|20261215103000+0000||ORU^R01^ORU_R01|PATH-261215-0002|T|2.5.1|||AL
PID|1||9990000026^^^NHS^NH||SALFORD^Ann^^^^^L||19580722|F
ORC|RE|EPR-26-41022^RBV|H26-04117^RBV||CM
OBR|1|EPR-26-41022^RBV|H26-04117^RBV|HIST^Histopathology^L|||20261210091500+0000|||||||||||||||20261215102500+0000||SP|F
OBX|1|TX|1054291000000102^Cellular pathology report^SNM3|1|CLINICAL HISTORY||||||F|||20261215102500+0000
OBX|2|TX|1054291000000102^Cellular pathology report^SNM3|1|Right hemicolectomy for caecal tumour.||||||F|||20261215102500+0000
OBX|3|TX|1054291000000102^Cellular pathology report^SNM3|1|||||||F|||20261215102500+0000
OBX|4|TX|1054291000000102^Cellular pathology report^SNM3|1|MACROSCOPY||||||F|||20261215102500+0000
OBX|5|TX|1054291000000102^Cellular pathology report^SNM3|1|Right hemicolectomy, 245 mm long. Ulcerated tumour||||||F|||20261215102500+0000
OBX|6|TX|1054291000000102^Cellular pathology report^SNM3|1|in the caecum, 42 mm in maximum dimension.||||||F|||20261215102500+0000
OBX|7|TX|1054291000000102^Cellular pathology report^SNM3|1|||||||F|||20261215102500+0000
OBX|8|TX|1054291000000102^Cellular pathology report^SNM3|1|MICROSCOPY||||||F|||20261215102500+0000
OBX|9|TX|1054291000000102^Cellular pathology report^SNM3|1|Moderately differentiated adenocarcinoma invading||||||F|||20261215102500+0000
OBX|10|TX|1054291000000102^Cellular pathology report^SNM3|1|through the muscularis propria into pericolic fat.||||||F|||20261215102500+0000
OBX|11|TX|1054291000000102^Cellular pathology report^SNM3|1|||||||F|||20261215102500+0000
OBX|12|TX|1054291000000102^Cellular pathology report^SNM3|1|CONCLUSION||||||F|||20261215102500+0000
OBX|13|TX|1054291000000102^Cellular pathology report^SNM3|1|Caecum, right hemicolectomy: adenocarcinoma, pT3 pN0 (0/18).||||||F|||20261215102500+0000
```

#### What would support a Composition: one OBX per section

To fill a Composition, the sender keeps sending text, but **codes each
section**: one or more `OBX` segments per section, each carrying the section's
code. This is a small step from Example 2. The text is the same; what changes
is that each piece now says which section it belongs to.

- **`OBX-3`** carries the section code (LOINC) and heading, which become
  `section.code` and `section.title`.
- **`OBX-4`**, the sub-ID, shows how sections nest: `1.1` to `1.5` sit under
  section `1`.
- **`OBX-5`** carries the section's narrative as text: `FT` (formatted text) or
  `ST` (a string). The integration engine wraps it in HTML to make
  `section.text`.

`FT` is preferred: a whole section fits in one `OBX`, and line breaks are kept
with the `\.br\` escape. `ST` is closer to how many systems send text today,
one line per `OBX`, but each value is short, so a section may take several
`OBX` segments with the same `OBX-3` and `OBX-4`, joined in order.

Senders that can produce HTML could instead use an `ED` with `TEXT^HTML`, as
the NW Genomics UGR feed does (see
[UGR Delivery: the HTML sections feed](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/UGRDelivery.md#the-html-sections-feed)).
That keeps richer layout such as tables, but text is simpler for most LIMS and
reporting systems to send. The section codes matter more than the format.

**Example 3: the same report, one FT per section (proposed).** Example 2's
text, with each section coded. The PDF can still travel as the last `OBX` for
EPRs that rely on it.

```
MSH|^~\&|LIMS|RBV|ROX|699X0|20261215103000+0000||ORU^R01^ORU_R01|PATH-261215-0003|T|2.5.1|||AL
PID|1||9990000026^^^NHS^NH||SALFORD^Ann^^^^^L||19580722|F
ORC|RE|EPR-26-41022^RBV|H26-04117^RBV||CM
OBR|1|EPR-26-41022^RBV|H26-04117^RBV|60567-5^Comprehensive pathology report panel^LN|||20261210091500+0000|||||||||||||||20261215102500+0000||SP|F
OBX|1|FT|11529-5^Surgical pathology study^LN|1|Surgical pathology||||||F|||20261215102500+0000
OBX|2|FT|22636-5^Clinical history^LN|1.1|Right hemicolectomy for caecal tumour.||||||F|||20261215102500+0000
OBX|3|FT|22633-2^Site of origin^LN|1.2|Caecum, with terminal ileum and appendix.||||||F|||20261215102500+0000
OBX|4|FT|22634-0^Gross description^LN|1.3|Right hemicolectomy, 245 mm long. Ulcerated tumour\.br\in the caecum, 42 mm in maximum dimension.||||||F|||20261215102500+0000
OBX|5|FT|22635-7^Microscopic observation^LN|1.4|Moderately differentiated adenocarcinoma invading\.br\through the muscularis propria into pericolic fat.||||||F|||20261215102500+0000
OBX|6|FT|22637-3^Final diagnosis^LN|1.5|Caecum, right hemicolectomy: adenocarcinoma, pT3 pN0 (0/18).||||||F|||20261215102500+0000
OBX|7|FT|60568-3^Pathology synoptic report^LN|2|Histology: Adenocarcinoma\.br\Maximum tumour size: 42 mm||||||F|||20261215102500+0000
OBX|8|FT|48767-8^Annotation comment^LN|3|Discussed at the colorectal MDT on 17 December.||||||F|||20261215102500+0000
OBX|9|ED|1054291000000102^Cellular pathology report^SNM3|4|^application^pdf^Base64^JVBERi0x...||||||F|||20261215102500+0000
```

**Example 4: the same report as ST lines, coded by section (proposed).** The
closest to Example 2: still one line per `OBX`, but every line carries its
section's code and sub-ID. The gross description and microscopic observation
each take two lines. The synoptic report and PDF are left out to keep it short.

```
MSH|^~\&|LIMS|RBV|ROX|699X0|20261215103000+0000||ORU^R01^ORU_R01|PATH-261215-0004|T|2.5.1|||AL
PID|1||9990000026^^^NHS^NH||SALFORD^Ann^^^^^L||19580722|F
ORC|RE|EPR-26-41022^RBV|H26-04117^RBV||CM
OBR|1|EPR-26-41022^RBV|H26-04117^RBV|60567-5^Comprehensive pathology report panel^LN|||20261210091500+0000|||||||||||||||20261215102500+0000||SP|F
OBX|1|ST|11529-5^Surgical pathology study^LN|1|Surgical pathology||||||F|||20261215102500+0000
OBX|2|ST|22636-5^Clinical history^LN|1.1|Right hemicolectomy for caecal tumour.||||||F|||20261215102500+0000
OBX|3|ST|22633-2^Site of origin^LN|1.2|Caecum, with terminal ileum and appendix.||||||F|||20261215102500+0000
OBX|4|ST|22634-0^Gross description^LN|1.3|Right hemicolectomy, 245 mm long. Ulcerated tumour||||||F|||20261215102500+0000
OBX|5|ST|22634-0^Gross description^LN|1.3|in the caecum, 42 mm in maximum dimension.||||||F|||20261215102500+0000
OBX|6|ST|22635-7^Microscopic observation^LN|1.4|Moderately differentiated adenocarcinoma invading||||||F|||20261215102500+0000
OBX|7|ST|22635-7^Microscopic observation^LN|1.4|through the muscularis propria into pericolic fat.||||||F|||20261215102500+0000
OBX|8|ST|22637-3^Final diagnosis^LN|1.5|Caecum, right hemicolectomy: adenocarcinoma, pT3 pN0 (0/18).||||||F|||20261215102500+0000
OBX|9|ST|48767-8^Annotation comment^LN|3|Discussed at the colorectal MDT on 17 December.||||||F|||20261215102500+0000
```

**Example 5: an imaging report in sections.** The same approach works for
imaging, using the HL7 Europe Imaging Report's section codes.

```
MSH|^~\&|RIS|RBV|ROX|699X0|20261216143000+0000||ORU^R01^ORU_R01|RAD-261216-0001|T|2.5.1|||AL
PID|1||9990000026^^^NHS^NH||SALFORD^Ann^^^^^L||19580722|F
OBR|1|EPR-26-41187^RBV|RAD26-7731^RBV|CTCAP^CT chest abdomen pelvis^L|||20261216110000+0000|||||||||||||||20261216142500+0000||CT|F
OBX|1|FT|55115-0^Order^LN|1|Staging, caecal adenocarcinoma.||||||F
OBX|2|FT|59776-5^Findings^LN|2|No liver lesions.\.br\No lung nodules.\.br\No enlarged nodes.||||||F
OBX|3|FT|19005-8^Impressions^LN|3|No evidence of metastatic disease.||||||F
```

#### From v2 to the Composition

| HL7 v2 `ORU_R01` | FHIR Document |
|---|---|
| `OBX-3` code (for example `22636-5^Clinical history^LN`) | `section.code` and `section.title` |
| `OBX-4` sub-ID (`1`, `1.1`, `1.2`) | Sections and the subsections nested inside them |
| `OBX-5` as `FT` | `section.text`: wrapped in HTML, with `\.br\` becoming a line break |
| Several `OBX-5` as `ST`, with the same `OBX-3` and `OBX-4` | `section.text`: the lines joined in order and wrapped in HTML |
| `OBX-5` as `ED` `TEXT^HTML` (alternative) | `section.text`, after checking it is valid FHIR narrative |
| `OBX` with the PDF (`ED` `application^pdf`) | The attested PDF, kept alongside the document |
| `OBR-4`, `OBR-25` | `Composition.type`, `Composition.status` |

The sections should come from the system where the report is written, the
LIMS or the reporting system, not be extracted from the PDF afterwards.

### Reports built in layers

#### Archetypes on the sections

A section can also carry **entries**: the coded data behind its text, such as a
specimen, a variant or a TNM stage. Each kind of entry is defined once, as an
**archetype** ([Chapter 25](25-InformaticsModels.md#archetypes)): a FHIR profile
or an openEHR archetype for one clinical concept. The structured data is also
gathered on a `DiagnosticReport` paired with the Composition, which is what the
SPR's Patient Data Manager holds.

So a report is built in layers:

1. **The base composition**, from the HL7 Europe standard: the header, the
   rules for sections, and the comments section.
2. **The sections**, described above, each with an agreed code, heading and
   narrative.
3. **The archetypes**, attached to each section, saying what its entries are.

The same archetype can be reused across reports: the specimen in a genomic
report and in a cancer pathology report is the same concept. The diagrams below
show the sections on the left and the archetypes of their entries on the right.
FHIR profiles are named for every entry; openEHR archetypes (from the
[openEHR CKM](https://ckm.openehr.org/ckm/), shown without the `openEHR-EHR-`
prefix) only where there is a clear match. The rest are still to be mapped.

#### Imaging: the EU Imaging Report

![Imaging Report: each section and the archetypes of its entries](images/imaging-report-archetypes.svg)

The HL7 Europe Imaging Report defines entries for its sections: the imaging
study, the order, the acquisition and radiation dose, the earlier studies
compared with, the imaging findings and key images, the conclusion,
recommendations and who was told. As with the narrative, this is not yet
specified for NIR.

**The history section is shown as text only.** The EU standard allows it to
carry the patient's problems, implants, medication and vital signs as
structured entries. But that is what the
[Patient Summary](27-HealthRecordModels.md#the-international-patient-summary) is for. Where a Patient
Summary is available, the imaging report doesn't need to repeat it: a short
text summary of the history relevant to the study is enough, and the detail
stays in one place. This is a proposed simplification for the NHS, not part of
the EU standard.

#### Cancer pathology: the Cancer Pathology Report

![Cancer Pathology Report: each section and the archetypes of its entries](images/cancer-pathology-archetypes.svg)

In the [Cancer Pathology Report](https://kevinmayfield.github.io/CancerPathologyReport/en/StructureDefinition-CancerPathologyComposition.html)
proof of concept, the surgical pathology narrative has only two entries: the
specimen (site of origin) and the primary cancer (final diagnosis). The
referral and specimen sections carry the same archetypes as in the genomic
report: the test request, the clinical indication and the specimen. The coded
data sits in the **synoptic report**: histology, grade, tumour size, TNM stage
and tumour markers, the COSD Pathology items that already go to the National
Disease Registration Service. The narrative and the synoptic report describe
the same findings, one for people and one for systems.

#### Genomics: the NW Genomics Genomic Report

![Genomic Report: each section and the archetypes of its entries](images/genomic-report-archetypes.svg)

Most of the genomic report's archetypes are genomic: variants, genotypes,
haplotypes and their diagnostic and therapeutic implications, from NW profiles
that follow the international
[HL7 Genomics Reporting](https://hl7.org/fhir/uv/genomics-reporting/) standard,
as proposed in [UGR Delivery](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/UGRDelivery.md). Only the general concepts
(the request, the clinical indication, the specimen, other laboratory results)
have a clear openEHR match today.

#### Structured data in HL7 v2: results alongside the narrative

Above, each section's narrative travelled as its own coded `OBX`. The
structured data travels in the same message, next to the narrative it belongs
to. Most of it already has a place in HL7 v2:

- **The test request** is the order itself: `ORC` and `OBR`, with the reason
  for the test in `OBR-31`. These become the Referral section's entries.
- **The specimen** is the `SPM` segment, which becomes the Specimen section's
  entry.
- **Coded results** are `OBX` segments of type `CWE` or `NM`. They use the
  sub-ID of the section they belong to, one level down: `4.1` to `4.6` are the
  entries of section `4`, the synoptic report.

A receiver that only wants the narrative can ignore the coded `OBX` segments.
A receiver that wants the data reads them, and uses the sub-ID to know which
section they belong to.

**Example 6: the cancer pathology report, narrative and structured data
together (proposed).** Example 3 with the Referral and Specimen sections added,
and the synoptic report's coded results. Each narrative section (`FT`) is
followed by its coded results. The Specimen section's code is local until one
is agreed, and the TNM values are shown as local codes until a code system
(SNOMED CT or UICC) is agreed.

```
MSH|^~\&|LIMS|RBV|ROX|699X0|20261215103000+0000||ORU^R01^ORU_R01|PATH-261215-0006|T|2.5.1|||AL
PID|1||9990000026^^^NHS^NH||SALFORD^Ann^^^^^L||19580722|F
ORC|RE|EPR-26-41022^RBV|H26-04117^RBV||CM
OBR|1|EPR-26-41022^RBV|H26-04117^RBV|60567-5^Comprehensive pathology report panel^LN|||20261210091500+0000|||||||||||||||20261215102500+0000||SP|F||||||C18.0^Malignant neoplasm of caecum^I10
OBX|1|FT|42349-1^Reason for referral^LN|1|Right hemicolectomy for caecal tumour. Histology requested.||||||F|||20261215102500+0000
OBX|2|FT|SPECIMEN^Specimen^L|2|Right hemicolectomy, received in formalin on 10 December.||||||F|||20261215102500+0000
OBX|3|FT|11529-5^Surgical pathology study^LN|3|Surgical pathology||||||F|||20261215102500+0000
OBX|4|FT|22636-5^Clinical history^LN|3.1|Right hemicolectomy for caecal tumour.||||||F|||20261215102500+0000
OBX|5|FT|22633-2^Site of origin^LN|3.2|Caecum, with terminal ileum and appendix.||||||F|||20261215102500+0000
OBX|6|FT|22634-0^Gross description^LN|3.3|Right hemicolectomy, 245 mm long. Ulcerated tumour\.br\in the caecum, 42 mm in maximum dimension.||||||F|||20261215102500+0000
OBX|7|FT|22635-7^Microscopic observation^LN|3.4|Moderately differentiated adenocarcinoma invading\.br\through the muscularis propria into pericolic fat.||||||F|||20261215102500+0000
OBX|8|FT|22637-3^Final diagnosis^LN|3.5|Caecum, right hemicolectomy: adenocarcinoma, pT3 pN0 (0/18).||||||F|||20261215102500+0000
OBX|9|FT|60568-3^Pathology synoptic report^LN|4|Site: Caecum\.br\Histology: Adenocarcinoma\.br\Maximum tumour size: 42 mm\.br\TNM: pT3 pN0||||||F|||20261215102500+0000
OBX|10|CWE|21855-2^Primary site Cancer^LN|4.1|C18.0^Caecum^ICDO3||||||F|||20261215102500+0000
OBX|11|CWE|31205-8^Histology ICD-O-3 Cancer^LN|4.2|8140^Adenocarcinoma, NOS^ICDO3||||||F|||20261215102500+0000
OBX|12|CWE|31206-6^Behavior ICD-O-3 Cancer^LN|4.3|3^Malignant, primary site^ICDO3||||||F|||20261215102500+0000
OBX|13|NM|33728-7^Size.maximum dimension in Tumor^LN|4.4|42|mm^millimetre^UCUM|||||F|||20261215102500+0000
OBX|14|CWE|21899-0^Primary tumor.pathology Cancer^LN|4.5|pT3^pT3^L||||||F|||20261215102500+0000
OBX|15|CWE|21900-6^Regional lymph nodes.pathology Cancer^LN|4.6|pN0^pN0^L||||||F|||20261215102500+0000
OBX|16|FT|48767-8^Annotation comment^LN|5|Discussed at the colorectal MDT on 17 December.||||||F|||20261215102500+0000
OBX|17|ED|1054291000000102^Cellular pathology report^SNM3|6|^application^pdf^Base64^JVBERi0x...||||||F|||20261215102500+0000
SPM|1|H26-04117-A&RBV||119376003^Tissue specimen^SNM3|||65801008^Excision^SNM3|32713005^Cecum structure^SNM3|||||||||20261210091500+0000|20261210143000+0000
```

**Example 7: genomics, a variant alongside the variant table (proposed).** The
same pattern in a genomic report: the Results section's narrative (`4`),
followed by one variant (`4.1`) as the group of coded `OBX` segments already
used in NW Genomics reports (see
[Narrative Reports and Discrete Results](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/proposals/NarrativeAndDiscreteResults.md)).
Only the `OBX` segments are shown.

```
OBX|1|FT|51968-6^Discrete variation analysis overall interpretation^LN|3|EGFR T790M resistance variant detected.||||||F|||20261110160000+0000
OBX|2|FT|69548-6^Genetic variant assessment^LN|4|EGFR c.2369C>T p.(Thr790Met), somatic, variant allele frequency 0.42%||||||F|||20261110160000+0000
OBX|3|CWE|69548-6^Genetic variant assessment^LN|4.1|LA9633-4^Present^LN||||||F|||20261110160000+0000
OBX|4|CWE|48018-6^Gene studied [ID]^LN|4.1|HGNC:3236^EGFR^HGNC||||||F|||20261110160000+0000
OBX|5|CWE|48002-0^Genomic source class [Type]^LN|4.1|LA6684-0^Somatic^LN||||||F|||20261110160000+0000
OBX|6|CWE|48004-6^DNA change (c.HGVS)^LN|4.1|NM_005228.5:c.2369C>T^^HGVS.c||||||F|||20261110160000+0000
OBX|7|CWE|48005-3^Amino acid change (pHGVS)^LN|4.1|NP_005219.2:p.(Thr790Met)^^HGVS.p||||||F|||20261110160000+0000
OBX|8|NM|81258-6^Sample variant allelic frequency [NFr]^LN|4.1|.0042|decimal|||||F|||20261110160000+0000
```

**Discrete results don't change.** A full blood count already travels as
coded `OBX` segments of type `NM`, grouped by the `OBR`. Each becomes an entry
of its specialty's section, and the narrative is generated from them.

| HL7 v2 `ORU_R01` | FHIR Document |
|---|---|
| `ORC`, `OBR` (with `OBR-31`, the reason for the test) | Referral section entries: `ServiceRequest`, and `Condition` for the reason |
| `SPM` | Specimen section entry: `Specimen` |
| A coded `OBX` (`CWE`, `NM`) with a sub-ID under a section (`4.1`) | That section's `entry`: an `Observation` |
| The coded `OBX` segments together, with the `OBR` | The paired `DiagnosticReport` and its `result` list |
| The narrative `OBX` segments (`FT`, `ST`) | `section.text`, as above |

#### What the layers give us

- **The narrative works without the archetypes.** A sender can start with coded
  sections and text, and add entries later.
- **The archetypes make the data reusable.** Entries defined once can be reused
  by other reports, by the SPR's Patient Data Manager and by registries such as
  NDRS, without reading the text.
- **Shared archetypes keep reports consistent.** A specimen, a diagnosis or a
  laboratory result means the same thing in every report that uses it.

## Summary

- A diagnostic test has three informatics models: the order entry form (template), the results
  (archetypes) and the report (composition). Pathology, genomics and imaging share them.
- The form is the data contract between the requester and the service. Defined once, as a FHIR
  Questionnaire or openEHR template, it can be pre-populated and extracted into the wagons. An
  electronic form carries the identifiers a paper form can't.
- Imaging requests are built around the clinical question, because IR(ME)R requires enough
  medical data to justify the exposure.
- Results are archetypes, defined once and reused: the same specimen, diagnosis or result in
  every report.
- Reports are compositions: readable sections under clinical headings first, with structured
  entries added in steps. The narrative needs to arrive in coded sections, not as one PDF.
- Histopathology and genomics are outside the current EU laboratory standard; the Cancer Pathology
  Report and NW Genomics Genomic Report show how the gaps could be filled. Imaging is the least
  settled nationally.

## Worked examples

Notebooks that work through this chapter's ideas, shown with their saved outputs:

- [Notebook 11: Order entry forms: from a Questionnaire to a FHIR O21 order](notebooks/11-order-entry-forms-questionnaire-to-fhir-o21.ipynb)
- [Notebook 06: From FHIR Messages to an EU Laboratory Report FHIR Document](notebooks/06-eu-laboratory-report-fhir-document.ipynb)

## Further reading

- [Chapter 25: Informatics Models](25-InformaticsModels.md): templates, archetypes and compositions in general
- [Chapter 27: Health Record Informatics Models](27-HealthRecordModels.md): the same models for the patient summary and the discharge report
- [Chapter 28: Cancer Record Informatics Models](28-CancerRecordModels.md): a cancer record, the start of an analysis using mCODE
- [Chapter 16: EU Reports and the NHS England Single Patient Record](16-EUReportsAndSPR.md): how these reports reach the SPR
- [Chapter 8: Core Data Model](08-CoreDataModel.md): the wagons the form is loaded into
- [Chapter 5: Analysis Patterns](05-ProcessModels.md): the closed loop the three models follow
- NW Genomics Implementation Guide: [Genomic Test Order](https://nw-gmsa.github.io/en/StructureDefinition-GenomicTestOrder.html), the [Genomic Test Order questionnaire](https://nw-gmsa.github.io/en/Questionnaire-GenomicTestOrder.html) and the [Composition Genomic Report](https://nw-gmsa.github.io/en/StructureDefinition-Composition-GenomicReport.html)
- HL7 FHIR Structured Data Capture: [form population](https://build.fhir.org/ig/HL7/sdc/en/populate.html) and [form data extraction](https://build.fhir.org/ig/HL7/sdc/en/extraction.html)
- [HL7 Europe Imaging Report](https://hl7.eu/fhir/imaging/1.0.0-ballot/en/index.html) (1.0.0 ballot) and [HL7 Europe Laboratory Report](https://build.fhir.org/ig/hl7-eu/laboratory/) (continuous build)
- [Cancer Pathology Report](https://kevinmayfield.github.io/CancerPathologyReport/en/) (proof of concept) and [HL7 Genomics Reporting](https://hl7.org/fhir/uv/genomics-reporting/)
- [Guidance to the Ionising Radiation (Medical Exposure) Regulations 2017](https://www.gov.uk/government/publications/ionising-radiation-medical-exposure-regulations-2017-guidance/guidance-to-the-ionising-radiation-medical-exposure-regulations-2017), Department of Health and Social Care
- [EU Health Data API](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/index.html)
