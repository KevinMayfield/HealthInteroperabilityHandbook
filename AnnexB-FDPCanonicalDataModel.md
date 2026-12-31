# Annex B: The NHS FDP Canonical Data Model and the Upstream Operational Models

<div class="alert alert-danger" role="alert">
This is for information and analysis purposes only and is not in active development. It is a discussion paper.
</div>

*This annex is reference material for [Chapter 7: Core Data Model](07-CoreDataModel.md),
[Chapter 18: Data Engineering](18-DataEngineering.md) and
[Chapter 23: Monitoring Network Performance](23-MonitoringNetworkPerformance.md). It is taken from the research note
[NHS FDP Canonical Data Model and the upstream operational models](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/FDPCanonicalDataModel.md).
Its identifiers and codes sections are in [Annex A](AnnexA-IdentifiersAndCodes.md).*

NHS FDP Canonical Data Model (CDM) and the upstream operational models: the NHS FHIR and HL7 v2 implementation guides used between organisations.

<details>
<summary><strong>Glossary of terms used on this page</strong></summary>

- **FDP** — NHS Federated Data Platform: NHS England's data platform, built on Palantir Foundry, with an instance in each participating trust or ICB.
- **CDM** — Canonical Data Model. The **NHS CDM** is a national, platform-independent logical model, published by NHS England as the standard [DAPB4121](https://digital.nhs.uk/data-and-information/information-standards/governance/latest-activity/standards-and-collections/dapb4121-canonical-data-model-cdm). The **NHS FDP CDM** is the subset of it implemented as a Foundry ontology inside FDP.
- **Ontology** — in Foundry, the set of object types, properties and links that applications read and write.
- **IG** — FHIR Implementation Guide: a published set of FHIR profiles and rules for exchanging data.
- **UK Core** — the national FHIR R4 base profiles for England, which the R4 IGs on this page build on.
- **Upstream (operational) models** — the NHS FHIR IGs and HL7 v2 IGs (England and Wales) used for communication between organisations, through APIs and event and order messaging.
- **OMOP** — the OMOP Common Data Model from OHDSI: an analytic data model with standardised vocabularies, used for observational research.
- **GP Connect** — NHS England APIs for GP records. **Access Record: Structured** returns a patient's GP record as coded FHIR STU3.
- **NICIP** — National Interim Clinical Imaging Procedure codes: the NHS England code set for imaging examinations.
- **National Genomic Test Directory** — NHS England's list of commissioned genomic tests and clinical indications (legacy R and M codes, now digital test codes).
- **Interweave** — the trading name for a shared FHIR model and shared care record approach defined jointly by multiple organisations in Yorkshire & Humberside, now including several in the North Midlands. It is not a single supplier's product.
- **Hospital Provider Spell / Consultant Episode** — NHS Data Dictionary terms for an inpatient stay, and the part of that stay under one consultant.

</details>

## Which Canonical Data Model?

There is a potential issue with the name. The FDP describes the
[NHS FDP Canonical Data Model](https://cdm.solutionexchange.federateddataplatform.nhs.uk/). NHS England has
also approved an information standard,
[DAPB4121 Canonical Data Model (CDM)](https://digital.nhs.uk/data-and-information/information-standards/governance/latest-activity/standards-and-collections/dapb4121-canonical-data-model-cdm),
which applies to all organisations that provide NHS or adult social care services. Its record shows Version 1.0,
approved by the Data Assurance Board on 3 June 2025, at stage Draft, developed incrementally from real-world use
cases. It describes three layers: an NHS conceptual model, an NHS logical model (the Canonical Data Model, which
it describes as the merger of the FDP and NHS logical models), and physical models, often data products. It
names no exchange standard: FHIR, UK Core, OMOP and the NHS Data Dictionary are not mentioned.

So "the CDM" can mean the FDP's model, the national logical model, or the information standard. It is not yet
clear whether they are one model at different stages or different models. This handbook avoids the name for
its own operational model and says **Core Data Model** instead ([Chapter 7](07-CoreDataModel.md)).

**What we would logically expect.** An NHS England standard would be the high level model, and the more
specific models would sit beneath it, in two kinds:

```mermaid
flowchart TB
    NHSE["NHS England high level standard<br/>(DAPB4121: conceptual and logical model)"]
    subgraph DE["Data engineering models (downstream, analytic)"]
        FDP["NHS FDP CDM"]
        OMOP["OMOP CDM"]
    end
    subgraph OP["Operational models (between organisations)"]
        YHCR["YHCR / Interweave FHIR IG"]
        NWG["NW Genomics FHIR IG"]
    end
    NHSE --> DE
    NHSE --> OP
    OP -. "data contracts<br/>feed" .-> DE
```

- **Data engineering models**, such as OMOP and the FDP CDM, for analytics and data products
  ([Chapter 18](18-DataEngineering.md)).
- **Operational models**, such as the Yorkshire and Humber Care Record (YHCR, through the Interweave FHIR IG)
  and NW Genomics, for orders, reports, events and shared care records between organisations. These are the
  data contracts the data engineering models consume.

**What the operational models should be based on.** Logically, NW Genomics and YHCR should be based on
**UK Core**. At present UK Core may be too generic for English NHS use: it gives the base profiles, but not the
identifier, workflow and terminology rules that exchange between organisations needs. A more pragmatic option
may be the **European Health Data Space (EHDS)** models, profiled as **HL7 Europe (EU Core)**, together with the
**NHS Data Dictionary** for English definitions and code sets. Profiles built this way can still be
**UK Core conformant** (UK Core is governed by the
[UK Core FHIR Release 4 governance](https://standards.nhs.uk/published-standards/uk-core-fhir-release-4-governance)
standard, DAPB4020), so choosing EU Core for content does not mean leaving UK Core.

## References

1. [NHS FDP Canonical Data Model](https://cdm.solutionexchange.federateddataplatform.nhs.uk/) - Documents v1.0.0 - [Canonical Data Model](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/canonical-data-model), [Build Guidance](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/guide)
2. [NHS England Digital - Canonical Data Model (CDM)](https://digital.nhs.uk/data-and-information/nhs-data-architecture/canonical-data-model-cdm)
3. [NHS North West Genomics FHIR IG](https://nw-gmsa.github.io/en/) - [Artifacts](https://nw-gmsa.github.io/en/artifacts.html), [Hospital Spell](https://nw-gmsa.github.io/en/StructureDefinition-HospitalSpell.html), [Visit](https://nw-gmsa.github.io/en/StructureDefinition-Visit.html)
4. [Interweave Implementation Guide (R4)](https://fhir.interweavedigital.com/R4/index.html) - [Patient](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Patient.html), [Encounter](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Encounter.html), [EpisodeOfCare](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-EpisodeOfCare.html)
5. [NHS Data Dictionary - Consultant Episode (Hospital Provider)](https://www.datadictionary.nhs.uk/nhs_business_definitions/consultant_episode__hospital_provider_.html), [Emergency Care Attendance](https://www.datadictionary.nhs.uk/nhs_business_definitions/emergency_care_attendance.html)
6. [Canonical Data Model](https://www.enterpriseintegrationpatterns.com/patterns/messaging/CanonicalDataModel.html) pattern (Enterprise Integration Patterns)
7. [Shared Care Record Integration Strategy](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/proposals/SharedCareRecordIntegrationStrategy.md) - Interweave as a regional exchange
8. [Patient Demographics - Matching and Identifier Issues](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/PatientDemographics.md)
9. HSCIC ITK - HL7 v2 Interoperability Message Specifications - use of `PV1-19` for the hospital spell
10. [GP Connect Access Record: Structured 1.5.0](https://webarchive.nationalarchives.gov.uk/ukgwa/20240629173818/https://developer.nhs.uk/apis/gpconnect-1-5-0/accessrecord_structured.html) (UK Government Web Archive, June 2024)
11. [OHDSI - OMOP Common Data Model and Standardized Vocabularies](https://www.ohdsi.org/data-standardization/)
12. Interweave [National Interim Clinical Imaging Procedure (NICIP) codes](https://fhir.interweavedigital.com/R4/CodeSystem-Interweave-NICIP.html), NW Genomics [Genomic Test Directory](https://nw-gmsa.github.io/en/CodeSystem-GenomicTestCode.html) and [Digital Genomic Test Services](https://nw-gmsa.github.io/en/CodeSystem-DigitalGenomicTestServices.html)
13. NHS FDP CDM full specification export (`nhs_fdp_spec_1.0.0.csv`, from the [Full Specification](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/specification) page) - 142 objects, 3,374 properties
14. [Data Contract](https://en.wikipedia.org/wiki/Data_contract), [Data Mesh Principles and Logical Architecture](https://martinfowler.com/articles/data-mesh-principles.html) (Zhamak Dehghani, martinfowler.com)

## Summary

These models describe largely the same NHS reality (patients, admissions, attendances,
referrals, results) but they are built for different jobs.

| | NW Genomics FHIR IG | Interweave FHIR IG | GP Connect Access Record: Structured | NHS FDP CDM |
|---|---|---|---|---|
| **Job** | Exchange orders, results and reports between NHS Trusts, GLHs and labs | Exchange shared care record data between providers across Yorkshire & Humberside and the North Midlands, using a model defined jointly by those organisations | Let other care settings retrieve a patient's GP record in coded form | Give FDP applications one shared structure for a trust's data, for analytics and operational products |
| **Position** | Upstream: between organisations | Upstream: between organisations | Upstream: between organisations | Downstream: inside an FDP instance, fed from trust source systems |
| **Style** | Event and order messaging (HL7 v2, FHIR Messaging), documents (MHD), APIs | APIs (federated FHIR query) | API (`$gpc.getstructuredrecord`) | Analytic / application data model |
| **Technology** | FHIR R4 (plus HL7 v2 and IHE profiles) | FHIR R4 (STU3 legacy) | FHIR STU3 (CareConnect) | Palantir Foundry ontology (object types, properties, links) |
| **Base** | UK Core, HL7 Europe, HL7 Genomics Reporting | UK Core (CareConnect for STU3) | CareConnect STU3 | NHS CDM (logical), NHS Data Dictionary |
| **Shape** | Resource graph, references between resources | Resource graph, references between resources | Resource graph, returned as a bundle with one `List` per clinical area | Flattened, denormalised objects (118 objects, 2,817 properties, 277 links in the v1.0.0 CDM; 142 objects in the full specification) |
| **Scope driven by** | Genomic and pathology workflows (IHE LTW / ILW) | Shared care record use cases | The GP record | FDP products (Inpatient CCS, Unified Pathway Manager, OPTICA, ...) |
| **Consumers** | Other organisations' systems | Regional shared care record viewers and aggregators | Other organisations' systems | FDP applications and analytics within the platform |
{:.grid}

- **The upstream models are operational and are used between organisations.** They are a mix
  of NHS FHIR IGs (UK Core, NW Genomics, Interweave, GP Connect) and HL7 v2 IGs (England and
  Wales, such as the HSCIC ITK HL7 v2 specifications). They support communication through APIs
  and event and order messaging. Each defines what one organisation sends to another, and must
  be correct for any receiver. **They tend to be much stronger on models, and their use of
  identifiers is critical and well defined.**
- **The FDP CDM is an NHS analytic model.** It sits downstream, inside the platform. Its object
  definitions are written around the products that use them. For example, the FDP `Patient`
  "should at minimum contain details on patients who are on the trust Elective Admission List or
  Outpatient Waiting List". In purpose it is related to **OMOP**, not to HL7 v2, FHIR, openEHR or
  IHE XDS (see [FDP as an analytic model](#fdp-as-an-analytic-model)).

There is real overlap. `Patient` is close across all the models. **Encounter** and **Episode**
appear in all three, but **they do not mean the same thing**, and these are the terms most
likely to cause mapping errors (see [Encounters, spells and episodes](#encounters-spells-and-episodes)).

**Identifiers and codes are the links between the models.** The NHS Number, Local Patient
Identifier (MRN), Hospital Provider Spell Identifier (HL7 v2 `PV1-19`) and the Order
Placer and Filler numbers are what join a Trust EPR record to its HL7 v2 and FHIR messages and
to FDP objects. Codes (SNOMED CT, ICD-10, OPCS-4, ODS, NHS Data Dictionary) link meaning. The
FDP CDM holds the NHS Number and Local Patient Identifier well. It has no named spell
identifier and no order numbers for tests, although its referral identifiers (UBRN and PPID)
can be read as order numbers (see [Identifiers and codes](AnnexA-IdentifiersAndCodes.md)).

**Interweave is not one organisation's model.** It is the trading name for a model defined
jointly by multiple organisations across Yorkshire & Humberside, and it now includes several in
the North Midlands. The NW Genomics IG already aligns its encounter profiles with it. Taken
together, this is a **common FHIR model being converged on across much of the North of
England**, which is likely to be significant for the FDP CDM (see [Two regional FHIR IGs: data
contracts built together](#two-regional-fhir-igs-data-contracts-built-together)).

**The upstream models may point to another canonical model.** GP Connect (primary care),
Interweave (secondary care) and NW Genomics (diagnostics and workflow) cover complementary parts
of the record with a common lineage and identifier backbone. Together they describe an
**NHS Operational Core Model**, sitting between UK Core and downstream models such as the FDP
CDM. The missing piece is not another destination for data, but a consistently defined
operational model upstream of those destinations (see [Three upstream models](#three-upstream-models-primary-care-secondary-care-and-diagnostics)).

**Some codes are in the wrong place.** The FDP CDM contains clinical coding (for example
SNOMED CT for findings, injuries, allergies and languages, and CTV3 for findings and
observations) that should be defined in the upstream operational standards, so that it arrives
from source systems rather than being added in FDP. In the NW GMSA view, the cooperation within
NHS England is not moving this coding into the upstream operational models. The upstream models
also carry NHS England code sets that the FDP CDM does not have, such as **NICIP** imaging codes
(Interweave) and the **National Genomic Test Directory** (NW Genomics) (see [National code
systems in the models](AnnexA-IdentifiersAndCodes.md#national-code-systems-in-the-models)).

The NHS CDM describes itself as "standards aligned, not standards bound" and lists FHIR,
HL7, OMOP and openEHR as standards it works alongside. No published mapping from the FDP CDM
to FHIR (UK Core or otherwise) was found.

### Summary comment

This analysis could be read as "Game of Thrones: The North Says No". Two of the three upstream
models (Interweave and NW Genomics) are northern, and GP Connect was also developed in
collaboration with two northern GP system suppliers: **EMIS** (EMIS Web) and **TPP**
(SystmOne), both based in Leeds.

That reading could be wrong. The central assertion, that **these operational models sit
upstream of analytics and FDP**, fits established data analytics concepts:

| Concept | How it applies here |
|---|---|
| **Data contracts** | The FHIR and HL7 v2 profiles (UK Core, GP Connect, Interweave, NW Genomics, HSCIC ITK) already are the contracts between producers and consumers: structure, identifiers, codes and obligations |
| **Data mesh** | Data is owned by the domains that produce it (GP practices and their suppliers, NHS Trusts, laboratories). They publish it through those contracts, and analytic platforms such as FDP consume it |
| **Data engineering** | FDP ingest and transform pipelines are the downstream step that turns contracted operational data into analytic objects. They should not have to define the clinical content themselves |
{:.grid}

It may also fit NHS England statements about wanting to use **events** in future. But the belief
that this still needs to be done contradicts the event messaging already present around the
operational models: HL7 v2 ADT and order and result messages, FHIR Messaging and IHE workflow
profiles are all event-driven and in use today.

There is also an organisational issue. The data contracts (FHIR and HL7 v2 profiles, UK Core,
GP Connect) come from **NHS England** sources, not from FDP. Aligning the FDP CDM with them would
logically fit better inside NHS England, as one collaboration between its standards and
analytics teams, rather than being externalised.

## FDP as an analytic model

The FDP CDM is closest in purpose to **OMOP**, the OHDSI Common Data Model. Both take data
from operational systems, flatten it, and standardise it for analysis. Neither is used to send
data between organisations. The NHS CDM names OMOP, along with FHIR, HL7 and openEHR, as a
standard it works alongside, but no published mapping to any of them was found.

| OMOP CDM table | NHS FDP CDM objects | Upstream (FHIR) equivalent |
|---|---|---|
| `person` | [`Patient`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Patient) (+ history objects) | `Patient` |
| `visit_occurrence` | [`Admission`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Admission), [`Uec Attendance`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/UecAttendance), [`Outpatient Activity`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/OutpatientActivity) | `Encounter` |
| `visit_detail` | [`Consultant Episode`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ConsultantEpisode), [`Ward Stay`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/WardStay), [`Bed Stay`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/BedStay), [`Critical Care Period`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CriticalCarePeriod) | `Encounter` (`partOf`) |
| `condition_occurrence` | [`Patient Diagnosis`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/PatientDiagnosis), [`Comorbidity`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Comorbidity) | `Condition` |
| `procedure_occurrence` | [`Procedure`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Procedure) | `Procedure` |
| `measurement` | [`Test Result`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/TestResult), [`Observation`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Observation) | `Observation`, `DiagnosticReport` |
| `observation` | [`Finding`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Finding), [`Social And Personal Circumstance`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/SocialAndPersonalCircumstance), [`Scored Assessment`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ScoredAssessment) | `Observation` |
| `drug_exposure` | - | `MedicationRequest`, `MedicationStatement`, `MedicationAdministration` |
| `episode` | [`Cancer Pathway`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CancerPathway), [`Patient Pathway`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/PatientPathway) | `EpisodeOfCare` |
| `care_site`, `provider` | [`Site`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Site), [`Location`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Location), [`Care Professional`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CareProfessional) | `Location`, `Organization`, `Practitioner` |
{:.grid}

The difference is in vocabularies. OMOP maps every source code to one **standard concept**
(for example SNOMED CT for conditions, LOINC for measurements, RxNorm for drugs). The FDP CDM
keeps national and local codes side by side in separate properties and does not choose a
standard concept. It has no medication objects and no LOINC.

## Two regional FHIR IGs: data contracts built together

The NW Genomics IG and the Interweave IG are **published regional standards, each worked out in conjunction with
many NHS Trusts**. Interweave is a trading name, not a single organisation: its model is defined jointly by
organisations across Yorkshire & Humberside, and now several in the North Midlands. The NW Genomics IG is agreed
with the Trusts and laboratories of the North West genomics network.

**That collaboration is the important part.** It is the core pattern for establishing a
[data contract](19-DataEngineeringPatterns.md#data-contracts-fhir-profiles): the producers and consumers agree the structure, identifiers, codes and obligations
together, publish them once, and every system conforms to the same contract. A model written by one
organisation, or inside one platform, is a schema; a model agreed and published by the parties that exchange
the data is a contract.

**The contracts are also openly published,** another good pattern. Both IGs are public web pages that any
supplier, Trust or data platform, FDP included, can read and validate against without an account or an
agreement. In data mesh terms the contract is discoverable, addressable and self-describing
([data contracts](19-DataEngineeringPatterns.md#data-contracts-fhir-profiles)).

The two IGs are also close to each other: both are FHIR R4 on **UK Core**, both treat the **NHS Number** as
the primary patient identifier, and the NW Genomics [`Hospital Spell`](https://nw-gmsa.github.io/en/StructureDefinition-HospitalSpell.html) and [`Visit`](https://nw-gmsa.github.io/en/StructureDefinition-Visit.html) profiles are aligned with
Interweave's [Encounter](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Encounter.html) guidance. Interweave covers the general shared care record; NW Genomics covers ordering
and reporting. Together they are a common FHIR model across much of the North, grounded in what source systems
actually send, and a regional reference point for how the NHS CDM should map to UK Core.

## Primary care: GP Connect Access Record Structured

None of the other models covers primary care. **GP Connect Access Record: Structured** holds the
national model for the GP record. It is an API that lets another care setting retrieve a
patient's GP record as coded FHIR STU3 (CareConnect profiles), returned as a bundle with one
`List` per clinical area.

| GP Connect clinical area | FHIR STU3 resources | FHIR R4 module | NHS FDP CDM objects |
|---|---|---|---|
| Allergies | `AllergyIntolerance` | Clinical | [`Patient Allergy`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/PatientAllergy) |
| Medications and medical devices | `Medication`, `MedicationStatement`, `MedicationRequest` | Medications | - |
| Immunisations | `Immunization` | Medications | - |
| Problems | `Condition` (problem header) | Clinical | [`Patient Diagnosis`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/PatientDiagnosis), [`Comorbidity`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Comorbidity) |
| Consultations | `Encounter`, `List` (consultation structure) | Administration | - (no primary care encounter objects) |
| Uncategorised data | `Observation` (including blood pressure) | Diagnostics | [`Observation`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Observation), [`Finding`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Finding) |
| Investigations | `DiagnosticReport`, `Specimen`, `Observation` (test group, test result, filing comments), `ProcedureRequest` | Diagnostics | [`Test Result`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/TestResult) |
| Referrals | `ReferralRequest` | Workflow | [`Referral`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Referral) |
| Documents | `DocumentReference` (Access Document) | Foundation | [`Clinic Letter`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ClinicLetter), [`Clinical Note`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ClinicalNote) |
| Diary entries | `ProcedureRequest` | Workflow | - |
{:.grid}

Points that matter for this page:

- **Identifiers are strong.** NHS Number, ODS organisation and site codes, SDS user and role
  profile identifiers and GMC numbers are all used, and every resource MUST have a globally
  unique, persistent business identifier. **`ReferralRequest` carries the UBRN**
  (`https://fhir.nhs.uk/Id/ubr-number`), the same identifier FDP holds on `Referral`.
- **Investigations come from pathology EDIFACT.** The scope is results received by the GP system
  from the laboratory by EDIFACT message. `Specimen.accessionIdentifier` is the laboratory's
  identifier, as in the NW Genomics IG.
- **Coding includes legacy and supplier code systems:** SNOMED CT, Read v2, CTV3, dm+d, and
  supplier drug codes (EMIS, Egton, Multilex, Resip Gemscript). The FDP CDM also has CTV3
  properties, on `Finding` and `Observation` only, alongside SNOMED CT properties on the same
  objects. FDP does not say why; some source systems still hold CTV3 codes for observations.
- **The FDP CDM has no medications or immunisations.** These are core in GP Connect (and in
  Interweave).

## Three upstream models: primary care, secondary care and diagnostics

Taken together, GP Connect, Interweave and the NW Genomics IG cover the main care settings:

| Model | Represents | Notes |
|---|---|---|
| **GP Connect Access Record: Structured** | **Primary care** | The GP record as exposed by GP systems: allergies, medications, immunisations, problems, consultations, referrals, documents. Its investigations are secondary care pathology results as received by the GP (EDIFACT), so it also holds the primary care view of diagnostics |
| **Interweave** | **Secondary care**, and other settings outside primary care | Centred on acute care (inpatient, emergency and ambulatory encounters, vital signs, NEWS2), but it is a cross-setting shared care record: it also has social care profiles, `EpisodeOfCare` for community and mental health, and care plans |
| **NW Genomics IG** | **Diagnostics and workflow**, in a secondary care context | Laboratory diagnostics (genomics and pathology): ordering, specimens, reports and IHE LTW / ILW workflow. Secondary care appears as context (`Hospital Spell`, `Visit`). Imaging is not covered; NICIP appears only in Interweave |
{:.grid}

### Why the alignment is significant

- **Complementary coverage with little overlap.** GP Connect is strongest in the Clinical and
  Medications modules. Interweave is strongest in Administration (encounters, episodes of care,
  flags, scheduling) and vital signs. NW Genomics is strongest in Diagnostics and Workflow
  (`ServiceRequest`, `Task`, `Specimen`). Together they cover nearly every FHIR module.
- **Common lineage.** All three descend from **CareConnect**. GP Connect is still on CareConnect
  STU3. Interweave started on it and moved to UK Core R4, CareConnect's successor. NW Genomics
  builds on UK Core and explicitly aligns its encounter profiles with Interweave.
- **A common identifier backbone.** NHS Number (`https://fhir.nhs.uk/Id/nhs-number`) and ODS
  codes are used in all three. The UBRN is on GP Connect `ReferralRequest` and on the FDP
  `Referral`.
- **The overlaps are the alignment test points.** Where the models do overlap is exactly where
  a canonical model must be consistent (see the table below).

| Concept | GP Connect | Interweave | NW Genomics |
|---|---|---|---|
| Patient | `Patient` (CareConnect) | [`InterweavePatient`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Patient.html) | [`Patient`](https://nw-gmsa.github.io/en/StructureDefinition-Patient.html) |
| Encounter | `Encounter` (consultation) | [`InterweaveEncounter`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Encounter.html) | [`Hospital Spell`](https://nw-gmsa.github.io/en/StructureDefinition-HospitalSpell.html), [`Visit`](https://nw-gmsa.github.io/en/StructureDefinition-Visit.html) |
| Condition | `Condition` (problem header) | [`InterweaveCondition`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Condition.html) | [`Condition`](https://nw-gmsa.github.io/en/StructureDefinition-Condition.html) |
| Referral / order | `ReferralRequest`, `ProcedureRequest` | [`InterweaveServiceRequest`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-ServiceRequest.html) | [`ServiceRequest`](https://nw-gmsa.github.io/en/StructureDefinition-ServiceRequest.html) (+ [`Task`](https://nw-gmsa.github.io/en/StructureDefinition-Task.html)) |
| Results | `DiagnosticReport`, `Specimen`, `Observation` | [`InterweaveDiagnosticReport`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-DiagnosticReport.html), [`InterweaveObservation`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Observation.html) | [`DiagnosticReport`](https://nw-gmsa.github.io/en/StructureDefinition-DiagnosticReport.html), [`Specimen`](https://nw-gmsa.github.io/en/StructureDefinition-Specimen.html), [`Observation`](https://nw-gmsa.github.io/en/StructureDefinition-Observation.html) |
{:.grid}

The same pathology result is seen by the laboratory (NW Genomics), the shared care record
(Interweave) and the GP (GP Connect). It is the clearest single test of whether the three
models agree.

### Where they are not yet aligned

| Area | Difference |
|---|---|
| FHIR version | GP Connect is STU3; Interweave and NW Genomics are R4. STU3 `ProcedureRequest` and `ReferralRequest` both became `ServiceRequest` in R4 |
| Identifiers | NW Genomics types its identifiers (`MR`, `AN`, `PLAC`, `FILL`). Interweave uses untyped, ODS-prefixed local identifiers. GP Connect requires globally unique persistent identifiers with supplier-specific systems |
| Explicit alignment | Only NW Genomics to Interweave (encounters) is stated in the profiles. Alignment with GP Connect comes from shared heritage, not design |
| Diagnostics scope | Laboratory diagnostics are modelled in depth (NW Genomics); imaging only has NICIP coding (Interweave) |
{:.grid}

### Pointing to another canonical model: the NHS Operational Core Model

Combined, the three describe an **operational canonical model**: UK Core as the base, plus the
identifier, workflow (IHE) and terminology rules that UK Core leaves out. The argument is
clearer with three layers made explicit:

| Layer | What it is | Examples |
|---|---|---|
| **1. UK Core** | The foundational FHIR profiles and constraints | UK Core R4 (and CareConnect STU3 before it) |
| **2. NHS Operational Core Model** | The shared semantics, identifiers, terminology, workflow and cross-standard contracts used between organisations. Implemented through FHIR, HL7 v2 and other standards | GP Connect, Interweave, NW Diagnostic Core (NW Genomics IG), HSCIC ITK HL7 v2 specifications; identifier rules (NHS Number, Local Patient Identifier, spell, placer / filler); national code systems; IHE workflow profiles |
| **3. Downstream models** | Purpose-specific representations for analytics and applications | NHS FDP CDM, OMOP, and the NHS CDM |
{:.grid}

The **NHS CDM** is placed in layer 3. NHS England describes it as the national logical reference
model and the FDP CDM as a subset of it. In practice it is shaped by analytic and product needs,
and it is filling the gap in layer 2 from the downstream side.

Layer 2 does not compete with UK Core. It is the layer that makes UK Core usable end to end
across primary care, secondary care and diagnostics. This is close to what CareConnect
originally set out to be, and that work is unfinished. With Interweave and NW Genomics both in
the North and GP Connect national, the [shared model across the
North](#two-regional-fhir-igs-data-contracts-built-together) already has primary care covered nationally.

**The missing piece is not another destination for data, but a consistently defined
operational model upstream of those destinations.**

Such a model would separate operational interoperability from analytical data engineering
more clearly:

- **Source systems and their integration interfaces** publish data against consistent
  operational contracts.
- **Data engineering pipelines** then map and transform that data into the FDP CDM or other
  analytic models as required.
- **Clinical meaning and essential identifiers** are established as far upstream as possible,
  rather than being recreated independently in each receiving platform.

The central question is therefore not whether the NHS needs another canonical data model. It is
whether it needs to **recognise, formalise and govern the operational core model** that already
connects existing national and regional standards to the analytic platforms built on them.
Aligning NHS England's interoperability standards and data engineering architecture around this
model could:

- reduce duplicated integration effort,
- improve data quality and lineage,
- give a more sustainable foundation for operational applications, shared care records,
  national data services and analytics.

## Identifiers and codes, and national code systems

The comparison of identifiers (NHS Number, MRN, the Hospital Provider Spell Identifier, Order Placer and
Filler numbers, referral identifiers) and of the national code systems each model uses is in
[Annex A: Identifiers and Codes, the Links Between the Models](AnnexA-IdentifiersAndCodes.md).

## Comparison by FHIR module

FHIR R4 groups its resources into modules: [Administration](https://hl7.org/fhir/R4/administration-module.html),
[Clinical](https://hl7.org/fhir/R4/clinicalsummary-module.html),
[Diagnostics](https://hl7.org/fhir/R4/diagnostics-module.html),
[Workflow](https://hl7.org/fhir/R4/workflow-module.html) and others (Medications, Financial,
Foundation). This section uses the same modules to group all 118 FDP CDM objects and the
profiles in the two FHIR IGs.

Notes on the tables:

- **NW Genomics** and **Interweave** columns name the profile where the IG has one. "-" means
  the IG has no profile for that resource (the base or UK Core resource could still be used).
- **FDP CDM** objects are assigned to the FHIR resource they are closest to. This is a
  concept-level grouping, not a field mapping. Several FDP objects split one FHIR resource
  (for example history objects), and some combine several.
- FHIR lists scheduling (`Appointment`, `Schedule`, `Slot`) in both the Administration and
  Workflow modules. This page puts it under [Workflow](#workflow).

### Coverage summary

| FHIR module | NW Genomics FHIR IG | Interweave FHIR IG | NHS FDP CDM | FDP objects |
|---|---|---|---|---|
| [Administration](#administration) | Patient, practitioner and organisation; spell and visit encounters | Broad: patient, encounters, episodes of care, flags, directory | **Strongest area**: patient history, spells, ward and bed stays, UEC, critical care, staff and estate | 43 |
| [Clinical](#clinical) | Condition, Procedure, FamilyMemberHistory | Condition, Procedure, AllergyIntolerance, CarePlan | Diagnoses, allergies, procedures, maternity, cancer treatment, care plans, MDTs, social circumstances | 19 |
| [Diagnostics](#diagnostics) | **Strongest area**: orders, specimens, reports, laboratory and genomic observations | Reports and observations, vital signs, NEWS2 | Flat test results, histology, radiology, endoscopy, vital signs, findings | 6 |
| [Workflow](#workflow) | [`ServiceRequest`](https://nw-gmsa.github.io/en/StructureDefinition-ServiceRequest.html) and [`Task`](https://nw-gmsa.github.io/en/StructureDefinition-Task.html) order hierarchy (IHE LTW / ILW) | [`ServiceRequest`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-ServiceRequest.html), [`Appointment`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Appointment.html), [`Schedule`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Schedule.html), [`Slot`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Slot.html) | Referrals, waiting lists, theatre and clinic scheduling, booking and transfer requests | 38 |
| [Medications](https://hl7.org/fhir/R4/medications-module.html) | - | [`MedicationRequest`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-MedicationRequest.html), [`MedicationAdministration`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-MedicationAdministration.html) | **None** | 0 |
| [Foundation - documents](#foundation---documents) | [`DocumentReference`](https://nw-gmsa.github.io/en/StructureDefinition-DocumentReference.html), [`Composition`](https://nw-gmsa.github.io/en/StructureDefinition-Composition-GenomicReport.html) (genomic report), [`QuestionnaireResponse`](https://nw-gmsa.github.io/en/StructureDefinition-QuestionnaireResponse.html) | [`DocumentReference`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-DocumentReference.html), [`QuestionnaireResponse`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-QuestionnaireResponse.html) | Letters, clinical notes, fit notes | 4 |
| [Platform objects](#fdp-platform-objects) | - | - | Permissions, settings, change logs, refresh times | 8 |
| **Total** | | | | **118** |
{:.grid}

The pattern is clear. **The NW Genomics IG is strongest in Diagnostics and Workflow (orders).
The FDP CDM is strongest in Administration and Workflow (waiting lists and scheduling).** The
two meet in Administration, mainly on `Patient` and the hospital spell. Interweave sits between
them, covering Administration and Clinical as a shared care record would.

### Administration

#### Patient registers

| FHIR resource | NW Genomics | Interweave | NHS FDP CDM objects | Notes |
|---|---|---|---|---|
| `Patient` | [`Patient`](https://nw-gmsa.github.io/en/StructureDefinition-Patient.html) | [`InterweavePatient`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Patient.html) | [`Patient`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Patient), [`Patient Identifier History`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/PatientIdentifierHistory), [`Patient Name History`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/PatientNameHistory), [`Patient Address History`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/PatientAddressHistory), [`Patient Contact Method History`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/PatientContactMethodHistory) | **Closest match across all three.** All carry NHS Number and verification status, date of birth, ethnic category and phenotypic sex. FHIR keeps history inside the resource (`identifier.period`, `name.period`); FDP splits it into history objects |
| `Patient.generalPractitioner` | `Patient.generalPractitioner` | **Discouraged** (managed nationally) | [`Gp Practice Registration`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/GpPracticeRegistration) | |
| `RelatedPerson` | [`RelatedPerson`](https://nw-gmsa.github.io/en/StructureDefinition-RelatedPerson.html) | [`RelatedPerson`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-RelatedPerson.html) | [`Patient Relationship History`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/PatientRelationshipHistory) | |
{:.grid}

#### Encounters and episodes of care

FHIR calls these "clinical categorization resources". This is where the three models differ
most. See [Encounters, spells and episodes](#encounters-spells-and-episodes) below.

| FHIR resource | NW Genomics | Interweave | NHS FDP CDM objects | Notes |
|---|---|---|---|---|
| `Encounter` - inpatient spell | [`Hospital Spell`](https://nw-gmsa.github.io/en/StructureDefinition-HospitalSpell.html) | [`InterweaveEncounter`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Encounter.html) (class IMP) | [`Admission`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Admission) | NHS DD Hospital Provider Spell |
| `Encounter` - part of a spell | [`Visit`](https://nw-gmsa.github.io/en/StructureDefinition-Visit.html) (`partOf` Hospital Spell) | [`InterweaveEncounter`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Encounter.html) (`partOf`, one level only) | [`Consultant Episode`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ConsultantEpisode), [`Ward Stay`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/WardStay), [`Bed Stay`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/BedStay), [`Home Leave`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/HomeLeave), [`Critical Care Period`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CriticalCarePeriod), [`Critical Care Daily Summary`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CriticalCareDailySummary) | `Critical Care Daily Summary` also carries clinical scores |
| `Encounter.location` history | - | `Encounter.location` | [`Bed History`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/BedHistory), [`Uec Location History`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/UecLocationHistories) | |
| `Encounter` - emergency | [`Visit`](https://nw-gmsa.github.io/en/StructureDefinition-Visit.html) | [`InterweaveEncounter`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Encounter.html) (class EMER) | [`Uec Attendance`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/UecAttendance) | NHS DD Emergency Care Attendance |
| `Encounter` - outpatient / ambulatory | [`Visit`](https://nw-gmsa.github.io/en/StructureDefinition-Visit.html) | [`InterweaveEncounter`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Encounter.html) (class AMB) | [`Outpatient Activity`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/OutpatientActivity), [`Ward Attendance`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/WardAttendance) | |
| `Encounter` - virtual ward | - | - | [`Virtual Ward Stay`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/VirtualWardStay) | |
| `EpisodeOfCare` | - (base reference from [`Hospital Spell`](https://nw-gmsa.github.io/en/StructureDefinition-HospitalSpell.html)) | [`InterweaveEpisodeOfCare`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-EpisodeOfCare.html) | [`Patient Pathway`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/PatientPathway), [`Cancer Pathway`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CancerPathway) | FDP `Patient Pathway` starts when a referral is accepted and links to RTT periods |
| `Flag` | - | [`InterweaveFlag`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Flag.html) | [`Patient Alert`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/PatientAlert), [`Safeguarding Vulnerability Factor`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/SafeguardingVulnerabilityFactor), [`Alert Dismissal Reason`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ShoAlertDismissalReason), [`Alert User Groups`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CcsAlertUserGroups) | |
| `Account` / Financial | - | - | [`Overseas Visitor Charging Category Period`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/OverseasVisitorChargingCategoryPeriod) | FHIR Financial module (`Account`, `Coverage`) |
{:.grid}

#### Service provider directory

| FHIR resource | NW Genomics | Interweave | NHS FDP CDM objects | Notes |
|---|---|---|---|---|
| `Practitioner` | [`Practitioner`](https://nw-gmsa.github.io/en/StructureDefinition-Practitioner.html) | [`Practitioner`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Practitioner.html) | [`Care Professional`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CareProfessional), [`Employee`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Employee) | |
| `PractitionerRole` | [`PractitionerRole`](https://nw-gmsa.github.io/en/StructureDefinition-PractitionerRole.html) | [`PractitionerRole`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-PractitionerRole.html) | [`Assigned Care Professional`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/AssignedCareProfessional), [`Team Member`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CdmTeamMember), [`Team Membership`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CdmTeamMembership) | `Assigned Care Professional` links a professional to a patient's care, closer to `CareTeam.participant` or `Encounter.participant` |
| `Organization` | [`Organization`](https://nw-gmsa.github.io/en/StructureDefinition-Organization.html) | [`Organization`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Organization.html) | [`Team`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CdmTeam), [`Site`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Site) | Most FDP objects also carry `Source Org Codes` instead of an organisation reference |
| `HealthcareService` | - | [`HealthcareService`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-HealthcareService.html) | [`Care Service`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CareService), [`Ers Service`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ErsService), [`Virtual Ward`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/VirtualWard), [`Clinic Type`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ClinicType) | `Ers Service` is a service from the NHS e-Referral Service directory |
| `Location` | - | [`Location`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Location.html) | [`Location`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Location), [`Ward`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Ward), [`Room`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Room), [`Bed`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Bed) | |
| Terminology (`CodeSystem`) | - | - | [`Specialty`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Specialty) | In FHIR this is a coded value (e.g. `PractitionerRole.specialty`), not a resource |
{:.grid}

### Clinical

| FHIR resource | NW Genomics | Interweave | NHS FDP CDM objects | Notes |
|---|---|---|---|---|
| `AllergyIntolerance` | - | [`InterweaveAllergyIntolerance`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-AllergyIntolerance.html) | [`Patient Allergy`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/PatientAllergy) | |
| `Condition` | [`Condition`](https://nw-gmsa.github.io/en/StructureDefinition-Condition.html) | [`InterweaveCondition`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Condition.html) | [`Patient Diagnosis`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/PatientDiagnosis), [`Comorbidity`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Comorbidity), [`Disability`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Disability), [`Injury`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Injury), [`Special Educational Need`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/SpecialEducationalNeed) | UK profiles often record disability and special needs as `Condition` or `Observation`; there is no single rule |
| `Condition` / `EpisodeOfCare` - pregnancy | - | [`Observation`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Observation.html) (pregnancy EDD) | [`Pregnancy`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Pregnancy), [`Labour`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Labour), [`Birth`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Birth) | FHIR has no maternity-specific resources; these are usually `EpisodeOfCare`, `Encounter`, `Procedure` and `Observation` |
| `Procedure` | [`Procedure`](https://nw-gmsa.github.io/en/StructureDefinition-Procedure.html) | [`InterweaveProcedure`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Procedure.html) | [`Procedure`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Procedure), [`Procedure Status`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ProcedureStatus), [`Procedure Type`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ProcedureType), [`Cancer Treatment`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CancerTreatment) | `Procedure Type` is a coded list (terminology) |
| `FamilyMemberHistory` | [`FamilyMemberHistory`](https://nw-gmsa.github.io/en/StructureDefinition-FamilyMemberHistory.html) | - | - | Genomics-specific in NW Genomics |
| `CarePlan` | - | [`InterweaveCarePlan`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-CarePlan.html) | [`Community Care Plan`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CommunityCarePlan), [`Child Protection Plan`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ChildProtectionPlan) | |
| `CareTeam` | - | - | [`Mdt Meeting`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/mdtMeeting) | An MDT meeting is also an `Encounter` in some designs |
| `RiskAssessment` / scored `Observation` | - | [`Observation`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Observation.html) (NEWS2 score) | [`Scored Assessment`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ScoredAssessment) | NHS DD Assessment Tool. Could also be `QuestionnaireResponse` |
| `Observation` (social history) | - | - | [`Social And Personal Circumstance`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/SocialAndPersonalCircumstance) | FHIR puts social history `Observation`s in Diagnostics; listed here as it is clinical context |
| No core resource | - | - | [`Mental Health Act Legal Status`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/MentalHealthActLegalStatus) | In UK FHIR usually an extension or `EpisodeOfCare` / `Consent` |
{:.grid}

### Diagnostics

| FHIR resource | NW Genomics | Interweave | NHS FDP CDM objects | Notes |
|---|---|---|---|---|
| `ServiceRequest` (diagnostic order) | [`ServiceRequest`](https://nw-gmsa.github.io/en/StructureDefinition-ServiceRequest.html) (genomic test order) | [`InterweaveServiceRequest`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-ServiceRequest.html) | - | **No order object in FDP.** Order status, ordering specialty and laboratory number are properties on `Test Result` |
| `DiagnosticReport` + `Observation` | [`DiagnosticReport`](https://nw-gmsa.github.io/en/StructureDefinition-DiagnosticReport.html), [`Laboratory Analyte Result`](https://nw-gmsa.github.io/en/StructureDefinition-LaboratoryAnalyteResult.html) | [`InterweaveDiagnosticReport`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-DiagnosticReport.html), [`InterweaveObservation`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Observation.html) | [`Test Result`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/TestResult) | FDP `Test Result` is one flat row per result (name, value, unit, normal range, status) |
| `DiagnosticReport` - specialist | [`DiagnosticReport`](https://nw-gmsa.github.io/en/StructureDefinition-DiagnosticReport.html) | [`InterweaveDiagnosticReport`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-DiagnosticReport.html) | [`Histology`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Histology), [`Endoscopy`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Endoscopy), [`Radiology Exam`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/RadiologyExam) | One FDP object per discipline. `Radiology Exam` is also close to `ImagingStudy` |
| `Observation` - vital signs | - | Vital signs profiles (BP, heart rate, SpO2, temperature, NEWS2, ACVPU) | [`Observation`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Observation) | FDP `Observation` is vital signs only and explicitly excludes investigations |
| `Observation` - clinical finding | - | [`InterweaveObservation`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Observation.html) | [`Finding`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Finding) | FDP: "clinically observed states ... not direct measurements", e.g. frailty, mobility |
| `Observation` - genomic | Variant, Genotype, Haplotype, Molecular Consequence, Diagnostic / Therapeutic Implication | - | - | **Gap in FDP** |
| `Specimen` | [`Specimen`](https://nw-gmsa.github.io/en/StructureDefinition-Specimen.html) | - | - | **Gap in FDP** |
| `MolecularSequence`, `ImagingStudy`, `BodyStructure` | - | - | - | |
{:.grid}

### Workflow

#### Requests and tasks

| FHIR resource | NW Genomics | Interweave | NHS FDP CDM objects | Notes |
|---|---|---|---|---|
| `ServiceRequest` (referral) | [`ServiceRequest`](https://nw-gmsa.github.io/en/StructureDefinition-ServiceRequest.html) (Genetic Clinical Referral) | [`InterweaveServiceRequest`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-ServiceRequest.html), `EpisodeOfCare.referralRequest` | [`Referral`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Referral), [`Uec Referral`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/UecReferral) | FDP `Referral` is scoped to outpatient referrals |
| `ServiceRequest` / `Task` (transfer of care) | [`ServiceRequest`](https://nw-gmsa.github.io/en/StructureDefinition-ServiceRequest.html) + [`Task`](https://nw-gmsa.github.io/en/StructureDefinition-Task.html) (LAB-35 / LAB-36 sub-orders) | - | [`Inter-Provider Transfer`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/InterProviderTransfer), [`Transfer Of Care Request`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/TransferOfCareRequest) | Both describe care moving between providers or services. NW Genomics treats each boundary as a new order (see [Order hierarchy](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/OrderHierarchyServiceRequestAndTask.md)) |
| `Task` | [`Task`](https://nw-gmsa.github.io/en/StructureDefinition-Task.html), [`WorkOrder`](https://nw-gmsa.github.io/en/StructureDefinition-WorkOrder.html) | - | [`Booking Request`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/BookingRequest), [`Booking Request Comment`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/BookingRequestComment) | `Booking Request` asks for an inpatient encounter to be booked, moved or cancelled in a theatre session |
{:.grid}

#### Waiting lists

FHIR has no waiting-list resource. A waiting list entry is usually a `ServiceRequest` (what is
needed) with an `EpisodeOfCare` (`status = waitlist`) or a planned `Encounter`. The FDP CDM has
a detailed waiting-list model, and its `Encounter` object belongs here rather than under
Administration.

| FHIR resource | NW Genomics | Interweave | NHS FDP CDM objects | Notes |
|---|---|---|---|---|
| `ServiceRequest` + planned `Encounter` | - | [`EpisodeOfCare`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-EpisodeOfCare.html) (`waitlist`) | [`Encounter`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Encounter), [`Eal Entry`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/EalEntry), [`Admission Offer`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/AdmissionOffer) | FDP `Encounter` = elective admission list entry. `Eal Entry` holds the same content plus RTT metadata |
| `List` / `Group` | - | - | [`Waitlist`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Waitlist), [`Waitlist Entry`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/WaitlistEntry), [`Diagnostics Waitlist Entry`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/DiagnosticsWaitlistEntry), [`Waiting List - Helper`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ShoUnbookedPatient), [`Waiting List Metric`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ShoWaitlistMetric) | Every FDP `Encounter` and `Outpatient Activity` must have a `Waitlist Entry` |
| `Flag` / `Task` (validation) | - | - | [`Waiting List Alert V2`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/_inpatientWaitingListAlertV2), [`Waiting List Alert Comment`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ShoWaitlistAlertComment), [`Encounter Confirmed Waiter`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ShoEncounterConfirmedWaiter), [`Confirmed Waiter Validation Outcome`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ShoConfirmedWaiterValidationOutcome), [`Close Encounter Reason`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ShoCloseEncounterReason), [`Close Encounter Evidence Source`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ShoCloseEncounterEvidenceSource), [`Encounter Priority Change Option`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/EncounterPriorityChangeOption) | Waiting list validation workflow |
| `Annotation` (notes on a resource) | - | - | [`Encounter Scheduling Comment`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ShoEncounterSchedulingComment), [`Pathway Comment`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CdmPathwayComment), [`Cancer Pathway Note`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CancerPathwayNote), [`Cancer Tracking Comment`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CancerTrackingComment) | In FHIR these are usually `note` elements, not separate resources |
{:.grid}

#### Scheduling

| FHIR resource | NW Genomics | Interweave | NHS FDP CDM objects | Notes |
|---|---|---|---|---|
| `Appointment` | - | [`InterweaveAppointment`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Appointment.html) | [`Appointment`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Appointment), [`Theatre Booking`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/TheatreBooking), [`Room Booking`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/RoomBooking) | |
| `Schedule` | - | [`InterweaveSchedule`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Schedule.html) | [`Clinic Session`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ClinicSession), [`Theatre Session`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/TheatreSession), [`Staff Unavailability`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/StaffUnavailability) | |
| `Slot` | - | [`InterweaveSlot`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Slot.html) | [`Clinic Slot`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ClinicSlot) | |
| `Task` (session management) | - | - | [`Theatre Session Action`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ShoTheatreAction), [`Theatre Session Action Type`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ShoTheatreActionType), [`Theatre Session Comment`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/TheatreSessionComment), [`Theatre Action Comment`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ShoTheatreActionComment), [`Reviewed Theatre Sessions`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CcsReviewedTheatreSessions), [`Reviewed Theatre Session Bookings`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CcsReviewedTheatreSessionBookings) | Theatre list management in FDP products |
{:.grid}

### Foundation - documents

| FHIR resource | NW Genomics | Interweave | NHS FDP CDM objects | Notes |
|---|---|---|---|---|
| `DocumentReference` / `Composition` | [`DocumentReference`](https://nw-gmsa.github.io/en/StructureDefinition-DocumentReference.html), [`Composition`](https://nw-gmsa.github.io/en/StructureDefinition-Composition-GenomicReport.html) (genomic report) | [`DocumentReference`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-DocumentReference.html) | [`Clinic Letter`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ClinicLetter), [`Clinical Note`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ClinicalNote), [`Mdt Note`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/MdtNote), [`Emed3 Fit Note`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/EMed3FitNote) | `Emed3 Fit Note` is the electronic fit note; there is no FHIR core resource for it |
{:.grid}

### FDP platform objects

These objects support FDP applications and have no clinical equivalent in the FHIR IGs. In
FHIR the nearest concepts are security labels, `Provenance` and `AuditEvent`, which sit outside
the clinical model.

| NHS FDP CDM objects | Purpose |
|---|---|
| [`Module Permissioning`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CdmModulePermissioning), [`Object Permissioning`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CdmObjectPermissioning) | Access control within FDP |
| [`Trust Setting`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/TrustSetting), [`User Preference`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/UserPreference) | Application configuration |
| [`Change Log Request`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ChangeLogRequest), [`Validated Changelog`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ValidatedChangelog), [`Validated Change Log Comment`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/ValidatedChangeLogComment) | User edits and their validation |
| [`Dataset Refresh Time`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/DatasetRefreshTime) | When source data was last loaded |
{:.grid}

## Encounters, spells and episodes

This is the main area where the same words mean different things.

### "Encounter"

| Model | What "Encounter" means |
|---|---|
| FHIR (both IGs) | Any interaction between a patient and a provider: an inpatient stay, an A&E attendance, an outpatient contact. Interweave: "a change in care-setting constitutes a change of Encounter" |
| NHS FDP CDM | "All encounters, either booked or unbooked, for patients who have or will receive treatment at the trust. The minimum scope ... should be those that relate to present or past entries on the trust Elective Admission List." Its properties (Admission Offer Timestamp, Has TCI, Intended Primary Procedure, Clinical Priority, Estimated Total Theatre Time) make it mainly a **planned elective admission / waiting list entry** |
{:.grid}

**The FDP `Encounter` is not the FHIR `Encounter`.** A FHIR `Encounter` for an A&E attendance
maps to FDP `Uec Attendance`. An outpatient contact maps to `Outpatient Activity`. An
inpatient stay maps to `Admission`. The FDP `Encounter` is closer to a FHIR `Encounter` with
`status = planned` plus the `ServiceRequest` (or `EpisodeOfCare` with `status = waitlist`)
that put the patient on the list.

### "Episode"

| Term | Model | Meaning |
|---|---|---|
| Hospital Provider Spell | NHS DD; FDP `Admission`; NW Genomics `Hospital Spell` | One continuous inpatient stay in one provider |
| Consultant Episode | NHS DD; FDP `Consultant Episode` | Part of a spell under one consultant. A spell contains one or more consultant episodes |
| `EpisodeOfCare` | FHIR; Interweave `EpisodeOfCare` | A period during which an organisation is responsible for a patient's care for a problem. It may span months and many encounters. Each organisation creates its own `EpisodeOfCare` when it accepts a referral |
| Patient Pathway | FDP `Patient Pathway` | A patient's care journey within a trust for one clinical issue, created when a referral is accepted (linked to RTT periods) |
{:.grid}

**The FHIR `EpisodeOfCare` is not the NHS Consultant Episode.** `EpisodeOfCare` is closer to
the FDP `Patient Pathway`. A consultant episode, in FHIR, would be an `Encounter` that is
`partOf` the spell `Encounter`. The NW Genomics `Visit` → `Hospital Spell` `partOf` link
supports this. Interweave allows only one level of `partOf`, which is enough for spell →
consultant episode but not for spell → consultant episode → ward stay.

### Grouping compared

```mermaid
flowchart TB
    subgraph FHIR["FHIR (NW Genomics / Interweave)"]
        EOC[EpisodeOfCare] --- SP[Encounter<br/>Hospital Spell]
        SP -->|partOf| V[Encounter<br/>Visit / consultant episode]
        EOC --- OP[Encounter<br/>outpatient AMB]
        EOC --- AE[Encounter<br/>emergency EMER]
    end
    subgraph FDP["NHS FDP CDM"]
        PP[Patient Pathway] --- RF[Referral]
        PP --- ENC[Encounter<br/>elective waiting list]
        ENC --- ADM[Admission<br/>spell]
        ADM --- CE[Consultant Episode]
        ADM --- WS[Ward Stay / Bed Stay]
        PP --- OPA[Outpatient Activity]
        UEC[Uec Attendance]
    end
```

The links in the FDP half are simplified: the exact relationships are in the
[CDM graph](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/canonical-data-model).

## Structural differences that affect mapping

| Area | FHIR IGs | NHS FDP CDM |
|---|---|---|
| Shape | Normalised: results reference orders, orders reference patients and encounters | Denormalised: e.g. [`Test Result`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/TestResult) carries order status, ordering specialty and laboratory number on one row |
| History | Held inside the resource (`identifier.period`, `name.period`) or as versions | Separate `... History` objects |
| Organisation | `Organization` references, ODS-prefixed local identifiers (Interweave) | `Source Org Codes`, `Source Org Names`, `Source System Names` properties on each object, and `Allowed Org Group Ids` for access control |
| Coding | `CodeableConcept` with system and code (SNOMED CT, NHS DD value sets) | Separate `... Code`, `... Description` and `... Local Code` properties |
| Lifecycle | `status` and workflow resources (`Task`) | Status flags and derived properties (e.g. `Has Future Tci`, `Is Booked`), many marked as derivable |
| Identifiers | Business identifiers from the source system | String primary keys per object, plus source identifiers |
{:.grid}

These are normal differences between an exchange model and an analytical / application model.
They are not defects in either. They do mean that any feed from FHIR into FDP is a
transform (flatten, split history, resolve references to keys), not a direct load.

## Open questions

1. Should NHS England recognise, formalise and govern an **NHS Operational Core Model** between
   UK Core and downstream models (identifier rules, workflow, terminology and cross-standard
   contracts)? Aligning GP Connect, Interweave and NW Genomics could be the starting point,
   beginning with the pathology result that all three represent.
2. Will the clinical coding requirements in the FDP CDM (for example SNOMED CT for findings,
   injuries, allergies and languages) be taken into UK Core and the HL7 v2 IGs, so that source
   systems send them coded? Who in NHS England owns that route?
3. Will the FDP CDM adopt the NHS England code sets already used upstream: NICIP for radiology,
   the National Genomic Test Directory for genomic tests, and dm+d for medications?
4. Should the North (Interweave regions and NW Genomics) put forward its combined FHIR model
   as a reference for the NHS CDM to UK Core mapping, and as a shared upstream contract for
   FDP feeds in those regions?
5. Should the FDP CDM add an explicit **Hospital Provider Spell Identifier** on `Admission`,
   and **Order Placer / Filler Numbers** on `Test Result` (or a new order object), so that FDP
   data can be joined back to Trust EPRs and to FHIR `ServiceRequest` / `DiagnosticReport`?
6. Do all Trusts feeding the region follow the HSCIC ITK use of `PV1-19` for the hospital
   spell, and should the FHIR identifier type for the spell be something other than `AN`
   (account), so it is not read as a billing account?
7. Should Interweave type its local identifiers (`AN`, `VN`, `PLAC`, `FILL`), so placer and
   filler numbers and spell and visit numbers can be told apart?
8. Will NHS England publish a mapping between the NHS CDM / FDP CDM and UK Core FHIR? The
   NHS CDM says it is "standards aligned", but no mapping was found.
9. Should regional FHIR exchanges (NW Genomics ROX, shared care records such as Interweave)
   be a source for FDP, or should FDP continue to take data only from trust source systems?
10. Is there a plan to add pathology and genomics order and result objects (orders, specimens,
   structured genomic results) to the CDM?
11. Is the FDP use of the name `Encounter` for elective waiting list entries fixed, or could it
   be renamed to avoid confusion with FHIR `Encounter`?
