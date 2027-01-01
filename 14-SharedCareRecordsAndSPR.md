# Regional Shared Care Records and the Single Patient Record: Reports at the Depot

*From messages to documents: sending diagnostic reports to regional shared care records and the NHS Single Patient Record, including the Unified Genomic Record (UGR)*

[Chapter 1](01-DiagnosticRailNetwork.md) described diagnostic
data moving like trains on a rail network. Orders and reports are **message
trains** on the **running line**, travelling between hospitals, hubs and
labs while the work is in progress. Each train is pulled by a different
locomotive: **CSV** (steam), **HL7 v2** (diesel) or **FHIR** (electric). Its
wagons carry the payload: the patient, the specimen, the order and the
results, each labelled with the same codes whichever locomotive pulls it.

Chapter 1 also introduced the **depots and yards**: the Unified Genomic
Record (UGR), regional shared care records and, behind them, the NHS Single
Patient Record (SPR). Copies of reports leave the running line and are
delivered to the depots, where they are kept.

This chapter is about those depots, and what happens when a message train
arrives at one: how it is unloaded and converted into a form that can be
stored, found and read later. The depots it targets are **regional shared
care records** and the **NHS Single Patient Record**, including the
**Unified Genomic Record** for genomic reports.

## From running line to depot

### Messages move, depots keep

A message train is built for the journey. When an event happens, such as a
report being completed, the sender decides who receives it and sends it.
That is **messaging**, and it's what HL7 v2 (`ORU_R01`, `MDM_T02`), CSV
feeds and FHIR messages do. It works well for the running line, and it's how
reports are written back into the requesting hospital's systems.

A depot has a different job. It holds data so that anyone authorised, such
as a GP, the treating trust, an MDT or the patient, can **find and retrieve**
it later, when they need it, without the sender knowing in advance who they
are. A train timetable doesn't help with that. The depot needs the load
unpacked, labelled and shelved.

### FHIR does both jobs

FHIR appears on both sides of the depot gate, and it's worth keeping the two
apart:

| | On the running line (locomotive) | At the depot (storage) |
|---|---|---|
| **What it is** | A FHIR message (a `Bundle` with a `MessageHeader`) or a transaction `Bundle`, such as an order sent to the Genomic Order Management Service | A **FHIR Document** (a `Bundle` with a `Composition`), or individual **FHIR resources** (`DiagnosticReport`, `Observation`) |
| **Who decides who sees it** | The sender | The reader, by searching the depot |
| **Alternatives** | HL7 v2 and CSV, on the same gauge | PDF with metadata, or CDA in older systems |
| **SPR equivalent** | Not in scope: the running line is regional | **National Record Locator (NRL)** for documents; **Patient Data Manager (PDM)** for data |

So the same report may travel to the depot pulled by an HL7 v2 locomotive,
and be stored there as a FHIR Document. Changing the locomotive at the depot
gate is the same job an integration engine already does on the running line:

![Change the locomotive, keep the wagons](images/data_train_locomotive_swap.svg)

*From [chapter 1](01-DiagnosticRailNetwork.md#steam-diesel-and-electric): a data train leaves a FHIR stretch, changes to an HL7 v2 locomotive at the integration engine and carries on with the same wagons.*

### Unloading at the depot gate

```mermaid
flowchart LR
    subgraph RL [Running line: message trains]
        V2["HL7 v2 train<br/>ORU_R01 / MDM_T02"]
        FM["FHIR train<br/>message or transaction"]
        CSV["CSV train"]
    end
    V2 --> G["Depot gate<br/>(integration engine)"]
    FM --> G
    CSV --> G
    subgraph DP [Depot: Single Patient Record]
        DS["Document siding<br/>FHIR Document or PDF<br/>found via NRL"]
        DA["Data siding<br/>coded DiagnosticReport<br/>and Observations, PDM"]
    end
    G -->|"the report as a whole"| DS
    G -->|"labelled wagons<br/>(LOINC, SNOMED CT)"| DA
```

At the gate the train is split two ways:

- **The document siding** keeps the report as a whole, as the clinician
  signed it off. That's what a reader opens when they want *the report*.
- **The data siding** keeps the individual labelled wagons: each coded
  result, stage or variant. That's what is searched, charted and used by
  decision support.

How easily the train can be unloaded depends on how it was loaded. If the
wagons already carry LOINC and SNOMED CT labels on the running line, for
example as coded `OBX` segments in HL7 v2 (see
[Narrative Reports and Discrete Results](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/proposals/NarrativeAndDiscreteResults.md)),
shunting them into the data siding is mechanical. If the train arrives
carrying only a PDF, there is nothing to shunt: the whole load goes into the
document siding, sealed.

### Marshalling the document train

Most shared care records today only have a document siding, so the train
that reaches them is a **document train**. At the depot gate, the
integration engine uncouples the wagons the depot needs from the message
train, whether it arrived behind a FHIR or an HL7 v2 locomotive, and
marshals them into one of three document trains.

The distinction matters: **messages come in, documents go out**. A message
train is built for the running line: an event has happened and the sender
is telling a known recipient about it. A document train is built for the
depot: the report is packaged so that anyone authorised can find and read it
later. The wagons may be the same, but the train is not.

![Marshalling the document train](images/document_train_marshalling.svg)

*FHIR and HL7 v2 message trains arrive at the marshalling yard and leave as one of three document trains for the shared care record. All three are pulled by the same locomotives.*

1. **PDF.** The report travels as a sealed PDF, with metadata on the
   outside: the patient, the type of report and the date. The PDF is either
   extracted from the message, where the HL7 v2 or FHIR message already
   carries one, or built from the attested content in the message (its
   text/HTML).
2. **HTML.** The report travels as a FHIR Document or CDA document: the
   same readable report, divided into standard sections, but with no
   structured clinical content, only the metadata. This relies on the HL7 v2
   or FHIR message carrying the report as text/HTML in the first place.
3. **HTML + structured.** The same document, plus structured clinical
   content: results labelled with LOINC, diagnoses with SNOMED CT. These are
   the same labels the wagons carried on the running line.

All three document trains are pulled by the same locomotives, the same
interactions used to send documents to a shared care record:

| Interaction | Standard |
|---|---|
| Provide and Register Document Set (ITI-41) | IHE XDS |
| Provide Document Bundle (ITI-65) | IHE MHD |
| `MDM_T02` | HL7 v2 |

A basic shared care record will tend to accept one of these. Many regional
shared care records accept all three formats. What changes between the three
trains is not the locomotive but the load: a sealed PDF container, a
**Composition** wagon with standard compartments, or a Composition wagon with
every item labelled.

### The Composition wagon

[Chapter 1](01-DiagnosticRailNetwork.md#tracking-the-wagons)
opened up the specimen wagon and the result wagon to show how each is
labelled. The HTML wagon can be opened up in the same way. We call it the
**Composition** wagon, after the name informatics uses for it: the FHIR
`Composition` (in CDA, the clinical document's structured body). Inside is
the human-readable report, divided into compartments: the same sections, in
the same order, whichever lab sent it.

![The Composition wagon](images/composition_wagon.svg)

*A genomic test report as a Composition wagon: a header carrying the patient, the requester, the laboratory and the clinical scientist who signed it off, then one compartment per section. The PDF still travels, in its own compartment.*

- **The header** is the metadata the depot files the document by. It also
  names the attester, the clinical scientist who authorised the report,
  which is what makes it a signed report rather than a message.
- **Each section** has a title, a code and the human-readable narrative the
  clinician reads. Option 2 stops here.
- **Option 3** adds the structured data behind each section: the variant
  results, the specimen, the interpretation. These are the labelled wagons
  from the running line, now carried inside the document.
- **The PDF stays on board.** The presented form section carries the
  existing PDF, so moving to a FHIR Document doesn't mean losing the report
  people already trust.

The content arrives in the message train and is repacked, not rewritten. In
HL7 v2, the narrative travels as text/HTML and the PDF as an encapsulated
attachment in `OBX-5`, alongside the coded results. At the depot gate they
are moved into the matching compartments of the Composition.

The sections shown are the proposed layout for the Genomic Test Report; see
[Chapter 29, 4.4: Clinical documents](29-InformaticsIssues.md#44-clinical-documents)
for that layout, and the same pattern for pathology and imaging reports.

### Assembling the document from the wagons

[Chapter 26](26-OrderEntryForm.md#from-the-form-to-the-wagons) showed the
order entry form being unloaded into wagons. At the depot gate the same
happens in reverse: the wagons that arrive on the report train are
assembled into one document, a FHIR `Composition` (or its CDA equivalent),
with a header and a section for each part of the report.

![Assembling the document from the wagons: the Patient, Encounter, PractitionerRole, ServiceRequest, Specimen, DiagnosticReport and Observation wagons from the report train fill the Composition's header (subject, encounter, author and attester) and its sections (Referral, Specimen, Result summary, Results, Interpretation, Presented form); the report text fills the narrative of the Result summary, Results and Interpretation sections, and a PDF, if sent, the Presented form. The document leaves for the shared care record with its metadata, by XDS ITI-41, MHD ITI-65 or HL7 v2 MDM_T02](images/document_from_wagons.svg)

*The reverse of [loading the wagons from the order form](26-OrderEntryForm.md#from-the-form-to-the-wagons). The sections follow the proposed Genomic Test Report layout.*

| Wagon (FHIR) | HL7 v2 (`ORU_R01`) | Fills in the document |
|---|---|---|
| `Patient` | `PID` | Header: `Composition.subject` |
| `Encounter` | `PV1` | Header: `Composition.encounter` |
| `PractitionerRole`, `Organization` | `OBR-32` (principal result interpreter), `ORC-12` | Header: `Composition.author`, `attester` (who signed it off), `custodian` |
| `ServiceRequest` | `ORC`, `OBR` | Referral section: why the test was done |
| `Specimen` | `SPM` | Specimen section |
| `DiagnosticReport` | `OBR` (status, conclusion) | Result summary section |
| `Observation` | `OBX` | Results and Interpretation sections: the structured entries |
| The report text | `OBX` (value type `FT`, or `ED` as text/HTML) | The narrative of the Result summary, Results and Interpretation sections |
| The report PDF, if sent | `OBX` (value type `ED`) | Presented form section |

The same mapping, seen as the work the integration engine does:

![From HL7 v2 message to FHIR Document: the segments of an ORU_R01 are mapped to FHIR resources, coded in SNOMED CT or LOINC and assembled into a FHIR Document, which is shared through the Single Patient Record](images/oru_r01_to_fhir_document.svg)

*HL7 v2 is one route to the document. The other is a FHIR API direct from the EPR: see the [Introduction](00-Introduction.md#the-hidden-plumbing-of-the-single-patient-record).*

Two things are worth noticing:

- **The header comes from the patient administration and workflow wagons;
  the sections come from the clinical ones.** The same identifiers that
  closed the loop on the running line (the NHS Number, the spell number, the
  order numbers) are what the depot files the document by.
- **The report text, not the PDF, becomes the readable report.** Where a
  laboratory sends its report as text (formatted text, or HTML) rather than
  only as a PDF, that text fills the narrative of the Result summary, Results
  and Interpretation sections. The PDF, if it is still sent, goes in the
  Presented form section.
- **Option 2 and option 3 use the same assembly.** For an HTML document
  (option 2), each section carries only its narrative, from the report text. For HTML plus
  structured content (option 3), the wagons themselves travel inside the
  sections as entries. Either way, the document's **metadata** (patient,
  document type, date, author) goes on the outside, as a `DocumentReference`
  for the registry: the NRL for the Single Patient Record, or an XDS registry
  for a regional shared care record.

That is the question the post below asks about laboratory and imaging
reports.

> **Railway analogy:** [Chapter 1: Depots and yards: where the UGR fits](01-DiagnosticRailNetwork.md#depots-and-yards-where-the-ugr-fits)

## Diagnostic Reports for Single Patient Record

*Originally posted on [LinkedIn](https://www.linkedin.com/feed/update/urn:li:activity:7534530039271534592/), December 2026.*

### Are laboratory and imaging reports next in line for the move from PDF to HTML?

![Are laboratory and imaging reports next in line for the move from PDF to HTML? Today, PDF reports are often unstructured, harder to navigate and offer limited opportunity for structured data. A potential next step is HTML reports: readable in a browser, with a standardised layout of sections and optional structured clinical data. The goal is richer, more usable information: key information visible at a glance, a consistent format across systems, and better decision-making.](images/spr_diagnostic_reports_pdf_to_html.jpg)

Something that isn't particularly public at present, but could become an
important part of the NHS Single Patient Record (SPR), is a move towards
HTML-based laboratory and imaging reports, potentially with optional
structured clinical data.

This would be similar to what happened with discharge summaries and
outpatient letters under the Secondary Care Transfer of Care programme.

The underlying technology isn't entirely new. It was previously known as
**Clinical Document Architecture (CDA)**, an HL7 v3 standard. The equivalent
approach in HL7 FHIR is called a **FHIR Document** – the format used by
Transfer of Care.

The technical details can get quite involved, but the basic concept is
relatively straightforward:

- Instead of sending a PDF, send a document that can be rendered as HTML.
- Divide the document into defined sections, rather like headings and paragraphs.
- Use standardised layouts so that important clinical information appears consistently and is easier to find.
- Optionally include structured clinical data alongside the human-readable document.

This isn't just about changing the file format. A standardised layout can
make a real difference to how clinicians consume information, particularly
when looking across multiple organisations and systems.

An example is the International Patient Summary (IPS), which uses a FHIR
Document and puts problems before allergies. This is also an approach
referenced in the NHS Single Patient Record context.

**But this raises some interesting questions for suppliers and the NHS:**

- Will suppliers still be allowed to send PDF reports, accompanied by structured report metadata?
- Will suppliers currently sending plain text reports simply be able to provide the HTML narrative component of a FHIR Document?
- Or will structured clinical content become mandatory, beyond the basic patient demographics and report metadata?

There is a potentially significant difference between mandating a
standardised human-readable document and mandating fully structured clinical
data.

The Transfer of Care experience may provide some clues as to how this will
evolve. It will be interesting to see whether laboratory and imaging
reporting follows a similar path.

### Follow-up from the discussion

I think we can build it, but it may be a mix: some HTML only, others with
structured data. The most difficult bit might be turning the feeds from PDF
to text/HTML. At present PDF is seen as the attested document, so it may get
some resistance. We've had some comments like this when we've mentioned
adding structured data.

Discharge summaries and the International Patient Summary are described as informatics models,
alongside the diagnostic reports, in
[Chapter 27: Health Record Informatics Models](27-HealthRecordModels.md).

## The three questions, in railway terms

The post's three questions are really about what condition the load is in
when it reaches the depot.

| Option | At the depot | What the reader gets |
|---|---|---|
| **PDF with structured report metadata** | A **sealed container with a waybill**. The depot knows what it is, whose it is and where it came from, so it can be found, but the contents can't be seen without opening it. Nothing inside can go to the data siding. | The report, exactly as signed, laid out however each lab chose |
| **HTML narrative of a FHIR Document** | The load **repacked into a Composition wagon with standard compartments** (sections). Every reader finds the findings, conclusion and recommendations in the same place, whichever lab sent it. The goods inside still aren't individually labelled. | A consistent, readable report across organisations |
| **Structured clinical content** | The Composition wagon, with **every item also labelled** with LOINC or SNOMED CT: the same labels the wagons carried on the running line. Items can be shunted to the data siding as well. | The readable report, plus results that can be searched, compared and used by decision support |

These are steps, not rivals. A lab can start by sending the standard
container, and add labelled items as its systems allow, without changing the
depot. That fits the follow-up point above: the depot will probably receive
a mix.

The hardest step is the first one. The sealed PDF is what the clinician
signed for, so it's trusted as the attested record. Repacking it, even into a
Composition wagon, can feel like tampering with the load. This is a
question of governance more than technology: agreeing that the FHIR Document,
generated from the same source as the PDF, is the attested report.

The gauge matters here too. Labels added at the depot gate are guesses. Labels
applied when the train is loaded, using the same diagnostic core agreed for
the running line, are facts. The more of the agreed content travels on the
message trains, the less work there is at every depot.

## The analogy at a glance

| Railway | Diagnostic data |
|---|---|
| Message train on the running line | HL7 v2, CSV or FHIR message carrying an order or report between providers |
| Depot or yard | A store that keeps data for later use: UGR, regional shared care records, the Single Patient Record |
| Depot gate | The integration engine converting incoming messages for storage |
| Marshalling yard | The integration engine re-forming a message as a PDF, HTML, or HTML and structured document |
| Document train | A report sent to a shared care record by XDS ITI-41, MHD ITI-65 or HL7 v2 `MDM_T02` |
| Document siding | Stored reports as documents (FHIR Document or PDF), found through the National Record Locator |
| Data siding | Stored coded results (`DiagnosticReport`, `Observation`), held by the Patient Data Manager |
| Sealed container with a waybill | A PDF report with structured metadata |
| Composition wagon, with compartments | A FHIR Document's `Composition`: the HTML narrative, divided into standard sections |
| Labelled items in the container | Structured, coded clinical content in the FHIR Document |
| The Composition wagon's compartments | The report's sections: title, code and narrative, with the PDF in the presented form section |

## References

1. [Chapter 1: Building a genomic (diagnostic) rail network](01-DiagnosticRailNetwork.md) - running lines, locomotives, wagons, and depots and yards
2. [Chapter 6: Practicalities - what each stage adds](06-Delivery.md#practicalities-what-each-stage-adds) - building data sharing on HL7 v2 rather than replacing it; and [Chapter 16](16-EUReportsAndSPR.md) for the SPR's NRL (documents) and PDM (data)
3. [HL7 International Patient Summary (IPS) Implementation Guide](https://hl7.org/fhir/uv/ips/en/)
4. [IHE Radiology Interactive Diagnostic Report (IDR)](https://build.fhir.org/ig/IHE/RAD.IDR/branches/PhaseIIUpdates/volume-1.html)
5. [FHIR Resource Access and FHIR Document Access](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/FHIRResourceAndDocumentAccess.md)
6. [Narrative Reports and Discrete Results](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/proposals/NarrativeAndDiscreteResults.md) - narrative reports alongside coded results in HL7 v2 and FHIR
7. [Clinical Document Display Guidance](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/ClinicalDocumentDisplayGuidance.md) - presentation of clinical documents and their sections
