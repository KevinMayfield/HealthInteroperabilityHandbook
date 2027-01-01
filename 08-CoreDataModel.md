# Core Data Model

*The wagons: Patient, Encounter, Service Request and Diagnostic Report, in HL7 v2 and FHIR*

<div class="alert alert-danger" role="alert">
Draft chapter. This is currently being elaborated and subject to change.
</div>

[Chapter 5](05-ProcessModels.md) is the timetable: who sends what to whom,
and when. This chapter is about what the trains carry: the **wagons**, and the
labels on them.

Before goods went by rail, the sender filled in a **consignment note**: who
the goods belonged to, which account to charge, a consignment number, what
was being sent and where to. Every wagon label, every invoice and every
delivery receipt quoted the same details, so a load could be traced from the
sending station to the receiving one, and the paperwork that came back could
be matched to the load that went out.

A diagnostic order is a consignment note. Whether it travels as HL7 v2 or
FHIR, through a regional hub or a national service, it has to answer the same
questions, and the report that comes back has to quote the same answers:

| Question | What the order carries |
|---|---|
| Who is the patient? | **NHS Number** and **Medical Record Number (MRN)** |
| Which period of care is this for? | **Hospital Provider Spell Number** |
| Which order is this? | **Order Placer Number**, and the laboratory's **Filler Order Number** |
| What is being asked for? | A **test code** |
| Who asked, and who should the report go to? | The **requester**: a health professional code and an ODS code |

Get these right and everything else in this handbook works: the hub can
route the order, the laboratory can accept it, and the report finds its way
back to the right patient, the right episode and the right order. Get them
wrong and people fill the gaps by hand.

Each of those questions is answered by one wagon. The same four wagons travel
on every order and report, whichever locomotive pulls them:

| Wagon | Answers | HL7 v2 | FHIR |
|---|---|---|---|
| [Patient](#the-patient-wagon) | Who is the patient? | `PID` | `Patient` |
| [Encounter](#the-encounter-wagon) | Which period of care? | `PV1` | `Encounter` |
| [Service Request](#the-service-request-wagon) | Which order, what test, who asked? | `ORC`, `OBR` (in `OML_O21`) | `ServiceRequest` |
| [Diagnostic Report](#the-diagnostic-report-wagon) | Which order does this answer, and what is the result? | `OBR`, `OBX` (in `ORU_R01`) | `DiagnosticReport`, `Observation` |

Other wagons are opened up elsewhere in the handbook: the
[specimen wagon](11-TrackingTheWagons.md#the-specimen-wagon), the
[result wagon](01-DiagnosticRailNetwork.md#steam-diesel-and-electric) and the
[Composition wagon](14-SharedCareRecordsAndSPR.md#the-composition-wagon) that
carries a report as a document.

> **Railway analogy:** [Chapter 1: Steam, diesel and electric](01-DiagnosticRailNetwork.md#steam-diesel-and-electric) (the identifiers are part of the gauge) and [Private owners, public rules](01-DiagnosticRailNetwork.md#private-owners-public-rules)

## The data contract

### Questionnaires and templates as the data model

We captured **what data** each use case needs on the information branch. We
needed to agree it with clinicians and laboratory staff without first
choosing a wire format, so we used **FHIR Questionnaires**. We also used
**openEHR templates**, which serve just as well. What matters is that the
model is computable and independent of the wire format.

The core order is the
[Genomic Test Order](https://nw-gmsa.github.io/en/Questionnaire-GenomicTestOrder.html)
questionnaire: patient, hospital spell, specimen and workflow. Each test type
adds its own **Ask At Order Entry** questionnaire, for example for whole
genome sequencing, haemato-oncology or HLA testing for transplant. Reports
follow the same pattern.

A FHIR Questionnaire or an openEHR template is essentially a data model in
**first normal form**: a flat list of data items, each with a definition, a
data type and a code binding, with no decision yet about how the items are
grouped into resources, segments or messages. Later work mapped those items
onto existing models in both FHIR and HL7 v2. For example, Ask At Order Entry
answers travel as `OBX` segments in `OML_O21`, and as Observations
referenced from `ServiceRequest.supportingInfo` in FHIR. The questionnaire
is the data contract; v2 and FHIR are ways of carrying it.
How the form is built, pre-populated and turned into an order is in
[Chapter 26: Diagnostic Informatics Models](26-OrderEntryForm.md).

### What the hospitals actually asked for

The data requirements came from working directly with the NHS Trusts (the
Order Placers) and the laboratories (the Order Fillers). We often treated the
result as a **data contract**: a joint data model agreed between placer and
filler, an idea taken from data engineering (Data Mesh and Data Contracts).

When Trusts and laboratories set out what they needed, they asked for the
identifiers that make data reliable. **UK Core defines only the NHS Number;
it has no Medical Record Number, spell or order identifiers.** So the
requirements pushed changes into our FHIR profiles as well as our HL7 v2
specification:

| Data element | HL7 v2 | FHIR change |
| --- | --- | --- |
| Medical Record Number | `PID-3` | Added to our Patient profile. In both standards the assigning authority became near mandatory. |
| Account Number (Hospital Spell) | `PV1-19` | Added to Encounter, and highly recommended in other resources as an identifier reference. |
| Order Placer Number | `ORC-2` / `OBR-2` | Profiled in ServiceRequest, and used as an identifier reference elsewhere. |
| Test codes | `OBR-4` | Standardised to a national code system in both standards. |

> **A note on Account Number.** Our use of the Account Number is not about
> billing, as it would be in many other healthcare systems. Following the
> HSCIC ITK HL7 v2 Interoperability Message Specifications, we carry it in
> `PV1-19` as an **episode identifier**: the NHS Data Dictionary Hospital
> Provider Spell, which groups the orders, results and reports that belong to
> one hospital stay or episode of care. It is not the `PID-18` Patient Account
> Number used for billing.

That contradicts a common argument for leaving HL7 v2: that v2 produces poor
data quality. Data quality turned out to be a matter of what the contract
required, not of the syntax.

Coding followed the same pattern. The demand for SNOMED CT and LOINC is
strongest where a message crosses a boundary, between organisations or
between bounded contexts, because the consumer on the other side cannot
interpret a local code. In the English NHS, national coding standards have
mostly been demanded from above, and adoption has been low. Here the
requirement came from the consumers themselves, because they needed it to
communicate.

## Use what is available

For implementation we tended to go with **what was already available**,
especially if it was based on a standard. We did not ask any system to
change its interface where it already had a workable one:

- **NHS Trusts** mostly send their own local flavour of `ORM_O01`. The Trust Integration Engine converts it to the NW standard `OML_O21`.
- **Our LIMS** each keep their own HL7 v2 flavour. Our Regional Orchestration Exchange (ROX) converts between that and the NW standard.
- **Analysers and analytic services** use whatever they support: ASTM from the Cepheid analyser, FHIR from the Omics DSS analytic service, FHIR plus CSV to a sub-contracted LIMS.
- **Paper orders** from North East and Yorkshire Trusts are keyed into a LIMS. A daily CSV export is converted into a FHIR message.

The data model stays the same in each case. Only the carrier changes.

## A core data model, built use case by use case

We did not design a complete model up front. We worked **use case by use
case**. Commonality soon appeared: patient, hospital spell, order, specimen
and report were the same in every use case. That common core started to form
the **Core Data Model**: what integration patterns call a
[Canonical Data Model](#the-integration-pattern-why-the-other-patterns-stay-simple).

The baseline changed over time:

```mermaid
flowchart LR
    subgraph Start["At the start"]
        direction TB
        S1["FHIR UK Core"]
        S2["NHS England / DHCW Wales<br/>HL7 v2 standards"]
    end
    subgraph Now["Now"]
        direction TB
        N1["HL7 Europe Core (EU Core)"]
        N2["HL7 Europe Laboratory Report"]
        N3["NHS HL7 v2 modelling<br/>on top"]
    end
    CM["NW Core Data Model<br/>one definition for<br/>HL7 v2.5.1 and FHIR R4"]
    S1 -- "replaced by" --> N1
    S1 -- "replaced by" --> N2
    S2 -- "kept" --> N3
    N1 --> CM
    N2 --> CM
    N3 --> CM
```

- **At the start** the model was based on **FHIR UK Core** plus the **NHS England or Wales HL7 v2 standards**: the NHS England ADT specification for `PID` and `PV1`, and the DHCW `ORU_R01` guide for `ORC`, `OBR`, `OBX` and `SPM`.
- **Over time UK Core was swapped out** for **HL7 Europe Core** and the [HL7 Europe Laboratory Report](https://hl7.eu/fhir/laboratory/), because they matched our use cases better. We still validate against UK Core.
- **The NHS HL7 v2 modelling was added on top**, so the v2 and FHIR definitions describe the same data.

In the layers NHS England uses for its [DAPB4121](https://digital.nhs.uk/data-and-information/information-standards/governance/latest-activity/standards-and-collections/dapb4121-canonical-data-model-cdm#layers-of-cdm)
model, the NW Genomics FHIR IG is a **physical** model: FHIR profiles built on
[HL7 Europe Base and Core](https://hl7.eu/fhir/base/2.0.1/index.html), which is itself the physical model for the
EHDS logical models. The **logical** layer is mostly reused: the EHDS logical models for clinical content, and the
NHS Data Dictionary for identifiers and code sets. NW adds logical models only for genomic orders, referrals and
reports, where the domain goes further than EHDS. That is why swapping UK Core for HL7 Europe Core didn't change
what was agreed with the Trusts: only the physical base changed (see
[Chapter 20: Layered models](20-DataEngineeringPatterns.md#layered-models-conceptual-logical-and-physical)).

### The integration pattern: why the other patterns stay simple

In integration terms, the core data model is pattern 6 of the
[Regional Orchestration Exchange's patterns](07-ImplementationPatterns.md#how-it-works-fifteen-proven-patterns).

Enterprise Integration Patterns calls it a
[Canonical Data Model](https://www.enterpriseintegrationpatterns.com/patterns/messaging/CanonicalDataModel.html):
one shared data model that every system translates to and from. It does not belong to any one
EPR or LIMS.

> **Note: this is not the FDP Canonical Data Model.** NHS England also uses the term Canonical Data
> Model, for the model of its Federated Data Platform (FDP), and for the information standard DAPB4121.
> The FDP model is an analytic model, used downstream. The model here is operational, used between
> organisations, which is why this handbook calls it the **Core Data Model**. Which Canonical Data Model is
> meant, and where the operational models sit beneath a national standard, is discussed in
> [Annex B](AnnexB-FDPCanonicalDataModel.md#which-canonical-data-model). How the models hold identifiers and
> codes is compared in [Annex A](AnnexA-IdentifiersAndCodes.md).

![Canonical Data Model](images/rie-canonical.svg)

The ROX's canonical model is the [NW Genomics FHIR Implementation Guide](https://nw-gmsa.github.io/).
It defines each requirement once, as a FHIR profile, and applies it to HL7 v2, FHIR and IHE XDS.
It conforms to:

- HL7 Europe Laboratory Report (the EU laboratory report standard, and the route to European
  Health Data Space conformance)
- HL7 FHIR Genomics Reporting
- NHS England Genomics FHIR Implementation Guide and the Genomics Master Dataset
- NHS Data Dictionary
- HL7 UK Core

Local LIMS are converted to the canonical model by translators in the ROX. NHS Trust systems are
converted by their existing TIEs, which their own teams already maintain. With N laboratories and
M Trusts, this needs **N + M** translations rather than **N × M** point-to-point interfaces.

> **Railway analogy:** [Chapter 1: Steam, diesel and electric](01-DiagnosticRailNetwork.md#steam-diesel-and-electric)

### Why we moved to the EU Laboratory Report

With the workflow and identifiers in place, we turned to semantic content:
clinical coding for specimen type (`SPM-4`, `Specimen.type`), body site and
similar elements. Four things moved us from UK Core to the European models:

1. **Stronger definitions.** In UK Core these elements were often generic or loosely defined. UK Core is a general-purpose base for England, not a laboratory model. The EU Laboratory Report is built for exactly our domain: order, specimen, results and report, with clear definitions and bindings.
2. **Direction of travel in England.** Pathology and genomics in NHS England were already favouring the EU Laboratory Report.
3. **Our European partners.** Hospitals in Ireland and Norway send us tests (LAB-1 and LAB-3), and an analytic supplier in Germany interprets variants for us (LAB-4 and LAB-5). These exchanges cross national boundaries, and the UK is not in the EU. For now the practical option is HL7 v2 that follows European Health Data Space (EHDS) semantics. We expect the German supplier already supports the HL7 v2.5.1 Lab Results Interface (LRI) because it integrates with Epic, so an NW standard built on LRI and EHDS definitions should need little new work on their side.
4. **It fits the aggregate.** The EU Laboratory Report describes the same aggregate we assemble along the workflow (see [Chapter 25: assembling the aggregate](25-InformaticsModels.md#assembling-the-aggregate-from-many-messages)), so it gives us a ready-made output format for it.

We also separate **core** and **domain** semantics. Core semantics, such as
identifiers, specimen, body site and report status, are shared across all
diagnostic services and are agreed first; the EU models supply most of them.
Domain semantics, here the detailed genomic model, are worked out within the
genomics domain and adopted at their own pace. An external EHR may only want
to know that the patient has a variant (an `OBX` or Observation) and so may
have a condition (a `DG1` or Condition), coded in SNOMED CT, not a detailed
LOINC-encoded genomic report.

### Backporting from FHIR to HL7 v2

The definitions now live in the FHIR profiles, based on EU Core and the EU
Laboratory Report. We **backported** them to HL7 v2, so both standards share
one definition, rather than maintaining a separate v2 specification that
drifts away from the FHIR one.

Language mattered here. Non-technical project staff used the HL7 v2 field
names ("Specimen Type"). Developers used either the v2 location (`SPM-4`) or
the FHIR path (`Specimen.type`). We settled on the **v2 field name as the
ubiquitous language** of the project, and attached the FHIR definition to it.

We published the model as one
[FHIR Implementation Guide](https://nw-gmsa.github.io/en/index.html), built
with the HL7 FHIR IG Publisher, that includes the
[HL7 v2.5.1 specification](https://nw-gmsa.github.io/en/hl7v2.html):

- **Fields defined by FHIR profiles.** Each v2 field links to the FHIR profile that defines it. A Trust developer reading `PV1-19` and a FHIR developer reading `Encounter.identifier` reach the same page and the same definition.
- **Identifier mappings.** Each identifier profile carries the NHS Data Dictionary definition and a mapping between the two standards: `CX.1` to `Identifier.value`, `CX.4` to `Identifier.assigner`, and `CX.5` to `Identifier.type`.
- **Shared terminology.** Code systems, value sets and maps to LIMS local codes are FHIR `CodeSystem`, `ValueSet` and `ConceptMap` resources, used by both standards.
- **Mirrored messages.** `OML_O21` and `ORU_R01` each have a FHIR `MessageDefinition` that mirrors the v2 structure, so we can convert in both directions.
- **Published conversions.** Each segment links to the matching ConceptMap in the [HL7 v2-to-FHIR Implementation Guide](https://build.fhir.org/ig/HL7/v2-to-fhir/index.html): `PID` to Patient, `ORC` to ServiceRequest, `OBR` to ServiceRequest or DiagnosticReport, `SPM` to Specimen.

Because a v2 message converts to FHIR using published maps, the FHIR
Validator can also check a v2 message against our profiles, including UK
Core. The v2 specification is versioned, packaged and published in the same
way as the FHIR one.

### Forward porting: IHE LTW identifiers into FHIR

Backporting only works in one direction for one kind of content. The EU
models are strong on **clinical content**: what a specimen, a result or a
report means. They say very little about **workflow**: how an order is
identified, who is responsible for it, and how a report finds its way back
to the order that asked for it. HL7 v2 and IHE LTW have modelled that for
decades.

So the gauge was agreed in both directions:

| What | Strongest source | Direction | Where it ends up |
| --- | --- | --- | --- |
| Clinical content: specimen, results, report | FHIR: EU Core and the EU Laboratory Report | **Backported** to HL7 v2 | v2 fields defined by FHIR profiles |
| Workflow identifiers | HL7 v2 and IHE LTW | **Forward ported** to FHIR | FHIR Identifier profiles |
| Process model: actors, transactions, order types and status | IHE LTW | **Forward ported** to FHIR | FHIR profiles, `MessageDefinition`s and `Task` |

```mermaid
flowchart LR
    EU["FHIR<br/>EU Core, EU Laboratory Report<br/>(clinical content)"]
    LTW["HL7 v2 and IHE LTW<br/>(identifiers, process)"]
    CDM["One canonical model<br/>NW Genomics FHIR IG<br/>with its HL7 v2 specification"]
    EU -- "backport content" --> CDM
    LTW -- "forward port identifiers and process" --> CDM
    CDM -- "HL7 v2.5.1" --> V2["OML_O21 / ORU_R01"]
    CDM -- "FHIR" --> FHIR["FHIR Messaging, Documents,<br/>Workflow (Task)"]
```

#### Identifiers

The workflow identifiers in
[Closing the loop](#closing-the-loop-identifiers) are not
defined by UK Core (apart from the NHS Number) or by the EU Laboratory Report.
HL7 v2 already defines them precisely, using the `CX` data type: the value,
the organisation that assigned it (`CX.4`, an ODS code) and its identifier
type (`CX.5`). We forward ported that modelling unchanged:

| Identifier | HL7 v2 | Type (`CX.5`) | Used in FHIR |
| --- | --- | --- | --- |
| Medical Record Number | `PID-3` | `MR` | `Patient` |
| Account Number (Hospital Spell) | `PV1-19` | `AN` | `Encounter` |
| Placer Order Number | `ORC-2` | `PLAC` | `ServiceRequest`, `DiagnosticReport` |
| Filler Order Number | `ORC-3` | `FILL` | `ServiceRequest`, `DiagnosticReport` |
| Specimen Accession Number | `SPM-30` | `ACSN` | `Specimen` |

Each becomes an **Identifier data type profile** in the FHIR Implementation
Guide: `Identifier.type` carries the v2 identifier type, `Identifier.assigner`
the assigning organisation, and the profile carries the NHS Data Dictionary
definition. Because the meaning is the same in both standards, converting
between HL7 v2 and FHIR loses nothing, and a FHIR system can close the same
loops as a v2 one.

The same was done for the process model: the IHE LTW actors, transactions,
order types and order status. See
[Chapter 9: forward porting the process into FHIR](09-EventNotifications.md#forward-porting-the-process-into-fhir).

> **Railway analogy:** [Chapter 1: Steam, diesel and electric](01-DiagnosticRailNetwork.md#steam-diesel-and-electric)

## The patient wagon

![The patient wagon: NHS Number and MRN, in HL7 v2 PID and FHIR Patient](images/patient_wagon.svg)

Every train on the network carries a patient wagon, and it has to arrive at
the right patient. Getting that wrong is the most serious error a diagnostic
network can make: a result filed against the wrong person, or two people's
records merged into one.

A private owner wagon on the old railways was identified twice: by its
owner's own name and number, and by a registration plate from the railway
company that had registered it. Patients on our network are identified the
same way:

- The **NHS Number**, the national identifier, from the Personal Demographics
  Service (PDS).
- The **Medical Record Number (MRN)**, the hospital's own number for the
  patient, issued by its Patient Administration System (PAS). The NHS Data
  Dictionary calls it the
  [Local Patient Identifier](https://www.datadictionary.nhs.uk/data_elements/local_patient_identifier__extended_.html).
  An MRN only means something alongside the **ODS code** of the organisation
  that issued it.

### Is the NHS Number enough?

In our experience, no.

![Is the NHS Number enough to identify a patient? In our experience, no. Records with an NHS Number and an MRN qualified by its issuer's ODS code match reliably; records with only an NHS Number cause most matching problems. HL7 v2 and FHIR both let a patient carry several identifiers, each tied to its issuing organisation, so stripping out the MRN is an anti-pattern.](images/nhs_number_mrn_matching.jpg)

*From [Is the NHS Number enough to identify a patient?](https://www.linkedin.com/posts/kevin-mayfield-26639716_interoperability-nhs-healthtech-share-7530565321875738624-psIG/) (LinkedIn).*

The Regional Orchestration Exchange matches every incoming patient against PDS
and against the records it already holds. Matching is score-based: stable
fields such as date of birth count for more than fields that change, such as
address. An MRN counts for a lot, but only when it comes with the issuing
trust's ODS code.

The pattern we see is clear. Records that arrive with an NHS Number **and** a
qualified MRN match reliably. Records that arrive with **only** an NHS Number
cause most of our matching problems, because NHS Numbers go wrong too:

- A bad trace or typing error attaches someone else's valid number.
- The receiver can't tell whether the number was verified against PDS.
- Old numbers from resolved duplicates keep arriving in messages.
- Babies, overseas visitors and emergency registrations have temporary or
  missing numbers.

A qualified MRN gives a second, independent check. When both identifiers point
to the same patient, the match can be trusted. When they disagree, the problem
is caught early.

### Why "NHS Number only" is an anti-pattern

HL7 v2 (`PID-3`) and FHIR (`Patient.identifier`) both let a patient carry
several identifiers, each tied to the organisation that issued it. National
services that accept **only** the NHS Number work against that design:

- **They hide the identity checks.** A rule to "use NHS Number only" hides the
  effort within NHS Trusts to make sure the patient has been identified
  correctly. When a PDS check fails, the MRN is the fallback. With only an NHS
  Number, there is no fallback, and the patient needs a manual check.
- **Some patients don't have a (correct) NHS Number.** Care often starts, and
  tests are ordered, under the MRN, with the NHS Number added later once it
  has been issued and traced. Others never have one: an unborn child in
  prenatal genomic testing, patients treated in England without an English
  NHS Number (for example from Scotland or Northern Ireland, or from
  overseas), and family members in genomic testing who live elsewhere or have
  died.

The detail, including what happens in each of those situations, is in
[Chapter 27, 1.5: Local Patient Identifier (MRN)](27-InformaticsIssues.md#15-local-patient-identifier-mrn).

### When an identifier is misused

Identifiers only help if each one means what it says. In the Regional
Orchestration Exchange we have seen two kinds of problem when matching mostly on
the MRN:

| Problem | Likely cause | Outcome |
|---|---|---|
| The MRN field held a **Genomics England family ID**, not a hospital number | Manual entry into the hospital-number field | Family members can share the same "MRN", so they match each other |
| The **same MRN was entered for two different patients** | A data-entry error in the lab system | The second patient matched the first, and its NHS Number was added to the first: **one patient with two NHS Numbers** |

The second is a **false merge**: two people's records under one patient. The
proposed fixes are:

1. Match each lab's messages on the identifier that lab itself uses (for
   iGene, its own patient number), not only on the MRN.
2. **Never merge** into a patient that holds a different NHS Number.
3. When a match is in doubt, **create a new patient and flag it** for review,
   rather than merging or rejecting the message.

### What to send

- Send the **NHS Number with its verification status**.
- Send any **MRN** you hold, **qualified by the issuer's ODS code**.
- Treat records with only an NHS Number as lower confidence, not the gold
  standard.
- Keep each identifier in its own field. Don't put family IDs, accession
  numbers or other organisations' numbers in the hospital-number field.

In FHIR, each identifier keeps its HL7 v2 identifier type (`Identifier.type`,
from HL7 Table 0203) and the ODS code of the organisation that issued it
(`Identifier.assigner`):

```json
{
  "resourceType": "Patient",
  "identifier": [
    {
      "system": "https://fhir.nhs.uk/Id/nhs-number",
      "type": { "coding": [ { "system": "http://terminology.hl7.org/CodeSystem/v2-0203", "code": "NH" } ] },
      "value": "9000000009"
    },
    {
      "type": { "coding": [ { "system": "http://terminology.hl7.org/CodeSystem/v2-0203", "code": "MR" } ] },
      "value": "M123456",
      "assigner": { "identifier": { "system": "https://fhir.nhs.uk/Id/ods-organization-code", "value": "REM" } }
    }
  ]
}
```

## The encounter wagon

![The encounter wagon: the Hospital Provider Spell Number, in HL7 v2 PV1 and FHIR Encounter](images/encounter_wagon.svg)

A patient may have several episodes of care in the same hospital, and several
tests in each. The **Hospital Provider Spell Number** (NHS Data Dictionary:
[Hospital Provider Spell Number](https://www.datadictionary.nhs.uk/data_elements/hospital_provider_spell_number.html))
says which period of care an order belongs to. It is issued by the hospital's
PAS when the spell, admission or outpatient episode starts.


It is what ties the reports from different diagnostic services together: see
[Chapter 5: one spell, many orders](05-ProcessModels.md#one-spell-many-orders).

In HL7 v2 we carry it as the **Account Number** in `PV1-19`. That is a
convention many NHS Trusts follow (from the HSCIC ITK HL7 v2 specifications),
not billing: it is not the `PID-18` Patient Account Number. See
[what the hospitals actually asked for](#what-the-hospitals-actually-asked-for)
and [Chapter 27, 1.3](27-InformaticsIssues.md#13-hospital-provider-spell-number).

```json
{
  "resourceType": "Encounter",
  "identifier": [
    {
      "type": { "coding": [ { "system": "http://terminology.hl7.org/CodeSystem/v2-0203", "code": "AN" } ] },
      "value": "SP123456",
      "assigner": { "identifier": { "system": "https://fhir.nhs.uk/Id/ods-organization-code", "value": "REM" } }
    }
  ],
  "status": "in-progress",
  "subject": { "reference": "Patient/example" }
}
```

## The service request wagon

![The service request wagon: order numbers, test code and requester, in HL7 v2 ORC and OBR and FHIR ServiceRequest](images/servicerequest_wagon.svg)

The **Order Placer Number** is the consignment number. The hospital's order
system gives each order a number, unique within that hospital, and sends it
with the order. The laboratory quotes it on every message it sends back:
accepted, rejected, specimen received, report. That is what lets the
hospital close the order.

The laboratory gives the order its own number too, the **Filler Order
Number**. It is the laboratory's reference for the work, and becomes the
parent of any orders the laboratory raises itself: a test sent on to another
laboratory, or a **reflex** test triggered by a result. Each child order
points back to its parent, so the whole chain can be traced to the original
request.

How the laboratory's own orders, such as reflex orders, and tests ordered
together are handled is part of the process: see
[Chapter 5: reflex orders](05-ProcessModels.md#orders-the-laboratory-raises-reflex-orders)
and [tests ordered together](05-ProcessModels.md#tests-ordered-together-the-placer-group-number).
On the wagon, the Placer Group Number is carried in `ORC-4`
(`ServiceRequest.requisition`), and the parent order is quoted by its Filler
Order Number (`ORC-8` Parent, `ServiceRequest.basedOn`). `basedOn` is the
FHIR link for a request that fulfils another; `requisition` is kept for the
group number (see
[Linking related orders](https://nw-gmsa.github.io/en/diagnostic-core.html#linking-related-orders-servicerequestbasedon-and-requisition)
in the Implementation Guide). The HL7 v2-to-FHIR guide maps `OBR-29` (Parent)
to `basedOn` as well.

A **sub-contracted order** is the same wagon, placed by one laboratory with
another (IHE ILW `LAB-35`). The requesting laboratory's Filler Order Number
becomes the sub-order's **Order Placer Number**, the subcontracting
laboratory adds its own Filler Order Number, and in FHIR the sub-order has
`intent` = `filler-order` and is `basedOn` the original order. See
[Chapter 5: sub-contracted orders](05-ProcessModels.md#work-sent-to-another-laboratory-sub-contracted-orders).

The **Specimen Accession Number** links orders across services that share
one physical specimen. See [Chapter 11: Tracking the wagons](11-TrackingTheWagons.md).

Like the MRN, each order number only means something alongside the ODS code
of the organisation that issued it.

### The test: test codes

The **test code** says what is being asked for. It is what the laboratory
uses to decide whether it can do the work, and what the hub uses to decide
where to send it: see
[Chapter 10: directory services and routing](10-DirectoryServicesAndRouting.md).
The report carries the same code, so the requester can see that the answer
matches the question.

The code has to come from a code system that both sides understand. A local
code, `GEN123` in one hospital's order system, means nothing to the next
laboratory along the line. Each discipline has a national list:

| Discipline | Code system | Example |
|---|---|---|
| Genomics | [National Genomic Test Directory](https://www.england.nhs.uk/publication/national-genomic-test-directories/) | `R210` Inherited MMR deficiency (Lynch syndrome) |
| Pathology | PaLM requestable tests (SNOMED CT) | A full blood count |
| Imaging | NICIP, mapped to SNOMED CT | CT chest, abdomen and pelvis |

The detailed results in the report are coded too, in LOINC or SNOMED CT: see
[Chapter 1: the result wagon](01-DiagnosticRailNetwork.md#steam-diesel-and-electric).

### Who asked: the requester

The report has to go back to the person who asked, and to their
organisation. The order carries the **requester**: a health professional
code and the organisation's ODS code. Health professional codes are not only
GMC numbers: many tests are requested by nurses and other staff registered
with the NMC or HCPC, and genomic reports are often authorised by Genomic
Clinical Scientists registered with the HCPC. See
[Chapter 27, 1.7: common diagnostic coding](27-InformaticsIssues.md#17-common-diagnostic-coding).

**ServiceRequest**: the order, with the Order Placer Number, the Placer Group
Number and the test code.

```json
{
  "resourceType": "ServiceRequest",
  "identifier": [
    {
      "type": { "coding": [ { "system": "http://terminology.hl7.org/CodeSystem/v2-0203", "code": "PLAC" } ] },
      "value": "ORD-0001",
      "assigner": { "identifier": { "system": "https://fhir.nhs.uk/Id/ods-organization-code", "value": "REM" } }
    }
  ],
  "requisition": {
    "type": { "coding": [ { "system": "http://terminology.hl7.org/CodeSystem/v2-0203", "code": "PGN" } ] },
    "value": "GRP-01",
    "assigner": { "identifier": { "system": "https://fhir.nhs.uk/Id/ods-organization-code", "value": "REM" } }
  },
  "status": "active",
  "intent": "order",
  "code": {
    "coding": [
      {
        "system": "https://fhir.nhs.uk/CodeSystem/England-GenomicTestDirectory",
        "code": "R210",
        "display": "Inherited MMR deficiency (Lynch syndrome)"
      }
    ]
  },
  "subject": { "reference": "Patient/example" },
  "encounter": { "reference": "Encounter/example" },
  "requester": { "reference": "PractitionerRole/example" }
}
```

## The diagnostic report wagon

![The diagnostic report wagon: the order it answers, its status and results, in HL7 v2 OBR and OBX and FHIR DiagnosticReport](images/diagnosticreport_wagon.svg)

The report comes back on its own train, and has to say which order it
answers. It carries the laboratory's **Filler Order Number** as its own
identifier, and quotes the hospital's **Order Placer Number**: that is what
closes the loop. It repeats the **test code**, so the requester can see that
the answer matches the question, and carries the **status**: preliminary,
final or corrected.

Behind the report are the **results**: each one an `OBX` segment in HL7 v2,
or an `Observation` in FHIR, coded in LOINC or SNOMED CT. Many hospitals
still receive the signed report as a **PDF**, carried as an encapsulated
`OBX` (value type `ED`) or as `DiagnosticReport.presentedForm`. How a report
becomes a document for a shared care record is in
[Chapter 14](14-SharedCareRecordsAndSPR.md).

A report that doesn't quote one of our orders is **unsolicited**: see
[Chapter 5: reports nobody ordered](05-ProcessModels.md#reports-nobody-ordered-unsolicited-reports).

**DiagnosticReport**: the report coming back. It carries the laboratory's
Filler Order Number as its own identifier, and points back to the order by
the Order Placer Number (`basedOn`) and to the spell (`encounter`). These two
references are what close the loop and join the spell.

```json
{
  "resourceType": "DiagnosticReport",
  "identifier": [
    {
      "type": { "coding": [ { "system": "http://terminology.hl7.org/CodeSystem/v2-0203", "code": "FILL" } ] },
      "value": "LAB-9001",
      "assigner": { "identifier": { "system": "https://fhir.nhs.uk/Id/ods-organization-code", "value": "699C0" } }
    }
  ],
  "basedOn": [
    {
      "type": "ServiceRequest",
      "identifier": {
        "type": { "coding": [ { "system": "http://terminology.hl7.org/CodeSystem/v2-0203", "code": "PLAC" } ] },
        "value": "ORD-0001",
        "assigner": { "identifier": { "system": "https://fhir.nhs.uk/Id/ods-organization-code", "value": "REM" } }
      }
    }
  ],
  "status": "final",
  "code": {
    "coding": [ { "system": "https://fhir.nhs.uk/CodeSystem/England-GenomicTestDirectory", "code": "R210" } ]
  },
  "subject": { "reference": "Patient/example" },
  "encounter": {
    "type": "Encounter",
    "identifier": {
      "type": { "coding": [ { "system": "http://terminology.hl7.org/CodeSystem/v2-0203", "code": "AN" } ] },
      "value": "SP123456",
      "assigner": { "identifier": { "system": "https://fhir.nhs.uk/Id/ods-organization-code", "value": "REM" } }
    }
  },
  "result": [ { "reference": "Observation/example" } ]
}
```

An unsolicited report is the same DiagnosticReport **without** a `basedOn`
that quotes one of our orders, and with an `encounter` (if any) issued by
another organisation.

## Closing the loop: identifiers

Unsolicited reports are supported, but the default design is a **closed-loop
referral**: every report can be matched back to the order and the hospital
episode it belongs to. That depends on a small set of identifiers. As in
[the data contract](#the-data-contract), they came from working with the hospitals and laboratories, and
**apart from the NHS Number, UK Core does not define them**:

| Identifier | HL7 v2 | Links |
| --- | --- | --- |
| NHS Number | `PID-3` | The patient nationally |
| Medical Record Number | `PID-3` | The patient within a Trust |
| Account Number (Hospital Spell) | `PV1-19` | Several diagnostic orders to one hospital spell |
| Placer Order Number | `ORC-2` | An order between a Trust and a laboratory |
| Filler Order Number | `ORC-3` | The laboratory's own order, and the parent of any orders it raises |
| Placer Group Number | `ORC-4` | Several orders placed together |
| Specimen Accession Number | `SPM-30` | Orders across services that share one physical specimen |

Apart from the NHS Number, **none of these identifiers is specific to
England**. Medical Record Number, Account Number (episode), Placer and Filler
Order Numbers, Placer Group Number and Specimen Accession Number are used by
hospitals and laboratories everywhere that HL7 v2 and IHE LTW are used. They
are **not part of the EU Laboratory Report** either. From a workflow
perspective, though, they are core requirements: without them the loops
cannot be closed.

So we kept the HL7 v2 and IHE LTW modelling for them. Each is defined as an
**Identifier data type profile** in our FHIR Implementation Guide, with its
HL7 v2 identifier type (`MR`, `AN`, `PLAC`, `FILL`, `ACSN` and so on), and
used in our Patient, Encounter, ServiceRequest, DiagnosticReport and Specimen
profiles. The EU models give us the semantics; HL7 v2 and IHE LTW give us
the workflow identifiers.

This is **reference by identity**, in Domain Driven Design terms. Each
message links to the messages before it through identifiers, not by copying
their content. Some identifiers point into other domains entirely. The
Medical Record Number and Account Number belong to patient administration in
the Trust, and the same Account Number links genomic orders to pathology and
radiology orders in the same hospital spell. Genomics refers to those
records; it does not own them.

UK Core defines only the NHS Number. The MRN, spell number and order numbers
come from HL7 v2 and IHE Laboratory Testing Workflow, and we carried them
across into our FHIR profiles: see
[forward porting](#forward-porting-ihe-ltw-identifiers-into-fhir).

## Putting it together

An illustrative order, in HL7 v2 and FHIR. The identifiers are examples:
`9000000009` is an NHS England test NHS Number, and `REM` is the ODS code of
the hospital that issued the MRN, spell number and order number. `699C0`
stands for the laboratory that issued the Filler Order Number.

| On the order | Example | HL7 v2 | FHIR |
|---|---|---|---|
| NHS Number | `9000000009` | `PID-3` (type `NH`) | `Patient.identifier` |
| MRN | `M123456`, issued by `REM` | `PID-3` (type `MR`) | `Patient.identifier` (type `MR`) |
| Hospital Provider Spell Number | `SP123456`, issued by `REM` | `PV1-19` (type `AN`) | `Encounter.identifier` |
| Order Placer Number | `ORD-0001`, issued by `REM` | `ORC-2` / `OBR-2` | `ServiceRequest.identifier` (type `PLAC`) |
| Filler Order Number | `LAB-9001`, added by the laboratory | `ORC-3` / `OBR-3` | `ServiceRequest.identifier` (type `FILL`) |
| Placer Group Number | `GRP-01`, issued by `REM` | `ORC-4` | `ServiceRequest.requisition` |
| Test code | `R210` | `OBR-4` | `ServiceRequest.code` |
| Requester | Health professional code, ODS code | `ORC-12`, `ORC-21` | `ServiceRequest.requester` |

```text
PID|1||9000000009^^^NHS^NH~M123456^^^REM^MR||...
PV1|1|O|...||||||||||||||||SP123456^^^REM^AN
ORC|NW|ORD-0001^REM||GRP-01^REM|...
OBR|1|ORD-0001^REM||R210^Inherited MMR deficiency (Lynch syndrome)^...
```

## What goes wrong

| Missing or wrong | What happens |
|---|---|
| Only an NHS Number, no MRN | No second check; wrong or missing NHS Numbers go unnoticed, and some patients can't be ordered for at all |
| An MRN without its ODS code | Two hospitals' numbers can collide |
| No spell number | Reports link only to the patient; the MDT's reports are gathered by hand |
| No Order Placer Number on the report | The report is unsolicited; the order stays open and is matched by hand |
| A local test code | The hub can't route the order, and the next laboratory can't read it |
| The wrong identifier in a field | False matches and false merges, such as family IDs in the MRN field |

Most of these come down to national services that don't carry the
identifiers, so the gaps are filled locally. See
[Chapter 27, 1: Workflow modelling](27-InformaticsIssues.md#1-workflow-modelling).

## Different groups, different languages

This handbook is about technical standards, and their implementation, that
support process and clinical workflow. That means event messaging (HL7 v2 and
IHE LTW) and wider data sharing (FHIR and the EU Health Data API).

Along the way we found that each group of users speaks its own "language".
Each tends to focus on its own part of the technology or the process:

| Group | Language | What FHIR means to them |
| --- | --- | --- |
| Project technical staff, describing process | HL7 v2 and IHE LTW, and often software engineering (REST APIs, events, resources) | A data-sharing API |
| Genomics teams, describing detailed laboratory process | Data engineering | FHIR profiles as **data contracts** |
| Clinical informatics | Clinical records | A **clinical document** to be shared between EHRs, with workflow left out |

So "FHIR" means something different to each group, and that causes
considerable confusion. For example, clinical informatics often debate FHIR
versus openEHR. That debate does not apply to the other groups, especially
for workflow. Neither FHIR nor openEHR is a common solution there; HL7 v2 and
IHE LTW are.

The `Composition` issue in [Chapter 25: assembling the aggregate](25-InformaticsModels.md#assembling-the-aggregate-from-many-messages) is a symptom of this. To clinical
informatics, the FHIR Document, with its `Composition` and human-readable
narrative, *is* FHIR. In the workflow it has no natural home: none of the
order and result messages (LAB-1, LAB-4, LAB-35, LAB-5) carries one, and the
data engineering view works with structured resources, not narrative. So the
`Composition` can only be created at the very end of the workflow, from an
aggregate that was built without it, alongside a PDF that was produced
separately.

In practice these different languages are a real risk. They can lead to the
wrong standard or solution being applied to parts of the ecosystem: for
example, a document standard applied to workflow, or a workflow standard
applied to document sharing.

### Different organisations, different data requirements

The same applies between organisations on a pathway. Each wants a different
view of the same data:

- **Inside the diagnostic service**, detailed genomic data is what is most wanted at present.
- **External clinicians** most often ask for the report as a **PDF**, with a wish to add genomic data to it.

Clinical informatics often suggests a **union** of the two: one model that
serves everyone. But that hides some subtle modelling differences. The
genomic model is built for the laboratory; a clinical record needs the same
facts expressed in its own terms:

| Genomic model (laboratory) | Possible clinical record equivalent |
| --- | --- |
| **Genomic Variant**: a LOINC-coded Observation pattern, with the gene coded in **HGNC** ([FHIR Genomics Reporting](https://build.fhir.org/ig/HL7/genomics-reporting/index.html), HL7 LRI) | A **SNOMED CT-coded Observation**, where the HGNC gene code is probably what becomes a SNOMED CT code |
| **Diagnostic Implication** | A **Condition** |
| **Therapeutic Implication** | An **AllergyIntolerance**, for example a drug the patient may react to |

External and general-purpose users of a variant may not want the
LOINC-coded genomic structure at all. This is outside my own domain, but it
looks like a real modelling difference between clinical actors on the same
pathway, not just a difference in how much detail they want. It is the same
split between core and domain semantics described in
[why we moved to the EU Laboratory Report](#why-we-moved-to-the-eu-laboratory-report), and it is
another reason the LAB-3 report and the LAB-5 results carry different data
models even though both are `ORU_R01`.

### Acting as translators

We are not yet sure of the right approach to either difference. At present we have
started to act as **translators** between the groups, explaining one group's
requirements in another group's language. The canonical data model helps:
because each data item has one definition, with its HL7 v2 field name, its
FHIR path and its place in the questionnaire, we can show each group the
same thing in its own terms. But translation depends on people who speak all
three languages, and that does not scale on its own.

[Chapter 25: Informatics Models](25-InformaticsModels.md)
describes the models each group works with, and how a logical model, mapped to each, joins them.

## From a local standard to a shared one

We have a canonical model and interaction standards, with implementation
guidance for both HL7 v2 and FHIR. But it is a **local standard**, for
genomics in the North West of England.

It is likely to be compatible with our neighbours:

- **Welsh NHS boards**, which use the DHCW HL7 v2.5.1 `ORU_R01` standard.
- **Yorkshire and Humber ICBs** in England, through their FHIR shared care record APIs (Interweave).

But it is **not a standard for diagnostics in general** in the North West.
Pathology and imaging each have their own arrangements.

From a clinical pathway perspective this may be an issue. A cancer pathway,
for example, can include pathology, imaging and genomics along a single
diagnostic pathway. Each service exchanging orders and reports in its own way
brings back the pairwise integration problem described in
[Chapter 5: background](05-ProcessModels.md#no-national-standard-for-diagnostics),
this time between diagnostic services rather than between hospitals.

Within genomics we have started to work on this with **North East and
Yorkshire Genomics**, following the NW standard. Logically it may make sense
for other diagnostic services to use our canonical and interaction models
too. In practice we lack an NHS organisation that could take that on
effectively. NW Genomics is not a regional organisation: organisationally
we are part of **Manchester University NHS Foundation Trust**, one hospital
trust among those we serve. A standard for diagnostics across the region, or
across the North, would need an organisation with that remit. So for now we are **sharing our work openly**, through our
[Implementation Guide](https://nw-gmsa.github.io/en/index.html) and its
source.

This looks like a paradox explained by **Conway's law**: organisations design
systems that mirror their own communication structures. Standards in the NHS
follow organisational remits. National FHIR services cover the hop between
hospitals and GPs, pathology and imaging are standardised per ICB, and our
standard covers genomics. The clinical pathway, however, crosses all of these
boundaries, and no organisation spans it. So the pathway is where
standardisation is most needed, and also where nobody is in a position to do
it. Conway's law also explains why our own standard worked: it formed where a
communication structure had to exist, one diagnostic service talking to 30
Trusts through a hub. The same structure limits it to genomics. In
*Team Topologies* terms, a pathway-wide standard may need an **inverse Conway
manoeuvre**: a governance body whose remit is the diagnostic pathway, not one
service. Until then our models are, in Domain Driven Design terms, a
**Published Language** that others can conform to but no one owns. Conway's
law is not the only cause, since funding, procurement and supplier incentives
pull the same way, but it is a useful lens.

> **Railway analogy:** [Chapter 1: How the railways fixed it](01-DiagnosticRailNetwork.md#how-the-railways-fixed-it)

## Summary

This is likely to apply beyond genomics, to the other diagnostic services:
**pathology and imaging**. They share the same core: patient, hospital spell,
order, specimen or procedure, and report, with the same identifiers and the
same closed loops between Order Placer and Order Filler. Pathology is covered
by IHE LTW directly, and imaging follows the same order and report pattern in
IHE Radiology Scheduled Workflow. Both are consolidating at ICB level, each
connecting around 10 NHS Trusts, and so face the same problem we did.

**Aligning the HL7 v2 and FHIR data models means the version of HL7 is not an
issue.** One canonical model, defined once and published in one
Implementation Guide, is carried in either standard. Where FHIR has the better
model, it tends to be in the internal interactions, LAB-4 and LAB-5.

## Lessons

- **Treat the data model as a contract between placer and filler.** When they agree what they need, they ask for identifiers and coding, the things that make data good and that UK Core does not provide.
- **Use what is available.** Standardise the middle, and let each system keep the standards-based interface it already has.
- **Let the canonical model grow from use cases.** Commonality appears quickly; choose the baseline that fits, which for us became EU Core and the EU Laboratory Report.
- **Define once in FHIR, backport to HL7 v2.** One Implementation Guide, one set of definitions and one validator serve both standards.
- **Expect standards to follow organisations (Conway's law).** A standard for a clinical pathway that crosses diagnostic services needs an organisation, or governance, that spans the pathway.

## Worked examples

Notebooks that work through this chapter's ideas, shown with their saved outputs:

- [Notebook 08: Data requirements for a sub-contracted dWGS order between Genomic Medicine Services](notebooks/08-subcontracted-laboratory-order-from-external-glh.ipynb)
- [Notebook 10: Histocompatibility and Immunogenetics: HL7 v2 to and from the NW standard](notebooks/10-histocompatibility-immunogenetics-hl7v2-nw-standard.ipynb)

## Further reading

- [Chapter 5: Analysis Patterns](05-ProcessModels.md): the closed loops these wagons travel in
- [Chapter 27, 1.1 to 1.7](27-InformaticsIssues.md#11-the-closed-loop): each pathway identifier in detail
- [Patient Demographics: matching and identifier issues](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/PatientDemographics.md): the ROX's matching logic, code review findings and proposed changes
- [NW Genomics HL7 v2 guide](https://nw-gmsa.github.io/en/hl7v2.html): ODS-qualified identifiers

## References

1. [NHS North West Genomics Implementation Guide](https://nw-gmsa.github.io/en/index.html), including its [HL7 v2.5.1 pages](https://nw-gmsa.github.io/en/hl7v2.html)
2. [HL7 v2-to-FHIR Implementation Guide](https://build.fhir.org/ig/HL7/v2-to-fhir/index.html)
3. [HL7 Europe Laboratory Report](https://hl7.eu/fhir/laboratory/)
4. [IHE Laboratory Testing Workflow (LTW)](https://wiki.ihe.net/index.php/Laboratory_Testing_Workflow)
5. [HL7 FHIR Genomics Reporting](https://build.fhir.org/ig/HL7/genomics-reporting/index.html)
6. Eric Evans, *Domain-Driven Design* (2003), and Vaughn Vernon, *Implementing Domain-Driven Design* (2013)
7. Melvin Conway, [How Do Committees Invent?](https://www.melconway.com/Home/Committees_Paper.html) (1968), and Martin Fowler, [Conway's Law](https://martinfowler.com/bliki/ConwaysLaw.html)
8. Matthew Skelton and Manuel Pais, [*Team Topologies*](https://teamtopologies.com/book) (2019), on the inverse Conway manoeuvre
9. [Author's LinkedIn profile](https://www.linkedin.com/in/kevin-mayfield-26639716/), for earlier posts and articles on these topics
