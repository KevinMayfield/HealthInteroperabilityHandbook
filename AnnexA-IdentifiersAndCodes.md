# Annex A: Identifiers and Codes, the Links Between the Models

<div class="alert alert-danger" role="alert">
This is for information and analysis purposes only and is not in active development. It is a discussion paper.
</div>

*This annex is reference material for [Chapter 16: Data Engineering](16-DataEngineering.md#some-good-news-a-common-root)
and [Chapter 21: Monitoring Network Performance](21-MonitoringNetworkPerformance.md#putting-the-contract-in-the-wrong-place).*

It compares how identifiers and codes are held in the operational models used **between**
organisations and in the analytic model used **downstream**:

- **HL7 v2**, following the HSCIC ITK HL7 v2 specifications;
- the **[NW Genomics FHIR IG](https://nw-gmsa.github.io/en/)**, for diagnostics and workflow;
- the **[Interweave FHIR IG](https://fhir.interweavedigital.com/R4/index.html)**, a shared care record model defined jointly by organisations in Yorkshire & Humberside and the North Midlands;
- **GP Connect Access Record: Structured**, for primary care (code systems only);
- the **[NHS FDP Canonical Data Model](https://cdm.solutionexchange.federateddataplatform.nhs.uk/)** (FDP CDM), the analytic model of the NHS Federated Data Platform.

These are "the models" below. It is taken from the research note
[NHS FDP Canonical Data Model and the upstream operational models](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/FDPCanonicalDataModel.md);
the rest of that note, including the comparison by FHIR module, is
[Annex B](AnnexB-FDPCanonicalDataModel.md).

<details>
<summary><strong>Glossary</strong></summary>

- **FDP**: NHS Federated Data Platform, NHS England's data platform, with an instance in each participating trust or ICB.
- **CDM**: Canonical Data Model. The **NHS CDM** is a national logical model; the **FDP CDM** is the subset of it implemented inside FDP.
- **UK Core**: the national FHIR R4 base profiles for England.
- **NICIP**: National Interim Clinical Imaging Procedure codes, the NHS England code set for imaging examinations.
- **National Genomic Test Directory**: NHS England's list of commissioned genomic tests and clinical indications.
- **Hospital Provider Spell**: the NHS Data Dictionary term for an inpatient stay.

</details>

The three models are shaped differently, but **identifiers and codes pass through every
transformation unchanged**. They are the values that NHS Trust EPRs, HL7 v2 feeds, the FHIR IGs
and the FDP CDM all hold. They are the join keys between the models. If they are carried
consistently, data from all three can be linked. If they are not, records cannot be joined or,
worse, are falsely merged (see [Chapter 7: The patient wagon](07-CoreDataModel.md#the-patient-wagon)).

Most of these identifiers are defined in the **NHS Data Dictionary**. That is the shared
reference point for all three models and for HL7 v2.

## Key identifiers

| Identifier (NHS Data Dictionary) | HL7 v2 | NW Genomics FHIR IG | Interweave FHIR IG | NHS FDP CDM | Notes |
|---|---|---|---|---|---|
| **NHS Number** | `PID-3` (CX.5 = `NH`) | [NHS Identifier](https://nw-gmsa.github.io/en/StructureDefinition-NHSIdentifier.html): `Patient.identifier`, system `https://fhir.nhs.uk/Id/nhs-number` | `identifier:nhsNumber` 1..1, with verification status | `Patient.NHS Number`, `NHS Number Status Indicator`; also on [`Patient Pathway`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/PatientPathway) | **The only identifier with a national system.** Consistent across all models |
| **Local Patient Identifier** (MRN, hospital number) | `PID-3` (CX.5 = `MR`, CX.4 = Trust ODS code) | [Medical Record Number](https://nw-gmsa.github.io/en/StructureDefinition-MedicalRecordNumber.html): type `MR`, assigner = Trust ODS code, Trust-specific system URI | No named slice. Extra identifiers allowed | `Patient.Local Patient ID` + `Local Patient ID Organisation ODS Code`; **also** `Patient.MRN`; [`Patient Identifier History`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/PatientIdentifierHistory) (type, assigning authority, validity) | Key identifier inside every Trust EPR. Only meaningful together with the issuing organisation |
| **Hospital Provider Spell Identifier** (spell number) | `PV1-19` Visit Number, used for the hospital spell as in the HSCIC ITK HL7 v2 Interoperability Message Specifications. Not `PID-18` Patient Account Number, which is for billing | [Hospital Provider Spell Identifier](https://nw-gmsa.github.io/en/StructureDefinition-HospitalProviderSpellIdentifier.html) on [`Hospital Spell`](https://nw-gmsa.github.io/en/StructureDefinition-HospitalSpell.html): type `AN`, assigner = Trust ODS code | `localIdentifier` (`.../Id/local-encounter-identifier`), value prefixed with ODS code. Not typed | `Admission.Admission External ID` (generic). **No named spell identifier property** | See [Spell identifier](#spell-identifier) below |
| **Visit / attendance number** | `PV1-19` (type `VN`): the same field as the spell identifier. The NW Genomics IG maps both its `Visit` and `Hospital Spell` identifiers from it | [Visit Number](https://nw-gmsa.github.io/en/StructureDefinition-VisitNumber.html) on [`Visit`](https://nw-gmsa.github.io/en/StructureDefinition-Visit.html) | `localIdentifier` on [`Encounter`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-Encounter.html) | `Uec Attendance External ID`, `Consultant Episode External ID`, `Outpatient Activity External ID` (described as e.g. the Cerner FIN number) | |
| **CDS Unique Identifier** | - (Commissioning Data Set) | - | - | `Consultant Episode.CDS Unique ID`, `Uec Attendance.CDS Unique ID` | Exists only downstream, in national returns |
| **Placer Order Number** | `ORC-2` / `OBR-2` | [Order Identifier](https://nw-gmsa.github.io/en/StructureDefinition-OrderIdentifier.html): `ServiceRequest.identifier` type `PLAC` | `localIdentifier` (`.../Id/local-serviceRequest-identifier`). Not typed | **None** | See [Order Placer and Filler numbers](#order-placer-and-filler-numbers) below |
| **Filler Order Number** | `ORC-3` / `OBR-3` | [Order Identifier](https://nw-gmsa.github.io/en/StructureDefinition-OrderIdentifier.html) / [Report Identifier](https://nw-gmsa.github.io/en/StructureDefinition-ReportIdentifier.html): type `FILL` on [`ServiceRequest`](https://nw-gmsa.github.io/en/StructureDefinition-ServiceRequest.html) **and** [`DiagnosticReport`](https://nw-gmsa.github.io/en/StructureDefinition-DiagnosticReport.html) | `localIdentifier` (`.../Id/local-diagnosticReport-identifier`). Not typed | **None** | |
| **Specimen accession number** (laboratory number) | `SPM-30` (some LIMS use `SPM-2`) | [Specimen Accession Number](https://nw-gmsa.github.io/en/StructureDefinition-SpecimenAccessionNumber.html): `Specimen.accessionIdentifier` type `ACSN` | - | `Test Result.Laboratory Number`, `Radiology Exam.Laboratory Number` ("assigned to the specimen by the laboratory") | The only laboratory identifier FDP holds |
| **Unique Booking Reference Number (UBRN)** | Treated as an **Order Filler Number**: `ORC-3` / `OBR-3` | `ServiceRequest.identifier` type `FILL` | `localIdentifier` on [`ServiceRequest`](https://fhir.interweavedigital.com/R4/StructureDefinition-Interweave-ServiceRequest.html). Not typed | `Referral.Ubrn`, `Patient Pathway.Original Referral Ubrn` | Generated by the e-Referral Service. See [Referral identifiers as order numbers](#referral-identifiers-as-order-numbers) |
| **Patient Pathway Identifier (PPID)** | Treated as an **Order Group Number**: `ORC-4` Placer Group Number. In diagnostics, may also be carried as the Hospital Provider Spell Identifier (`PV1-19`) | `ServiceRequest.requisition` (Order Group Number); in diagnostics, may be the [`Hospital Spell`](https://nw-gmsa.github.io/en/StructureDefinition-HospitalSpell.html) identifier | - | `Patient Pathway.Ppid` + `Ppid Issuer Ods Code` | RTT pathway identifier. Groups all the orders and activity for one pathway |
| **ODS organisation code** | `MSH-4`, CX.4, EI.2 | `assigner.identifier`, system `https://fhir.nhs.uk/Id/ods-organization-code` | ODS code prefixed to local identifier values | `Source Org Codes`, `... ODS Code` properties | Qualifies every local identifier above |
{:.grid}

Three patterns stand out:

- **The NW Genomics IG types its identifiers** (`MR`, `AN`, `VN`, `PLAC`, `FILL`, `ACSN`, using
  HL7 v2 table 0203), as HL7 v2 does. A receiver can tell what each number is.
- **Interweave uses one untyped local identifier per resource**, made unique with an ODS code
  prefix. It can be matched, but a receiver cannot tell whether an encounter identifier is a
  spell number or a visit number, or whether an order identifier is the placer or the filler
  number.
- **The FDP CDM uses generic `External ID` properties** for most source identifiers, plus
  named NHS Data Dictionary identifiers where they exist nationally (NHS Number, UBRN, PPID,
  CDS Unique ID). Trust-assigned identifiers such as the spell number are not named. The UBRN
  and PPID are the nearest FDP has to order numbers.

## Spell identifier

The **Hospital Provider Spell Identifier** should be a key identifier across all three
models. In HL7 v2 it is carried in `PV1-19`, following the HSCIC ITK HL7 v2 Interoperability
Message Specifications, which use `PV1-19` to represent the hospital spell. `PID-18` Patient
Account Number is not used for this: an account is a billing concept, and a spell is an
episode of care, not an account. It is what links an admission in the Trust EPR to:

- the ADT feed (`A01` to `A03` and so on),
- orders and results raised during that stay (`PV1` on `OML` / `ORU` messages),
- the NW Genomics `Hospital Spell`, which `ServiceRequest` and `DiagnosticReport` reference,
- the FDP `Admission`, and through it `Consultant Episode`, `Ward Stay` and `Bed Stay`.

Today:

| Model | How the spell identifier is held | Gap |
|---|---|---|
| HL7 v2 (HSCIC ITK) | `PV1-19` represents the hospital spell | Senders that put a billing account number in `PV1-19`, or the spell in `PID-18`, break the link |
| NW Genomics FHIR IG | [Hospital Provider Spell Identifier](https://nw-gmsa.github.io/en/StructureDefinition-HospitalProviderSpellIdentifier.html) on `Hospital Spell`, mapped from `PV1-19` | Typed `AN` (Account number in HL7 table 0203). Given the spell is not an account, the type code could be reviewed so FHIR consumers do not read it as a billing account |
| Interweave FHIR IG | Untyped ODS-prefixed `localIdentifier` | Cannot distinguish spell from visit or attendance |
| NHS FDP CDM | `Admission External ID` | No named property. A consumer cannot rely on it being the spell identifier |
{:.grid}

Suggested alignment: take the spell identifier from `PV1-19` as the HSCIC ITK specifications
define, carry it in FHIR as a typed identifier with the Trust ODS code as assigner (as the NW
Genomics IG does), and ask for an explicit **Hospital Provider Spell Identifier** property on
the FDP `Admission`, documented as sourced from `PV1-19` or the PAS equivalent.

## Order Placer and Filler numbers

The workflow link between a request and its result is the **Order Placer Number** and
**Order Filler Number**. This is how NHS Trust systems match a result to the order that
asked for it:

- **HL7 v2:** the `ORU_R01` result carries the same `ORC-2` / `OBR-2` (placer) and
  `ORC-3` / `OBR-3` (filler) as the `OML_O21` order. The EPR matches on the placer number.
- **FHIR:** `DiagnosticReport.basedOn` references the `ServiceRequest`. But a reference only
  works inside one FHIR server. **Across organisations, the shared business identifiers are
  what link the two.** The NW Genomics IG carries the `PLAC` and `FILL` numbers on
  `ServiceRequest` and the `FILL` number on `DiagnosticReport`, so either side can match.
- **Order hierarchies:** each level of an order chain (Trust to GLH, GLH to GLH, LIMS to
  analyser) has its own placer and filler pair. The pairs are what join the levels (see
  [Order hierarchy](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/OrderHierarchyServiceRequestAndTask.md)).

```mermaid
flowchart LR
    subgraph EPR["Trust EPR (Order Placer)"]
        O[Order<br/>placer no. 1601737]
    end
    subgraph LAB["Laboratory (Order Filler)"]
        F[Order accepted<br/>filler no. 1001166717]
        S[Specimen<br/>accession no.]
    end
    subgraph FHIR["FHIR"]
        SR[ServiceRequest<br/>PLAC 1601737<br/>FILL 1001166717]
        DR[DiagnosticReport<br/>FILL 1001166717]
    end
    subgraph FDP["NHS FDP CDM"]
        TR[Test Result<br/>Laboratory Number<br/>Order Status]
    end
    O -- "ORC-2 / OBR-2" --> F
    F -- "ORC-3 / OBR-3" --> O
    O -.- SR
    F -.- DR
    SR --- DR
    S -.- TR
    DR -. "no placer / filler number" .-> TR
```

## Referral identifiers as order numbers

A referral is an order for care, so the national referral identifiers can be fitted to the
same placer / filler / group pattern. **This page assumes the following mappings** (they are
working assumptions, not published national rules):

| Identifier | Order role | HL7 v2 | FHIR | Why |
|---|---|---|---|---|
| **UBRN** | Order Filler Number | `ORC-3` / `OBR-3` | `ServiceRequest.identifier` type `FILL` | Generated by the e-Referral Service, not by the referrer's own system. The receiving service and eRS use it to identify the booked referral, so it plays the filler-side role |
| **PPID** | Order Group Number | `ORC-4` | `ServiceRequest.requisition` | Groups every order and activity on one patient pathway, in the same way the NGIS Referral Id groups genomic sub-orders (see [Order hierarchy](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/OrderHierarchyServiceRequestAndTask.md)) |
| **PPID** (diagnostics) | Hospital Provider Spell Identifier | `PV1-19` | `Encounter.identifier` on the `Hospital Spell` | A diagnostic test outside an admission has no inpatient spell. The pathway is the context the test belongs to, so the PPID may be carried where the spell identifier would be |
{:.grid}

This matters for FDP. **The FDP CDM already holds both identifiers** (`Referral.Ubrn`,
`Patient Pathway.Ppid` with its issuer ODS code). If HL7 v2 and FHIR messages carry them in
these order fields, FDP referrals and pathways can be joined to orders, results and reports in
the exchange models, even though FDP has no order object.

Gaps:

- **Interweave** does not type the order or report identifiers. A receiver cannot tell the
  placer number from the filler number.
- **The FDP CDM has no order object and no placer or filler number for tests.** `Test Result` holds only
  the specimen's `Laboratory Number` and an `Order Status`. A result in FDP cannot be joined
  back to the order in the Trust EPR, or to a `ServiceRequest` / `DiagnosticReport` in the FHIR
  models, by order number. Only patient, test and date matching is left, which is unreliable
  when the same test is repeated. Carrying the PPID on `Test Result` would at least link a
  result to its pathway.

## Codes

Codes are the semantic link. All three models use the same national code systems for most
concepts, but hold them differently.

| Concept | Code systems | HL7 v2 | NW Genomics / Interweave FHIR | NHS FDP CDM |
|---|---|---|---|---|
| Organisation | ODS | `MSH-4`, assigning authority fields | `assigner`, `Organization.identifier` | `Source Org Codes`, `... ODS Code` properties |
| Diagnosis | SNOMED CT, ICD-10 | `DG1-3` | `Condition.code` | `Patient Diagnosis.Diagnosis SNOMED CT Code`, `Diagnosis Icd 10 Code` |
| Procedure | OPCS-4, SNOMED CT | `PR1-3` | `Procedure.code` | `Procedure.Procedure OPCS Code`, `Procedure SNOMED CT Code`; `Outpatient Activity.Intended Primary Procedure OPCS Code` |
| Test requested / result | SNOMED CT, National Genomic Test Directory | `OBR-4`, `OBX-3` | `ServiceRequest.code`, `Observation.code` (NW Genomics maps test directory codes in ConceptMaps) | `Test Result.Test ID` ("SNOMED or ICD10") and free text `Test Name` |
| Administrative (admission method and source, discharge, treatment function, RTT status) | NHS Data Dictionary | `PV1` fields | `Encounter.hospitalization`, `Encounter.class`, extensions (Interweave aligns with current NHS DD admission source) | `... Code` properties with NHS Data Dictionary reference data, plus `... Local Code` |
| Demographics (ethnic category, sex, gender) | NHS Data Dictionary | `PID-8`, `PID-22` | UK Core extensions | `Ethnic Category Code`, `Phenotypic Sex Code`, `Stated Gender Code` + local codes |
{:.grid}

FDP's pattern of `... Code`, `... Description` and `... Local Code` properties is the flattened
equivalent of a FHIR `CodeableConcept` with a national coding and a local coding. It maps
cleanly as long as the national code is populated. Where only the local code is filled, the
link between models is lost. Test codes are the weakest area: FDP allows either SNOMED CT or
ICD-10 in one field, and there is no genomic test coding. See [National code systems in the
models](#national-code-systems-in-the-models) for the full list.

## National code systems in the models

Beyond identifiers, the models share (or fail to share) **code systems**, many of them owned by
NHS England. This section lists the code systems found in each model. HL7 v2 IGs carry the same
code systems in coded (`CWE`) fields, so the FHIR columns apply to them too.

The FDP figures come from the full specification export (142 objects, 3,374 properties): 422
properties are codes, 66 of them local codes, and the properties reference 240 distinct NHS Data
Dictionary items.

| Code system | Owner | NW Genomics FHIR IG | Interweave FHIR IG | GP Connect | NHS FDP CDM |
|---|---|---|---|---|---|
| **SNOMED CT** (UK edition) | NHS England | Yes (UK edition `83821000000107`), with ConceptMaps from local and HPO codes to SNOMED CT | Yes, through UK Core value sets | Yes | Yes - 53 properties: diagnoses, comorbidities, findings, injuries, allergies, procedures, languages, social circumstances, observations, scored assessments, UEC attendance and referral |
| **dm+d** | NHSBSA | - | Yes (UK Core medication codes) | Yes | **None** - no medication objects |
| **ICD-10** | NHS England (classifications) | - | - | - | [`Patient Diagnosis`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/PatientDiagnosis), [`Comorbidity`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Comorbidity), [`Cancer Pathway`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CancerPathway), [`Referral`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Referral), [`Emed3 Fit Note`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/EMed3FitNote); also allowed in `Test Result.Test ID` |
| **OPCS-4** | NHS England (classifications) | - | - | - | [`Procedure`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Procedure), [`Outpatient Activity`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/OutpatientActivity) (intended procedure), [`Patient Pathway`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/PatientPathway), [`Critical Care Daily Summary`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/CriticalCareDailySummary) (high cost drugs) |
| **Read v2 / CTV3** (retired) | - | - | - | Yes (legacy GP data) | CTV3 on [`Finding`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Finding) and [`Observation`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Observation) |
| **NICIP** (imaging procedures) | NHS England | - | Yes ([Interweave-NICIP](https://fhir.interweavedigital.com/R4/CodeSystem-Interweave-NICIP.html)) | - | **None** - `Radiology Exam Type` and `Modality` are uncoded |
| **National Genomic Test Directory** (R / M codes and digital test codes) | NHS England | Yes ([Genomic Test Code](https://nw-gmsa.github.io/en/CodeSystem-GenomicTestCode.html), [Clinical Indication](https://nw-gmsa.github.io/en/CodeSystem-GenomicClinicalIndication.html), [Digital Genomic Test Services](https://nw-gmsa.github.io/en/CodeSystem-DigitalGenomicTestServices.html), with ConceptMaps between them) | - | - | **None** |
| **NHS Data Dictionary code sets** (admission method and source, discharge destination, ethnic category, main specialty, treatment function, RTT status, ...) | NHS England | Yes (admission method and source, discharge destination, ethnic category, specialty) | Yes (UK Core and Interweave admission source, discharge destination, encounter class) | Partly | Yes - 240 distinct NHS DD references; treatment function in 30 properties |
| **ECDS / ETOS** (emergency care) | NHS England | - | ED discharge destination | - | [`Uec Attendance`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/UecAttendance) chief complaint group; [`Injury`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/Injury) SNOMED CT codes |
| **HRG** | NHS England | - | - | - | [`Uec Attendance`](https://cdm.solutionexchange.federateddataplatform.nhs.uk/1.0.0/object/UecAttendance) HRG code |
| **ODS** | NHS England | Yes (identifier assigners) | Yes (identifier prefixes, organisation type) | Yes (organisation and site codes) | Yes - 41 properties |
| **SDS job role (RBAC)** | NHS England | - | Yes (SDS Job Role Name) | Yes (SDS role profile) | - |
| **Local and supplier codes** | Trusts, suppliers | NW test codes, iGene, Histotrac, Cepheid, with ConceptMaps to national codes | Interweave social care code systems | EMIS, Egton, Multilex and Resip Gemscript drug codes | 66 `... Local Code` properties alongside the national code |
{:.grid}

The codes fall into three groups.

**1. NHS England code sets used upstream but missing from FDP.** NICIP imaging codes, the
National Genomic Test Directory and dm+d are all used in the operational models, and all are
owned by NHS England (or NHSBSA). None is in the FDP CDM. Radiology exams in FDP are described
by an uncoded exam type and modality. Genomic tests have no coding at all, and the only test
coding allowed is SNOMED CT or ICD-10 in one field (`Test Result.Test ID`).

**2. Clinical codes in FDP that belong upstream.** The FDP CDM specifies SNOMED CT for
findings, injuries, scored assessments, allergies, interpreter and spoken language, and
accessible information needs, and CTV3 for findings and observations. These are clinical data
captured at the point of care. If they are only specified in FDP, each FDP instance has to
derive them from local codes in its ingest pipelines. They should be specified in the upstream
operational standards (UK Core and the HL7 v2 IGs), so that source systems send them coded. In
the NW GMSA view, the cooperation within NHS England is not moving these requirements upstream.

**3. Derived analytic codes that belong downstream.** HRG, ECDS / ETOS groupings, the CDS Unique
Identifier and RTT period status are produced for national returns and analytics. They are
derived from operational data rather than captured, so it is right that they live in the
analytic model and not in the exchange standards.

## References

1. [NHS FDP Canonical Data Model](https://cdm.solutionexchange.federateddataplatform.nhs.uk/), including the full specification (142 objects, 3,374 properties)
2. [NHS North West Genomics FHIR IG](https://nw-gmsa.github.io/en/)
3. [Interweave Implementation Guide (R4)](https://fhir.interweavedigital.com/R4/index.html)
4. [GP Connect Access Record: Structured 1.5.0](https://webarchive.nationalarchives.gov.uk/ukgwa/20240629173818/https://developer.nhs.uk/apis/gpconnect-1-5-0/accessrecord_structured.html) (UK Government Web Archive)
5. [NHS Data Dictionary](https://www.datadictionary.nhs.uk/)
6. HSCIC ITK HL7 v2 Interoperability Message Specifications: use of `PV1-19` for the hospital spell
7. [Annex B: the NHS FDP Canonical Data Model and the upstream operational models](AnnexB-FDPCanonicalDataModel.md): the rest of the comparison
