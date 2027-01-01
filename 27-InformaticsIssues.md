# Informatics Issues for NHS England

<div class="alert alert-danger" role="alert">
This is currently being elaborated and subject to change.
</div>

High level informatics issues found while building the NW Genomics models and integrations. Most of them are not specific to genomics. They come from the wider clinical pathway, and the NHS England services that pathway uses. This page is written for discussion with NHS England.

<img style="padding:3px;width:95%;" src="images/regional_diagnostics_integration.svg" alt="Regional diagnostics joining up the clinical pathway across domains: following the reorganisation of diagnostic services, order comms, LIMS and PACS sit in regional diagnostic services, so NHS Trust EPRs exchange a common HL7 v2 closed loop with a logically separate regional service. The regional service aggregates its LIMS and PACS, orchestrates the workflow from order to report, transforms between HL7 v2, FHIR, IHE XDS and a cross-domain canonical model, holds a repository, and connects through a national facade, with an adapter per service, to NHS England services delivered service by service: genomics orchestrates the workflow (GOMS), pathology and genomics hold central repositories, imaging uses the repository held regionally, and shared records is a registry (NRL), with repositories provided by regional shared care record systems (not the regional diagnostic services). GOMS may also act as order comms for genomic tests ([2.2](#goms-as-order-comms)). Order comms already sends reports for GP orders to pathology through the Pathology FHIR API. Genomics covers the order workflow and is in place today; imaging is a one way report feed that is being delivered; pathology and shared records are one way report feeds, and are proposed."/>

*Following the reorganisation of diagnostic services, order comms, LIMS and PACS now sit in regional diagnostic services ([2.7](#why-nw-genomics-is-seeing-this-first-conways-law)), so Trust EPRs order and receive reports via a logically separate regional service, with order comms sending orders through the regional integration. The regional pattern shown is described in [2.7](#nw-genomics-an-aggregator-internally-a-facade-externally). For NW Genomics, only the genomics connections (GOMS, UGR) are in place today, and only these cover the order workflow. The imaging connection is a one way report feed that is being delivered. The pathology and shared care record connections are one way report feeds, and are proposed. The exception is GP pathology: order comms already sends reports for GP orders to pathology through the Pathology FHIR API (the solid line, see [2.5](#25-national-services-are-designed-service-by-service)). Why NHS England services are shown as delivered service by service, and the repository and registry patterns each uses, are covered in [2.5](#25-national-services-are-designed-service-by-service). The shared records repositories are provided by regional shared care record systems (which grew out of the LHCRE programme, and are increasingly discussed as part of the Single Patient Record, SPR). These are separate from the regional diagnostic services.*

**Our ask:** that national diagnostic services for pathology, genomics and imaging are delivered **collectively**, on one shared diagnostic data model (the closed loop, pathway identifiers and common coding) and a small set of shared interaction patterns, defined in FHIR and backported to HL7 v2. Each service has made sound choices for its own purpose. The opportunity is to align them across the clinical pathway. Some national work already shows how: NHS England Genomics' definition of the MRN, the PRSB section headings used in Transfer of Care, and the HL7 v2 conversion guidance published for GOMS, and regionally by NW Genomics.

**Why it matters:** a single clinical pathway, such as cancer, uses many national diagnostic services. Because NHS England delivers these service by service, each has its own model and its own way of exchanging orders and reports. Two things follow:

- **Resolving the data modelling issues is being left to NHS Trusts, and to regional and ICB diagnostic services** such as NW Genomics. We are defining pathway concepts that ought to be national.
- **The cost of the different interaction styles, and of moving from HL7 v2 to FHIR, falls on NHS Trusts, not suppliers.** Each national service needs its own translation in the Trust's integration engine, the Trust has to work out how to convert HL7 v2 to FHIR (and to IHE XDS / XCA), and the Trust has to ask its suppliers for the upgrades that make it possible.

We suggest the first three areas are tackled first: [workflow modelling](#1-workflow-modelling), [interactions and services](#2-interactions-and-services), and [a common approach](#3-towards-a-solution). The [further areas](#4-further-areas) (health informatics, diagnostic standards, semantic modelling, clinical documents and terminology services) depend on them.

<details>
<summary><strong>Glossary of terms used on this page</strong></summary>

- **HL7 v2 / FHIR** - the two families of data standard used to exchange healthcare information electronically. HL7 v2 is the older, message-based standard; FHIR is the newer, more flexible standard.
- **IHE LTW / RAD SWF.b** - IHE Laboratory Testing Workflow and Radiology Scheduled Workflow: international profiles describing how orders and reports flow between a hospital EPR and a laboratory or radiology system.
- **ORM_O01 / OML_O21** - HL7 v2 message types for placing an order (OML_O21 is the laboratory order message).
- **ORU_R01** - an HL7 v2 message type for delivering a test result/report.
- **SPM** - the HL7 v2 Specimen segment.
- **FHIR Message / Transaction / Document** - three ways of sending a set of FHIR resources: a Message says what happened and lets the recipient act on it; a Transaction writes a set of records directly into a server; a Document is a readable, attested record, such as a clinical report.
- **Closed loop referral** - an order where the report comes back to the person who asked for it, matched to the original order.
- **Unsolicited report** - a report that arrives with no link to an order, so the receiving system has to guess where it belongs.
- **Spell** - a period of care for a patient with a hospital provider, identified by the Hospital Provider Spell Number.
- **MRN** - Medical Record Number, known in the NHS Data Dictionary as Local Patient Identifier.
- **PDS** - Personal Demographics Service: the national database of NHS patient details, such as NHS Number, name, date of birth and address.
- **PAS** - Patient Administration System: the Trust system that issues the MRN.
- **CHI Number / H&C Number** - the patient identifiers used in Scotland (Community Health Index) and Northern Ireland (Health and Care Number).
- **Proband** - the person in a family who is first tested, around whom the family history is recorded.
- **MDT** - Multidisciplinary Team meeting, where cancer treatment decisions are made.
- **CCIO** - Chief Clinical Information Officer: the senior clinician responsible for clinical systems in a Trust.
- **Integration engine** - the Trust system that translates messages into and out of its own clinical systems.
- **eRS / BaRS / GOMS** - NHS e-Referral Service, Booking and Referral Standard, and the Genomic Order Management Service.
- **MNS** - Multicast Notification Service.
- **UGR** - Unified Genomic Record.
- **COSD** - Cancer Outcomes and Services Data set: the national data set that NHS providers submit to the cancer registry.
- **MDS** - the NHS England Genomics Master Dataset: the mandatory and conditional content of a genomic test request.
- **Data contract** - an agreement between the producer and the consumer of data on what is sent, in what structure and with what meaning.
- **PDM** - Patient Data Manager: an NHS England service that holds patient data, such as reports, for national use.
- **NIR** - National Imaging Registry.
- **NRL** - National Record Locator: the NHS England index of pointers to documents held for a patient.
- **LHCRE** - Local Health and Care Record Exemplars: the NHS England programme from which the regional shared care record systems grew.
- **SPR** - Single Patient Record: a newer term for joining up a patient's record across care settings, which includes the shared care records.
- **IHE XDS / XCA / MHD / MHDS** - IHE profiles for sharing documents: XDS within a community, XCA across communities, and MHD / MHDS as their FHIR equivalents.
- **DAPB4101** - the NHS England Pathology and Laboratory Medicine Reporting information standard.
- **mCODE** - minimal Common Oncology Data Elements: an international HL7 FHIR model for cancer data.
- **DID** - Diagnostic Imaging Dataset: the national data set of imaging activity.
- **UK Core** - the national FHIR R4 base profiles for England, which NHS England FHIR services build on.
- **FDP / FDP Canonical Data Model** - the NHS Federated Data Platform, and the data model (in practice a data dictionary) for the data it holds.
- **EHDS** - European Health Data Space: the EU regulation for exchanging health data, for which HL7 Europe has developed the EU Laboratory Report and EU Imaging Report FHIR standards.
- **IHE 360X** - IHE 360 Exchange Closed Loop Referral: an IHE profile for referrals and their outcomes between providers.

</details>

## Summary

| # | Area | Issue | Priority |
|---|------|-------|----------|
| 1 | [Workflow modelling](#1-workflow-modelling) | Trusts work in a closed loop (order, accept or reject, report back). The pathway identifiers that make the loop work are not supported across national services, so Trusts and regional services are defining them | First |
| 2 | [Interactions and services](#2-interactions-and-services) | Every national service on a pathway uses a different interaction style. Delivering services one at a time adds a translation cost to every Trust, not to suppliers | First |
| 3 | [Towards a solution](#3-towards-a-solution) | National services should follow the workflow Trusts already use, with one approach for orders and one for reports | First |
| 4 | [Further areas](#4-further-areas) | Health informatics, diagnostic standards along the pathway, semantic modelling, clinical documents, terminology services and sharing reports as documents | After 1 to 3 |

See [Recommendations](#recommendations).

## References

1. [Diagnostic Model Overview](https://nw-gmsa.github.io/en/diagnostic-core.html)
2. [Health Interoperability Standards](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/HealthInteroperabilityStandards.html)
3. [HL7 v2 Standardisation Article](08-CoreDataModel.md)
4. [Order Hierarchy - ServiceRequest and Task](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/OrderHierarchyServiceRequestAndTask.md)
5. [Pathology to Genomics Reflex Testing](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/PathologyToGenomicsReflex.md)
6. [IHE Laboratory Testing Workflow (LTW)](https://nw-gmsa.github.io/en/LTW.html)
7. [NHS Data Dictionary - Hospital Provider Spell Number](https://www.datadictionary.nhs.uk/data_elements/hospital_provider_spell_number.html)
8. [NHS Data Dictionary - Local Patient Identifier](https://www.datadictionary.nhs.uk/data_elements/local_patient_identifier__extended_.html)
9. [NHS England Diagnostic Order Services](https://kevinmayfield.github.io/PatientCareCoordination/en/NHSEnglandDiagnostics.html) - analysis of GOMS, MNS, Pathology FHIR API and the National Imaging Registry
10. [Genomic Order Management Service (GOMS) FHIR API](https://digital.nhs.uk/developer/api-catalogue/genomic-order-management-service-fhir)
11. [Multicast Notification Service (MNS) - Genomic Order Event](https://digital.nhs.uk/developer/api-catalogue/multicast-notification-service/genomic-order-event)
12. [Pathology FHIR Implementation Guide](https://simplifier.net/guide/pathology-fhir-implementation-guide?version=0.5.1)
13. [National Imaging Registry (NIR) API](https://digital.nhs.uk/developer/api-catalogue/national-imaging-registry-api)
14. [EU Health Data API - Provider-Internal Exchange](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/usecase-provider-internal-exchange.html)
15. [EU Health Data API - EHR System Composition Patterns (Aggregator, Facade)](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/ehr-system-composition.html)
16. [Clinical Document Display Guidance](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/ClinicalDocumentDisplayGuidance.md) - presentation rules for generated clinical documents, from the NHS Common User Interface (CUI) guidance
17. [DHCW HL7 v2.5.1 ORU_R01 Specification](https://nw-gmsa.github.io/DHCW-HL7-v2-5-1-ORUR01-Specification.pdf) - Digital Health and Care Wales results message (version 2.0.0 STU, approved March 2023)
18. [Interweave Implementation Guide](https://fhir.interweavedigital.com/R4/index.html) - FHIR profiles for the Yorkshire and Humber shared care record (version 0.1.0, profiles draft)
19. [HL7 Europe Laboratory Report](https://hl7.eu/fhir/laboratory/) - EU Laboratory Report FHIR IG (version 2.1.0, trial use)
20. [NHS England Pathology FHIR IG - Data Mapping](https://simplifier.net/guide/pathology-fhir-implementation-guide/Home/Design/Data-Mapping?version=0.5.1) - mapping from the GP pathology message (EDIFACT, NHS003) to FHIR
21. [IHE Patient Demographics Query for Mobile (PDQm) - ITI-78](https://profiles.ihe.net/ITI/PDQm/ITI-78.html) - the IHE patient demographics query, similar to the PDS search
22. [IHE PDQm - Patient Demographics Match (ITI-119)](https://profiles.ihe.net/ITI/PDQm/ITI-119.html) - FHIR `$match` using all patient details, including other identifiers
23. [NW Genomics DocumentReference](https://nw-gmsa.github.io/en/StructureDefinition-DocumentReference.html) - document metadata, mapped to IHE XDS, MHD and HL7 v2
24. [IHE MHD - Find Document References (ITI-67)](https://profiles.ihe.net/ITI/MHD/ITI-67.html)
25. [IHE XDS - Registry Stored Query (ITI-18)](https://profiles.ihe.net/ITI/TF/Volume2/ITI-18.html)
26. [National Record Locator FHIR API - consumer](https://digital.nhs.uk/developer/api-catalogue/national-record-locator-fhir/v3/consumer)
27. [Data contract](https://en.wikipedia.org/wiki/Data_contract) (Wikipedia)
28. [NHS England Genomics Master Dataset (MDS) v1.062](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/reference/NHSGenomics/Genomics%20Master%20Dataset%20_MDS_%20v1.062.xlsx) - Genomic Test Ordering, including the Primary sample data group, modelled as the NW Genomics [Primary Sample](https://nw-gmsa.github.io/en/StructureDefinition-PrimarySample.html) logical model
29. [NW Genomics HL7 v2](https://nw-gmsa.github.io/en/hl7v2.html) - the regional HL7 v2 guide, with ODS-qualified identifiers

## 1. Workflow modelling

### 1.1 The closed loop

Inside an NHS Trust, a diagnostic test is a **closed loop referral**. The test is ordered, accepted or rejected, can be cancelled, and the report comes back to the person who asked for it, matched to the original order. This is the same for pathology, genomics and radiology. It is described internationally by the IHE workflow profiles: [IHE Laboratory Testing Workflow (LTW)](https://nw-gmsa.github.io/en/LTW.html) for pathology and genomics, and IHE Radiology Scheduled Workflow (RAD SWF.b) for radiology. Trust systems implement it in HL7 v2, with DICOM (and IHE XDS for sharing reports) in radiology.

The loop only works if every step carries the same **pathway identifiers**: who the patient is, which period of care they are in, and which order the step belongs to.

```mermaid
sequenceDiagram
    participant EPR as Trust EPR<br/>(Order Placer)
    participant LAB as Laboratory / Radiology system<br/>(Order Filler)

    Note over EPR,LAB: Every step carries the patient (MRN, NHS Number),<br/>the spell number and the order numbers

    EPR ->> LAB: 1. Order<br/>Order Placer Number ORD-0001, spell SP123456
    alt Accepted
        LAB -->> EPR: 2. Order accepted<br/>Order Filler Number LAB-9001
    else Rejected
        LAB -->> EPR: 2. Order rejected (with reason)
    end
    opt Cancelled
        EPR ->> LAB: 3. Cancel order ORD-0001
    end
    LAB ->> EPR: 4. Report<br/>ORD-0001 / LAB-9001, spell SP123456
    Note over EPR: Report matched to order ORD-0001,<br/>order closed
```

<details>
<summary><strong>Technical detail - IHE transactions and HL7 v2 messages</strong></summary>

| Step | IHE LTW (pathology, genomics) | IHE RAD SWF.b (radiology) | Identifiers carried |
|------|-------------------------------|---------------------------|---------------------|
| Order | `LAB-1` - `OML_O21` | `RAD-2` - `OMG_O19` | Order Placer Number (`ORC-2`), Order Group Number (`ORC-4`), spell number (`PV1-19`), MRN and NHS Number (`PID-3`) |
| Accept / reject | `LAB-1` - `ORL_O22` (`ORC-1` = `OK` / `UA`) | `RAD-3` | Order Placer and Order Filler Numbers (`ORC-2` / `ORC-3`) |
| Cancel | `LAB-1` (`ORC-1` = `CA`) | `RAD-2` (`ORC-1` = `CA`) | Order Placer Number (`ORC-2`) |
| Report | `LAB-3` - `ORU_R01` | `RAD-128` - `ORU_R01` | Order Placer and Order Filler Numbers, spell number, MRN and NHS Number |

</details>

> **Railway analogy:** [Chapter 1: Station announcements](01-DiagnosticRailNetwork.md#station-announcements)

### 1.2 Pathway identifiers

Our [diagnostic models](https://nw-gmsa.github.io/en/diagnostic-core.html) are wider than a single diagnostic service so that they support this closed loop across the whole clinical pathway. These identifiers are not specific to genomics. They are user requirements across a pathway which can use a wide range of individual NHS England services.

| Identifier | NHS Data Dictionary | Why it is needed |
|------------|---------------------|------------------|
| **Hospital Provider Spell Number** | [Hospital Provider Spell Number](https://www.datadictionary.nhs.uk/data_elements/hospital_provider_spell_number.html) | Links tests and reports from several diagnostic services to the same period of care. See [1.3](#13-hospital-provider-spell-number) |
| **Order Placer Number** | - | Links a report back to the order that asked for it. See [1.4](#14-order-placer-number) |
| **Medical Record Number (MRN)** | [Local Patient Identifier](https://www.datadictionary.nhs.uk/data_elements/local_patient_identifier__extended_.html) | The Trust's own patient identifier. Needed for patients without a (correct) NHS Number. See [1.5](#15-local-patient-identifier-mrn) |
| **Order Group Number** (filler or placer) | - | Groups related orders and reports, e.g. one genomic order with several reports. See [1.6](#16-order-group-number) |

<details>
<summary><strong>Technical detail - HL7 v2 and FHIR</strong></summary>

| Identifier | Model element | HL7 v2 | FHIR |
|------------|---------------|--------|------|
| Hospital Provider Spell Number | HospitalProviderSpellIdentifier | `PV1-19` | `Encounter.identifier` |
| Order Placer Number | OrderPlacerNumber | `ORC-2` / `OBR-2` | `ServiceRequest.identifier` (`PLAC`) |
| MRN | medicalRecordNumber | `PID-3` | `Patient.identifier` |
| Order Group Number | OrderGroupNumber | `ORC-4` | `ServiceRequest.requisition` |

</details>

The examples below use a **suspected lung cancer pathway**. A patient is referred on a suspected cancer pathway. During their diagnostic work-up the Trust orders a CT scan, a biopsy for histopathology, and a genomic tumour test (reflexed from pathology). Each report comes back through a different route.

### 1.3 Hospital Provider Spell Number

The Hospital Provider Spell Number is the key identifier for cross referencing tests and reports across multiple diagnostic services and hospital EPR systems. Each service returns its report through its own route, but the spell number lets the Trust bring them together for the patient's period of care, ready for the lung cancer MDT.

The convention we have adopted is to call these *account numbers*. This is not strictly HL7 compliant, but it matches a pattern adopted by multiple NHS Trusts.

```mermaid
flowchart LR
    subgraph TRUST["NHS Trust - Hospital Provider Spell Number: SP123456"]
        EPR["Trust EPR"]
        MDT["Lung cancer MDT<br/>all reports for spell SP123456"]
    end

    subgraph SERVICES["Diagnostic services"]
        RAD["Radiology<br/>CT chest"]
        PATH["Pathology<br/>Biopsy histopathology"]
        GEN["Genomics (GLH)<br/>Tumour panel"]
    end

    EPR -- "Order + SP123456" --> RAD
    EPR -- "Order + SP123456" --> PATH
    PATH -- "Reflex order + SP123456" --> GEN

    RAD -- "Radiology report + SP123456" --> EPR
    PATH -- "Pathology report + SP123456" --> EPR
    GEN -- "Genomic report<br/>(e.g. via GOMS) + SP123456" --> EPR

    EPR --> MDT
```

Without the spell number, each report is linked only to the patient. The Trust then has to work out by hand which reports belong to this cancer episode, rather than to an unrelated episode of care.

### 1.4 Order Placer Number

The Order Placer Number is the key identifier an NHS Trust uses to link its order to a report. It is especially useful when separate services are used for orders (e.g. eRS, BaRS, GOMS) and for reports (e.g. Transfer of Care, NHS Pathology API, Radiology). It is a key identifier in closed loop referrals.

In the lung cancer example, the genomic order is placed through GOMS. The laboratory adds the report to GOMS, and the Trust is notified and reads the report back. If the report carries the Order Placer Number, the Trust EPR can close the order. If not, the report is *unsolicited*, and the Trust has to match it to the clinical pathway by hand.

```mermaid
sequenceDiagram
    participant EPR as Trust EPR<br/>(Order Placer)
    participant GOMS as GOMS<br/>(national order service)
    participant GLH as Genomic Laboratory<br/>(Order Filler)

    EPR ->> GOMS: Genomic order<br/>Order Placer Number ORD-0001
    GLH ->> GOMS: Reads the order
    GLH ->> GOMS: Adds the genomic report
    GOMS -->> EPR: Notification (via MNS)
    EPR ->> GOMS: Reads the report

    alt Closed loop - Order Placer Number returned
        GOMS -->> EPR: Report + Order Placer Number ORD-0001
        Note over EPR: Report matched to order ORD-0001<br/>order closed, clinician notified
    else Unsolicited - Order Placer Number missing
        GOMS -->> EPR: Report (patient identifiers only)
        Note over EPR: Report not matched to an order<br/>manual matching, order stays open
    end
```

### 1.5 Local Patient Identifier (MRN)

Known in NHS England as Local Patient Identifier ([NHS Data Dictionary](https://www.datadictionary.nhs.uk/data_elements/local_patient_identifier__extended_.html)). It is the NHS Trust's own identifier for the patient, issued by the Trust's Patient Administration System (PAS). It is supported by NHS England Genomics.

The MRN, or a more generic Patient Identifier, is often the only identifier available before a patient has been issued an English NHS Number. Care starts, and tests are ordered, under the MRN. The NHS Number is added to the patient's record later, once it has been issued and traced.

The main issue is national services which require **"NHS Number only"**: a patient cannot be ordered for, or reported on, unless they have an NHS Number. Many patients the NHS has to treat don't have one. We are aware of cases where, when the service won't accept anything else, staff have used someone else's NHS Number to avoid delaying care. NHS Number is then attached to the wrong person, which makes it a risky identifier to rely on.

#### "Use NHS Number only" hides the identity checks

A rule to "use NHS Number only" hides a considerable amount of effort within NHS Trusts to make sure the patient has been identified correctly. Generally, **the more identifiers provided, the better**.

Interactions using NHS Number on its own are not generally trusted. They trigger a patient identity check against the Personal Demographics Service (PDS), using the NHS Number together with other details such as date of birth, name and postcode, to confirm the patient is a match. This happens in both NHS Trust and NHS England systems.

```mermaid
flowchart LR
    IN["Order or report arrives"]
    PDS["Identity check against PDS<br/>NHS Number + date of birth,<br/>name, postcode"]
    OK["Patient confirmed"]
    FB{"MRN or PI<br/>(with assigning Trust)<br/>provided?"}
    MRN["Fallback: match on<br/>MRN / PI"]
    MAN["Manual identity check"]

    IN --> PDS
    PDS -- "Match" --> OK
    PDS -- "Check fails" --> FB
    FB -- "Yes" --> MRN --> OK
    FB -- "No - NHS Number only" --> MAN
```

When the PDS check fails, the **MRN or PI** (with its assigning Trust) can be used as a **fallback identifier** to match the patient. If only the NHS Number was sent, there is no fallback, and the patient has to be checked by hand. Sending the MRN or PI, date of birth, name and postcode as well lets the receiver match the patient with more confidence and fewer manual checks. [Appendix F](#appendix-f-checking-the-nhs-number-against-pds) shows the check in detail.

![Is the NHS Number enough to identify a patient? In our experience, no. Our integration engine matches every incoming patient against PDS and existing records using score-based matching, weighting stable fields such as date of birth and an MRN with its issuer's ODS code above changing fields such as address. Records with an NHS Number and a qualified MRN match reliably; records with only an NHS Number cause most matching problems. NHS Numbers go wrong through bad traces or typing errors, no verification against PDS, old numbers from resolved duplicates, and temporary or missing numbers. HL7 v2 and FHIR both let a patient carry several identifiers, each tied to its issuing organisation, so stripping out the MRN is an anti-pattern.](images/nhs_number_mrn_matching.jpg)

*From [Is the NHS Number enough to identify a patient?](https://www.linkedin.com/posts/kevin-mayfield-26639716_interoperability-nhs-healthtech-share-7530565321875738624-psIG/) (LinkedIn). What we see in practice: records with an NHS Number **and** an MRN qualified by its issuer's ODS code match reliably; records with only an NHS Number cause most of our matching problems.*

Trusts need to use the MRN in at least three situations:

| Situation | Why there is no (correct) NHS Number | What happens under "NHS Number only" |
|-----------|--------------------------------------|--------------------------------------|
| **Unborn child** (e.g. prenatal genomic testing) | An NHS Number is only issued at birth registration | The test is ordered under the **mother's** NHS Number, so the child's result sits on the mother's record. **This is a clinical risk** |
| **Patient eligible for treatment in England without an English NHS Number** (e.g. patients from Scotland (CHI Number) or Northern Ireland (H&C Number), overseas patients, and patients not yet registered) | They are registered with a different health system, or not registered at all | The patient can't be ordered for, or a temporary or incorrect NHS Number is used |
| **Family members in genomic testing** (e.g. family history for inherited cancer risk such as BRCA1/2) | Relatives may live outside England, have died, or never have been NHS patients | Relatives can't be recorded, or are recorded under the patient's NHS Number |

#### Unborn child

```mermaid
flowchart LR
    subgraph OK["With MRN"]
        direction TB
        M1["Mother<br/>NHS Number 999 000 0001<br/>MRN M100"]
        F1["Unborn child<br/>No NHS Number<br/>MRN M200"]
        T1["Prenatal genomic test<br/>subject: MRN M200"]
        M1 -. "mother of" .- F1
        F1 --> T1
    end

    subgraph BAD["NHS Number only"]
        direction TB
        M2["Mother<br/>NHS Number 999 000 0001"]
        T2["Prenatal genomic test<br/>subject: NHS Number 999 000 0001"]
        M2 --> T2
        X2["Child's result is now on<br/>the mother's record"]
        T2 --> X2
    end
```

After birth the child is issued their own NHS Number. With the MRN, the Trust can link the prenatal result to the child. Without it, the result stays under the mother's NHS Number. Any service that looks up the mother by NHS Number will then find the child's results.

<div class="alert alert-danger" role="alert">
<b>Clinical risk:</b> when a prenatal test is ordered under the mother's NHS Number, the child's result sits on the mother's record. A clinician may read the child's genomic result as the mother's, or fail to find it for the child after birth. Decisions about either patient could then be based on the wrong result.
</div>

#### Patient without an English NHS Number

```mermaid
flowchart LR
    P["Patient treated in England<br/>e.g. Scottish CHI Number, overseas patient<br/>no English NHS Number"]
    PAS["Trust PAS<br/>issues MRN"]
    SVC{"National service<br/>requires NHS Number?"}
    OK["Order and report<br/>identified by MRN<br/>(+ other identifier e.g. CHI)"]
    BAD["Order rejected, or<br/>temporary / wrong NHS Number used"]

    P --> PAS --> SVC
    SVC -- "No - accepts MRN" --> OK
    SVC -- "Yes" --> BAD
```

#### Family members in genomic testing

Genomic testing often looks at the family, not only the patient. In an inherited cancer risk example, the patient (proband) has relatives who may live outside England, may have died, or may never have been NHS patients.

```mermaid
flowchart TB
    subgraph FAMILY["Family history - inherited cancer risk"]
        P["Proband (patient)<br/>NHS Number + MRN"]
        MOTHER["Mother - breast cancer<br/>deceased, no NHS Number<br/>MRN / family member ID"]
        SISTER["Sister<br/>lives in Scotland - CHI Number<br/>MRN / family member ID"]
        COUSIN["Cousin<br/>lives overseas<br/>MRN / family member ID"]
        BROTHER["Brother<br/>NHS Number + MRN"]
    end

    MOTHER --- P
    P --- SISTER
    P --- BROTHER
    MOTHER -.- COUSIN

    classDef nhs fill:#E1F5EE,stroke:#0F6E56,color:#085041
    classDef nonhs fill:#FAEEDA,stroke:#854F0B,color:#633806
    class P,BROTHER nhs
    class MOTHER,SISTER,COUSIN nonhs
```

Under an "NHS Number only" rule, only the proband and brother can be recorded. Family history for the others is lost, or is recorded under the proband's NHS Number.

Not accepting the MRN does not stop these patients being treated. It puts pressure on NHS Number to be used for the wrong patient, which weakens it as a safe identifier for everyone. How the MRN should be defined is covered in [4.3 Semantic modelling](#43-semantic-modelling).

### 1.6 Order Group Number

The Order Group Number (filler or placer) is used in a similar way to both the Order Placer Number and the Hospital Provider Spell Number. In genomics, for example, a single order can result in multiple reports. In the lung cancer example, one tumour test order could produce an early report (e.g. a targetable variant) and a later full panel report. Within diagnostic services, the group identifier is often the identifier of the first order created, and it links all the sub orders together. For example, a clinical genetics referral to Genomics England uses a `referral_id` for the order to test a family, and the sub order for each family member carries that `referral_id` as its Order Group Number. Outside diagnostics, the UBRN (Unique Booking Reference Number) in the NHS e-Referral Service (eRS) is used in a similar way.

```mermaid
flowchart LR
    ORDER["Genomic order<br/>Order Group Number: GRP-01"]
    R1["Report 1<br/>Early report<br/>GRP-01"]
    R2["Report 2<br/>Full panel report<br/>GRP-01"]
    EPR["Trust EPR<br/>both reports linked<br/>to order group GRP-01"]

    ORDER --> R1
    ORDER --> R2
    R1 --> EPR
    R2 --> EPR
```

See [Order Hierarchy - ServiceRequest and Task](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/OrderHierarchyServiceRequestAndTask.md) for how this works in the genomic order hierarchy.

### 1.7 Common diagnostic coding

The closed loop also needs a small set of **common codes** that every service on the pathway understands: what was ordered, who asked for it, who did the work, who interpreted and authorised the result, and what was tested. Some of these are covered in guidance from the Royal College of Pathologists or the Royal College of Radiologists, but they are not in UK Core FHIR or national HL7 v2.

| Concept | Example codes | Why it is needed |
|---------|---------------|------------------|
| **Procedure (what was ordered)** | National Genomic Test Directory, NICIP (imaging), PaLM Requestable Tests (pathology) | The order and the report describe the same test in the same way, whichever service handles it |
| **Who requested the test** | Health professional code (GMC, GMP, NMC or HCPC) and organisation ODS code | The report goes back to the right clinician and organisation (closed loop) |
| **Who performed the test** | Health professional code (GMC or HCPC) and organisation ODS code | Identifies the laboratory or imaging department responsible, including subcontracted work |
| **Who interpreted and authorised the report** | Health professional code (GMC or HCPC) and organisation ODS code | The named, responsible clinician for the report (clinical attestation, see [4.4](#44-clinical-documents)) |
| **Specimen type and body site** | SNOMED CT, aligned with the EU Laboratory Report specimen value sets | Pathology and genomics need the same specimen description. The UK Core value sets are too generic ([3.5](#35-national-data-models-and-eu-standards)) |

Health professional codes are not only GMC numbers. In genomics, the person who interprets and authorises the report is often a **Genomic Clinical Scientist**, who is registered with the HCPC, not the GMC. Many tests are also requested by nurses and other non-medical staff (NMC or HCPC). A model that only allows GMC or GMP codes cannot record who is responsible for these reports.

<details>
<summary><strong>Technical detail - HL7 v2 and FHIR</strong></summary>

| Concept | HL7 v2 | FHIR |
|---------|--------|------|
| Procedure | `OBR-4` | `ServiceRequest.code`, `DiagnosticReport.code` |
| Requester | `ORC-12` / `OBR-16`, `ORC-21` (organisation) | `ServiceRequest.requester` |
| Performer | `OBX-16`, `OBX-23` (organisation) | `DiagnosticReport.performer`, `Observation.performer` |
| Interpreter / authoriser | `OBR-32` | `DiagnosticReport.resultsInterpreter`, `Composition.attester` |
| Specimen type and body site | `SPM-4`, `SPM-8` | `Specimen.type`, `Specimen.collection.bodySite` |

</details>

### 1.8 Who resolves this today

None of these codes or identifiers is specific to genomics, or to any single diagnostic service. They are needed wherever a pathway crosses services. Because national services do not support them consistently, the modelling is being done locally: by each NHS Trust, and by regional services such as NW Genomics. Our own data models are starting to look like English NHS core models.

<div class="alert alert-warning" role="alert">
<b>Issue:</b> resolving these workflow modelling issues is being left to NHS Trusts and regional services. The closed loop and its pathway identifiers should be modelled once, nationally, by NHS England, and supported by every national diagnostic service.
</div>

## 2. Interactions and services

### 2.1 One cancer pathway, many national services

A single patient on a cancer pathway can pass through many different NHS England services. Each one is connected to the Trust separately, and **each one uses a different technical approach** to send or receive orders and reports.

```mermaid
flowchart TB
    S1["1. GP blood tests<br/>before referral"] --> S2["2. GP refers on a<br/>suspected cancer pathway"]
    S2 --> S3["3. CT scan"]
    S3 --> S4["4. Biopsy -<br/>pathology"]
    S4 --> S5["5. Genomic tumour test"]
    S5 --> S6["6. Lung cancer MDT<br/>needs all the results"]

    S1 -.- N1["Pathology FHIR API<br/>(report sent as a document)"]
    S3 -.- N3["Local radiology system,<br/>shared via National Imaging Registry<br/>(search and retrieve)"]
    S4 -.- N4["Local pathology system<br/>(HL7 v2 messages)"]
    S5 -.- N5["Genomic Order Management Service (GOMS)<br/>(central record, notify then look up)"]

    classDef step fill:#E1F5EE,stroke:#0F6E56,color:#085041
    classDef svc fill:#FAEEDA,stroke:#854F0B,color:#633806
    class S1,S2,S3,S4,S5,S6 step
    class N1,N3,N4,N5 svc
```

For the clinician this is one pathway. For the Trust it is **several separate connections**, each built, tested and maintained on its own. The MDT at step 6 needs all of these results together, linked to the same patient and the same period of care (see [section 1](#1-workflow-modelling)).

#### The same pathway at local level

Underneath the national services, most orders and reports on the pathway travel locally: between the NHS Trust, the pathology and imaging networks serving the ICB, and the regional genomics service. These local connections already follow the IHE workflow profiles, in HL7 v2:

- **IHE LTW** for orders and reports between the Trust and the laboratory (pathology, genomics).
- **IHE ILW** (Inter-Laboratory Workflow) where one laboratory subcontracts work to another, e.g. pathology reflexing a tumour sample to genomics ([Pathology to Genomics Reflex Testing](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/PathologyToGenomicsReflex.md)).
- **IHE RAD SWF.b** and DICOM for radiology orders, images and reports.
- **IHE 360X** (360 Exchange Closed Loop Referral) may also be used for referrals to diagnostic services, for example a referral to a clinical genetics service. It mostly covers referrals and their outcomes outside diagnostic testing, such as referrals carried by NHS England eRS and BaRS (the order), and the outcome reports carried by NHS England Transfer of Care (the report). It is largely outside the scope of this paper, but shows that the patterns discussed here extend beyond diagnostic testing.

```mermaid
flowchart LR
    subgraph TRUST["NHS Trust"]
        EPR["Trust EPR<br/>(Order Placer)"]
        TIE["Trust integration engine"]
        EPR <--> TIE
    end

    subgraph ICB["ICB / network services"]
        PATH["Pathology network<br/>LIMS"]
        RAD["Imaging network<br/>RIS / PACS"]
    end

    subgraph REG["Regional"]
        GEN["NW Genomics<br/>LIMS"]
    end

    TIE -- "LTW order (LAB-1)<br/>report (LAB-3)" --> PATH
    TIE -- "RAD order (RAD-2)<br/>report (RAD-128)" --> RAD
    TIE -- "LTW order (LAB-1)<br/>report (LAB-3)" --> GEN
    PATH -- "ILW sub-order (LAB-35)<br/>results (LAB-36)" --> GEN
    PATH -. "LTW work order (LAB-4)<br/>discrete results (LAB-5)" .- ANA["Analysers /<br/>automation"]
    RAD -. "procedure scheduled (RAD-4)<br/>worklist (RAD-5), MPPS (RAD-6 / 7)<br/>images stored (RAD-8)" .- MOD["Modalities<br/>(e.g. CT)"]
```

Inside each diagnostic service, the report is made up of **discrete results** that are produced by other systems: analysers and automation in the laboratory (LAB-4 / LAB-5), modalities in radiology (DICOM: RAD-4 to RAD-8), and subcontracted laboratories (LAB-35 / LAB-36). The identifiers that link these back to the Trust's order are shown in [2.8](#28-interactions-and-workflow-data-models).

### 2.2 What each national service covers

No national service covers the whole closed loop for all three diagnostic areas. Each one covers a different part, in a different way.

| | Order a test | Send the report back | Share the report (via API) | Basic order workflow (accept, reject, cancel) |
|---|---|---|---|---|
| **Pathology** | No national service - local order comms | [Pathology FHIR API](https://simplifier.net/guide/pathology-fhir-implementation-guide?version=0.5.1) - report sent as a document (initially GP-requested tests) | No national service found | Not covered - local only |
| **Genomics** | [Genomic Order Management Service (GOMS)](https://digital.nhs.uk/developer/api-catalogue/genomic-order-management-service-fhir) - sent to a central record | [GOMS](https://digital.nhs.uk/developer/api-catalogue/genomic-order-management-service-fhir) - lab adds the report to the central record; the Trust is notified by the [MNS genomic order event](https://digital.nhs.uk/developer/api-catalogue/multicast-notification-service/genomic-order-event), then looks it up | Unified Genomic Record (UGR) - search the central record | [GOMS](https://digital.nhs.uk/developer/api-catalogue/genomic-order-management-service-fhir) - order status updates. Codes for reject and cancel still to be confirmed |
| **Radiology** | No national service - local order comms | No national service - local radiology system | [National Imaging Registry (NIR)](https://digital.nhs.uk/developer/api-catalogue/national-imaging-registry-api) - search and retrieve (IHE XCA, FHIR planned) | Not covered - local only |

On a single cancer pathway the Trust needs all three rows, so it has to support every approach in this table, and keep its local connections for the gaps. Across one pathway that is **four different interaction styles** (FHIR Document, orchestrated single FHIR server (GOMS), FHIR RESTful search (UGR), IHE XCA), as well as its local HL7 v2.

For each step, the FHIR interaction used and how the NHS Trust handles it are set out in [Appendix A](#appendix-a-fhir-interaction-and-how-the-nhs-trust-handles-it).

#### GOMS as order comms

GOMS may well take on the role of **order comms** for genomic tests: clinicians would place genomic orders in GOMS, and the regional diagnostic service would receive them from there. This would give NHS Trusts an alternative way to send genomic orders to regional diagnostics **without building HL7 v2 or FHIR feeds** from their EPR.

This is a cheap option, and it follows a **tried and tested route**. The same pattern is already in place:

- **In pathology**, where GPs use order comms (typically provided through the pathology service) to send orders and receive reports back ([Appendix E](#appendix-e-gp-pathology-message-edifact-identifiers)).
- **In the NHS e-Referral Service (eRS)**, which acts as order comms for GP referrals: the GP creates the referral in eRS, and the receiving provider picks it up from eRS, rather than from a feed out of the GP system.

The trade-off is that the order is not placed in the Trust's EPR, so the EPR has no Order Placer Number for it. To the EPR, the report that comes back is an **unsolicited report** ([1.4](#14-order-placer-number)), which has to be matched to the patient and the period of care by other means, such as the spell number. Both routes are likely to exist side by side: order comms (including GOMS) where EPR integration is not justified, and the closed loop from the EPR where it is.

#### Example: one genomic report, several routes

The reverse leg of the lung cancer example shows the same effect from the laboratory's side. Once a Genomic Clinical Scientist has authorised a genomic report, NW Genomics has to send the **same report** by several different routes, each with its own format and interaction style:

| Route | Recipient | Format / interaction |
|-------|-----------|----------------------|
| Report back to the requester | Trust EPR | HL7 v2 `ORU_R01` with PDF (IHE LTW LAB-3) |
| Authorised findings for reflex testing | Pathology laboratory | HL7 v2 `ORU_R01` with PDF |
| Shared care record | ICB Shared Care Record | IHE XDS / XCA, or HL7 v2 `MDM_T02` |
| UGR Phase 1 - the narrative report | National Record Locator and document store | Document reference and PDF |
| UGR Phase 2 - the structured results | Patient Data Manager | FHIR structured results |

```mermaid
flowchart LR
    subgraph LAB["NW Genomics - event by event"]
        direction LR
        LIMS["Genomic<br/>laboratory system"]
        RES["Discrete results<br/>HL7 FHIR Genomics Reporting"]
        AUTH(["Genomic Clinical Scientist reviews<br/>and authorises the report<br/>(clinical attestation)"])
        RPT["Structured narrative report<br/>(clinically assured FHIR Document)<br/>EU Laboratory Report"]

        LIMS --> RES
        RES --> AUTH
        AUTH -- "only once assured" --> RPT
    end

    subgraph LOCAL["Local and regional"]
        EPR["Trust EPR"]
        PATH["Pathology<br/>(if reflex)"]
        SHARED["ICB Shared Care Record"]
    end

    subgraph NAT["NHS England - Unified Genomic Record"]
        NRL["National Record Locator<br/>and document store"]
        PDM["Patient Data Manager"]
    end

    RPT -- "ORU_R01 + PDF" --> EPR
    RPT -- "authorised findings<br/>ORU_R01 + PDF" --> PATH
    RPT -- "XDS / XCA or MDM_T02" --> SHARED
    RPT -.->|"UGR Phase 1<br/>narrative"| NRL
    RPT -- "UGR Phase 2<br/>authorised results" --> PDM

    classDef national fill:#E1F5EE,stroke:#0F6E56,color:#085041
    classDef assure fill:#E6F1FB,stroke:#185FA5,color:#0C447C,stroke-width:3px
    class RES,RPT national
    class AUTH assure
```

Every route starts from the same authorised report and the same data model. The cost comes from the number of different routes, not from the content.

### 2.3 The cost falls on NHS Trusts, not suppliers

Most Trust systems (the EPR, the laboratory system, the radiology system) still use HL7 v2. Every national service that takes a different approach needs its own "translator" in the Trust's integration engine. The integration engine is run by the Trust, so the Trust pays for each translator, not the supplier of the clinical system and not the national service.

```mermaid
flowchart LR
    TRUST["Trust systems<br/>EPR, laboratory, radiology<br/>(HL7 v2 - from suppliers)"]
    TIE["Trust integration engine<br/>(run and paid for by the Trust)"]

    TRUST <--> TIE

    TIE <-- "translator 1" --> A["GOMS"]
    TIE <-- "translator 2" --> B["Pathology FHIR API"]
    TIE <-- "translator 3" --> C["National Imaging Registry"]
```

Each translator costs the Trust in several ways:

- **Building it:** each service needs different technical skills and a separate development project.
- **Learning the other service's rules:** some services expect the Trust to build the order exactly as the receiving service wants it. The Trust has to understand and keep up with the other organisation's processes.
- **Testing and approval:** each service has its own onboarding, testing and security approval.
- **Keeping up with change:** many of these services are still in development or beta, so the translator has to be reworked each time they change.
- **Running old and new side by side:** where a service only covers part of the loop (for example, the Pathology FHIR API sends reports but not orders), the Trust's existing connections have to stay too.
- **Matching results by hand:** if a service doesn't send back the Trust's order or spell numbers, staff have to work out which pathway a result belongs to. This is a clinical safety risk as well as a cost.
- **Work outside the national services:** subcontracted laboratory work, discrete results from analysers and modalities, out of country genomic data analysis, and point of care testing all sit outside the integration covered by NHS England services ([3.1](#31-follow-the-workflow-trusts-already-use)). These are integrated, and paid for, locally.

**This cost is repeated in every NHS Trust in England**, for every new national service.

#### The move from HL7 v2 to FHIR

The cost of moving from HL7 v2 to FHIR is also falling on NHS Trusts, not suppliers. Supplier systems still send and receive HL7 v2, so the conversion to FHIR happens in the Trust's integration engine.

This includes **working out how to convert** from HL7 v2 to FHIR, not just building it. Both NW Genomics ([IHE LTW](https://nw-gmsa.github.io/en/LTW.html)) and NHS England ([GOMS](https://digital.nhs.uk/developer/api-catalogue/genomic-order-management-service-fhir)) have included guidance for NHS Trusts performing this conversion. The guidance is useful, but it confirms that the conversion is expected to happen in each Trust, rather than in the supplier's product.

#### Changes have to be made in HL7 v2 as well as FHIR

Because most of the workflow is still HL7 v2, a change expressed only in FHIR is not enough. If a national FHIR specification adds an identifier, a code system or a new element, the Trust's systems can only send or receive it once the same change is also made in HL7 v2: in the supplier's product, and in the mapping in the Trust's integration engine. Until then, the FHIR element is either left empty or has to be filled in by the integration engine from somewhere else.

This is why NW Genomics has produced an [HL7 v2.5.1 standard](https://nw-gmsa.github.io/en/hl7v2.html) alongside its FHIR profiles, based on [IHE LTW](https://nw-gmsa.github.io/en/LTW.html) and following the same canonical model ([2.7](#27-case-study-nw-genomics-canonical-model)). Each change to the model is defined in both, so Trusts and suppliers can implement it in the HL7 v2 they already use. National FHIR specifications would be easier to adopt if they came with an equivalent HL7 v2 definition, or a defined HL7 v2 mapping, for as long as Trust systems remain HL7 v2 based (R16).

#### IHE XDS / XCA

The same appears to be happening with IHE document sharing. Connecting to services such as the [National Imaging Registry](https://digital.nhs.uk/developer/api-catalogue/national-imaging-registry-api) needs an IHE XDS / XCA gateway, and converting the Trust's reports and images into XDS / XCA also appears to be falling on NHS Trusts (or their imaging networks), rather than on suppliers.

```mermaid
flowchart LR
    SUP["Supplier systems<br/>EPR, laboratory, radiology<br/>HL7 v2"]

    subgraph TRUST["NHS Trust - cost falls here"]
        direction TB
        C1["Translators per national service"]
        C2["HL7 v2 to FHIR conversion<br/>(designing it, not just building it)"]
        C3["IHE XDS / XCA conversion"]
        C4["Supplier HL7 v2 upgrades<br/>(asked for by the Trust)"]
    end

    NAT["National services<br/>FHIR, IHE XDS / XCA"]

    SUP --> TRUST --> NAT
```

> **Railway analogy:** [Chapter 1: Private owners, public rules](01-DiagnosticRailNetwork.md#private-owners-public-rules)

### 2.4 HL7 v2 versions

The HL7 v2 issues we have found are about **versions**, not semantics. Suppliers are spread across several HL7 v2 versions, and the version limits what the Trust can exchange, whatever the national service uses. Again, it is the Trust that has to ask its suppliers for the upgrade.

For example, to support specimens (needed for pathology and genomics), the problem was not getting a supplier to support FHIR `Specimen`. It was getting the supplier to support the HL7 v2 Specimen segment (`SPM`), which meant moving from HL7 v2.3 `ORM_O01` to HL7 v2.5.1 `OML_O21`.

The same will happen with FHIR `Task`. To support order fulfilment workflow (e.g. GOMS `Task` status), suppliers will need to move from HL7 v2.3 or v2.5.1 to HL7 v2.8.

| HL7 v2 version | What it supports | FHIR equivalent | What the Trust has to ask the supplier for |
|----------------|------------------|-----------------|--------------------------------------------|
| 2.3 (`ORM_O01`) | Orders and reports. Often no Specimen (`SPM`) | `ServiceRequest`, `DiagnosticReport` | An upgrade to 2.5.1 to support specimens |
| 2.5.1 (`OML_O21`) | Orders, reports and specimens. Matches IHE LTW and basic FHIR orders and reports | `ServiceRequest`, `Specimen`, `DiagnosticReport` | An upgrade to 2.8 to support order fulfilment |
| 2.8 | Orders, reports and specimens, plus order fulfilment (task) workflow | `ServiceRequest`, `Specimen`, `DiagnosticReport`, `Task` | - |

```mermaid
flowchart LR
    V23["HL7 v2.3<br/>ORM_O01<br/>orders and reports"]
    V251["HL7 v2.5.1<br/>OML_O21 + SPM<br/>adds specimens"]
    V28["HL7 v2.8<br/>adds order fulfilment<br/>(task workflow)"]

    V23 -- "needed for FHIR Specimen" --> V251
    V251 -- "needed for FHIR Task" --> V28
```

Moving to FHIR does not remove this work. A national service that needs FHIR `Specimen` or `Task` still depends on the Trust's suppliers supporting the matching HL7 v2 version, because that is what the Trust's systems use.

> **Railway analogy:** [Chapter 1: The gauge problem](01-DiagnosticRailNetwork.md#the-gauge-problem)

### 2.5 National services are designed service by service

The national services are mostly built around **national records and registries**: a central order record (GOMS), report push (Pathology FHIR API), and search and retrieve (National Imaging Registry, Unified Genomic Record). Each covers part of the loop, and each was designed, sensibly, for its own purpose. What is missing is a shared model across them.

In terms of the [EHR System Composition Patterns](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/ehr-system-composition.html) in the EU Health Data API ([2.7](#nw-genomics-an-aggregator-internally-a-facade-externally)), the national services use two different patterns, and the National Record Locator mixes them:

| National service | Pattern | How it works |
|---|---|---|
| **Pathology** (Pathology FHIR API) | **Central repository / registry** | Reports are pushed to a national store (Patient Data Manager), where they are read by GPs and other users |
| **Genomics** (GOMS, UGR) | **Central repository / registry** | Orders are held in a central order record (GOMS). Reports are held nationally in the Unified Genomic Record (NRL and national data store for Phase 1, Patient Data Manager for Phase 2) |
| **Imaging** (National Imaging Registry) | **Federated aggregator** | Reports and images stay in the imaging networks' own systems. The registry searches them (IHE XCA) and presents them through one national boundary |
| **Shared records** (National Record Locator) | **Central registry, with a mix of both** | A central index of pointers. Some documents stay in the provider's own systems and are retrieved from there (a federated repository, as with an aggregator); others are held in a national store (a central repository), as for UGR Phase 1 |

Each pattern is reasonable on its own. But they differ from each other, and from the closed loop that NHS Trusts and regional diagnostic services run, so a Trust or region connecting to all three has to support each pattern separately. A shared pathway model would let the same identifiers, and the same way of finding a report for an order ([4.6](#46-sharing-reports-as-documents)), work across both patterns.

```mermaid
flowchart LR
    subgraph TRUSTW["English NHS workflow - Trusts<br/>HL7 v2 + IHE LTW / RAD"]
        direction TB
        TO["Order"] --> TA["Accept / reject / cancel"] --> TR["Report back<br/>to the requester"]
        TID["Pathway identifiers carried<br/>end to end"]
    end

    subgraph NHSE["NHS England services<br/>designed service by service"]
        direction TB
        N1["GOMS<br/>central order record"]
        N2["Pathology FHIR API<br/>report push"]
        N3["NIR / UGR<br/>search and retrieve"]
        NID["Pathway identifiers<br/>not yet carried consistently"]
    end

    TRUSTW -- "Trust integration engine<br/>translates for each service" --> NHSE
```

This difference in approach explains the identifier gaps in [section 1](#1-workflow-modelling). The Trust workflow needs the spell, order and patient identifiers to close the loop. A national record or registry, designed around one service, does not need them for its own purpose, so without a shared pathway model they are not carried consistently. This is an example of Conway's law: the interfaces follow the structure of the programmes that build them ([2.7](#why-nw-genomics-is-seeing-this-first-conways-law)).

#### No cross-service owner of the pathway model

NHS England's delivery is organised around **technical services**: each API or platform has its own team, scope and roadmap. What appears to be missing is the **glue between them**: a function that owns the parts of the model that no single service needs for itself, but that the clinical pathway needs across all of them. The delivery focus is on technical solutions, and the shared pathway model falls between them.

Our own experience shows the effect. **For over a year, we have proposed adding the pathway identifiers in [section 1](#1-workflow-modelling) to national services.** These proposals have been declined, because each service, considered on its own, does not need them, and there is no cross-service owner to take them on. This is not a failing of any one service: each is working to its own scope. It is a gap in how the services are organised together, and it is why we ask for the pathway model to be owned nationally, across services (R0, R2).

<div class="alert alert-warning" role="alert">
<b>Issue:</b> because NHS England delivers national services one at a time, each new service adds another translator for every NHS Trust, and a single cancer pathway can use many of these services. The cost of the different interaction styles falls on NHS Trusts, not on suppliers or national services. Delivering the services collectively, on a shared model, would let this work be done once.
</div>

### 2.6 Choosing an interaction pattern

The cost to NHS Trusts comes less from moving between HL7 v2 and FHIR than from the **different FHIR interaction patterns** used by each national service. HL7 v2 and FHIR can follow the same data model, so translating between them is mostly a mapping exercise. Translating one FHIR interaction pattern into another (a message into a transaction, or a message into a document) changes who does the work and what has to be built, and that is where the cost is.

Without a common diagnostic data model, HL7 v2 and FHIR implementations each end up with their own models, and every translation has to deal with both differences at once. **The underlying issue is the absence of core diagnostic standards**, ideally defined in FHIR and backported to HL7 v2 ([3.3](#33-define-data-standards-in-fhir-backport-to-hl7-v2)). The NW Genomics case study in [2.7](#27-case-study-nw-genomics-canonical-model) shows how this works in practice.

The variety of FHIR interaction methods is also leading to **different data standards**. Each national service defines its own FHIR profiles to suit its own interaction, so the same order or report is modelled differently from one service to the next. UK Core does not yet fill this gap: it does not yet have detailed coverage of the diagnostic models used in the NHS, and critically it does not yet cover the **workflow data requirements** that NHS Trusts (and their suppliers) need, such as the pathway identifiers in [1.2](#12-pathway-identifiers) and the common diagnostic coding in [1.7](#17-common-diagnostic-coding).

#### Four interaction patterns

The same closed loop can be built in four ways:

| Pattern | How it works | Where the business logic runs | Example |
|---------|--------------|-------------------------------|---------|
| **Messaging** | The sender says what happened. Each system persists data to its own rules | Each system, for itself | HL7 v2 with IHE LTW / RAD, FHIR Messages |
| **Orchestrated - single FHIR server** | One FHIR server holds the order, its status (`Task`) and the report. Placer and filler create, update and read resources on it (RESTful or transaction `Bundle`), and find changes by event notification or by searching | The sender, following the server owner's rules | GOMS with MNS (notify then read) |
| **Orchestrated - placer and filler FHIR servers** | The placer and the filler each have their own FHIR server and write only to it. Each notifies the other, which reads what it needs from the other's server | Each system, for itself | [HL7 FHIR workflow communication patterns](https://hl7.org/fhir/R4/workflow-communications.html) - not yet used by NHS England services |
| **Documents** | The report is clinically assured and stored in a document repository, to be read when needed | The author of the document | IHE XDS / XCA, NRL, FHIR Document |

Diagrams for each pattern, and a more detailed analysis of their trade-offs, are in [Appendix B](#appendix-b-interaction-patterns-in-detail).

<div class="alert alert-info" role="alert">
<b>Closed loop orders and reports are messaging, whichever FHIR mechanism carries them.</b> Recognising this lets one pattern be shared across services, rather than each service choosing a different mechanism for the same exchange.
</div>

#### The cost to NHS Trusts

These alternatives to messaging also cost NHS Trusts more:

- **A single orchestrated FHIR server is costly to build.** The Trust has to build the recipient's records to the recipient's rules, which needs FHIR knowledge at a more advanced level than messaging would require. Few Trust integration teams have these skills today, so this often means extra staff, training or supplier support. It also has to subscribe to and process event notifications (e.g. MNS over MESH or AWS SQS), or poll for changes, then read back and translate each order status and report.
- **Placer and filler FHIR servers need a FHIR server in every Trust.** Business logic stays with each system, but the Trust has to run and secure its own FHIR server and notification endpoint, which few Trusts or EPRs provide today.
- **FHIR Documents need content the Trust doesn't have.** Strictly speaking, a FHIR Document must be human readable. For pathology reports, this readable content is not present in the existing HL7 v2 report (`ORU_R01`), so the Trust has to build it in its integration engine. This adds cost, and whether recipients need the readable content has not been agreed nationally.

Agreeing nationally whether readable content is needed, and who creates it, would avoid each Trust working this out, and paying for it, separately.

#### Summary

| Pattern | What it is meant to be | What we are seeing in practice | Who carries the business logic | Scales to many senders and recipients | Cost to the NHS Trust |
|---------|------------------------|--------------------------------|--------------------------------|---------------------------------------|-----------------------|
| **Messaging** (HL7 v2, FHIR Message) | The sender says what happened | Used by Trusts today, with IHE LTW / RAD | Each recipient, for itself | Yes | Lowest - matches existing Trust systems and skills |
| **Orchestrated - single FHIR server** | A shared order record on one FHIR server, with steps picked up by notification or search | Messaging, with the sender running the recipient's business logic, split into a write, a notification and a read | The sender, on the recipient's behalf | Less well - every sender is tied to each recipient's rules | High - advanced FHIR skills, the recipient's rules to build and maintain, and notification subscription |
| **Orchestrated - placer and filler FHIR servers** | Each system publishes its own resources and notifies the other | Rarely seen in NHS England services | Each system, for itself | Yes - each side writes only to its own server | Medium - a FHIR server and notification endpoint in each Trust, but no other service's rules to build |
| **FHIR Document** | A readable, attested clinical report that can be shared as is | Sometimes used without the narrative and attestation | The author of the document | Yes, when narrative and attestation are included | High where the Trust has to build readable content that is not in `ORU_R01` |

<div class="alert alert-warning" role="alert">
<b>Issue:</b> messaging is not the problem. Orders and reports in a closed loop are messaging, and HL7 v2 with IHE LTW / RAD already does this well. We suggest national services treat it as messaging and use it consistently (as FHIR Messages, or HL7 v2), and keep FHIR Documents for readable, attested clinical reports. Choosing a different mechanism for each service, rather than one shared pattern, moves cost onto Trusts and makes the interfaces less scalable.
</div>

### 2.7 Case study: NW Genomics canonical model

NW Genomics has chosen to build on what already works. Instead of replacing the HL7 v2 interfaces that Trusts and laboratories already use, it created a **single canonical data model**, compatible with UK, EU and genomic standards, that spans HL7 v2, IHE XDS and FHIR.

```mermaid
flowchart LR
    subgraph IN["Trusts and laboratories"]
        V2["HL7 v2.3 / v2.4 / v2.5.1<br/>orders and reports"]
        LIMS["NW Genomics LIMS<br/>primary and secondary,<br/>genomic and non-genomic<br/>(aligned to canonical v2.5.1)"]
    end

    subgraph ROX["NW Genomics integration"]
        CAN["Canonical model<br/>HL7 v2.5.1 + FHIR<br/>(one data model)"]
        TX["Transformation modules<br/>v2 to and from FHIR"]
        ADT["FHIR interaction adapter<br/>Message to Transaction"]
        ADD["FHIR interaction adapter<br/>Message to Document"]
        REPO[("FHIR Repository")]
    end

    subgraph OUT["Current"]
        XDS["Shared care records<br/>(MDM_T02 now,<br/>IHE XDS / XCA future)"]
        HDA["EU Health Data API"]
    end

    subgraph FUT["Future - national services"]
        GOMS["GOMS<br/>(FHIR Transaction)"]
        UGR["UGR<br/>(FHIR Document)"]
    end

    V2 --> CAN
    LIMS <--> CAN
    CAN <--> TX
    TX --> XDS
    TX -- "FHIR Message" --> ADT
    TX -- "FHIR Message" --> ADD
    ADT --> REPO
    REPO --> HDA
    ADT -.-> GOMS
    REPO -. "discrete results<br/>to enhance the message" .-> ADD
    ADD -.-> UGR

    classDef future fill:#FAEEDA,stroke:#854F0B,color:#633806,stroke-dasharray:4 3
    class GOMS,UGR future
```

What we have found:

- **Translating between HL7 v2 and FHIR is straightforward and low risk** when both follow the same model. Bringing HL7 v2.3 and v2.4 feeds up to the canonical v2.5.1 model was quick.
- **Conversion is quickest when the data model is agreed first.** Without an agreed model, a FHIR conversion becomes a redesign, and the time taken depends more on experience and familiarity with the standards than on the standards themselves.
- **NHS Trusts integrate once, with NW Genomics, not with each LIMS.** NW Genomics has several LIMS: the primary LIMS of the former Liverpool and Manchester GLHs, and a number of secondary LIMS. We have also extended the same approach to non-genomic LIMS. Because every LIMS connects through the canonical model, a Trust does not have to integrate with any individual LIMS, and is not affected when work moves between them. This is likely to be a cost saving for NHS Trusts.
- **Most of our internal effort has gone into the LIMS**: moving its data to fit the canonical v2.5.1 model. This is the step that makes us ready to connect to both GOMS and the Unified Genomic Record.
- **The FHIR interaction pattern is handled by adapters**, separate from the data model. The transformation modules produce a FHIR Message, and a *Message to Transaction* adapter writes it into our FHIR Repository. This prepares us to conform to the [HL7 Europe Health Data API](https://hl7.eu/fhir/health-data-api/1.0.0-ballot/en/). The same adapters will be reused for the future national integrations: *Message to Transaction* for GOMS, and *Message to Document* for the Unified Genomic Record. For UGR, the *Message to Document* adapter will also read discrete results from the local FHIR Repository to enhance the message before building the document (see [UGR Delivery](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/UGRDelivery.md)).
- **NHS Trusts have welcomed the canonical model**, along with standardising HL7 v2 on version 2.5.1. Trusts have also helped shape the model: requirements such as the Order Placer Number ([1.4](#14-order-placer-number)) and the Hospital Provider Spell Number / account number ([1.3](#13-hospital-provider-spell-number)) came from them.
- **Different groups of developers work on different interactions.** The order and report with the Trust (LAB-1 and LAB-3) involve software engineers from NHS Trusts, working in HL7 v2. Within NW Genomics, the work orders and discrete results (LAB-4 and LAB-5) are often implemented by data engineers and data scientists. These interactions are frequently FHIR only and focused on discrete results. The canonical model gives both groups the same definitions, whichever standard they work in.
- **Following the IHE methodology pays back.** It puts the clinical pathway, and the IHE LTW interactions, at the centre of each project. This took a little longer at first than a traditional point to point interface, but new integration requests are now delivered faster.

#### Skills and language

Much of the difficulty in FHIR projects is familiarity and language, not technology, and is best addressed by education.

- **People work in the terms they know.** Even on FHIR projects, most project staff use IHE LTW interaction terms or HL7 v2 terms such as Order Placer Number, Account Number and Medical Record Number. Discussions about FHIR often have to fall back on the HL7 v2 segment position (e.g. `ORC-2`, `PV1-19`) to be understood.
- **We use these as the shared language.** Rather than asking staff to learn FHIR terms first, the canonical model names each data item in the terms people already use, and maps it to HL7 v2 and FHIR ([2.8](#28-interactions-and-workflow-data-models)). This is the "ubiquitous language" of domain driven design.
- **SNOMED CT adoption is easiest when framed practically.** Presenting it as standardising the specimen type (`SPM-4`) between organisations made it a straightforward, shared step.

#### Data contracts with NHS Trusts

The canonical model is, in practice, a set of **data contracts** agreed between NW Genomics and the NHS Trusts in the North West. In FHIR these are profiles. Each contract holds both NW Genomics' requirements and the Trusts' own: for example, the Order Placer Number and the spell number came from the Trusts ([1.3](#13-hospital-provider-spell-number), [1.4](#14-order-placer-number)).

Our evidence is still genomics focused. We expect the same collaborative approach, applied to pathology and imaging, to arrive at the **same data models**, because the closed loop and its identifiers are the same ([1.1](#11-the-closed-loop)). Other models support this. [Appendix D](#appendix-d-comparison-of-published-data-models) compares the published ones:

- **Wales** - the [DHCW HL7 v2.5.1 `ORU_R01`](https://nw-gmsa.github.io/DHCW-HL7-v2-5-1-ORUR01-Specification.pdf) results specification, approved by the Welsh Technical Standards Board's Interoperability Standards Working Group. NW Genomics already builds on it.
- **Yorkshire and Humber** - the [Interweave](https://fhir.interweavedigital.com/R4/index.html) FHIR profiles for the shared care record, described as based on "practical experience with early implementers" and "the data which providers are typically able to offer, and also the data which consumers find they need". NW Genomics' encounter grouping is compatible with it, and uses its NICIP codes.
- **Genomics England** - Genomics England Limited's test order model uses similar modelling, with the same identifiers under different names: `REFERRAL.referral_id` is the Order Group Number, `patient_ngis_id` is a patient identifier, `REFERRAL_TEST.referralTestId` is the Order Filler Number, and `GERMLINE_SAMPLE.labSampleId` is the specimen identifier.
- **NHS pathology messaging** - the national GP pathology message (EDIFACT, ISB 1557) came from standardisation work supported by the Royal College of Pathologists, the Royal College of GPs and the BMA, and became a single national model. It carries the order placer and filler numbers and both specimen numbers, but not the spell number, the Order Group Number, or an MRN tied to its issuing organisation: it was designed to send results to GPs, not to run the hospital order loop ([Appendix E](#appendix-e-gp-pathology-message-edifact-identifiers)).

The National Pathology Exchange (NPEx) may follow a similar shared model for laboratory to laboratory referrals, but its message model is not published.

[Appendix D](#appendix-d-comparison-of-published-data-models) compares the NW model with DHCW, Interweave, UK Core and the EU Laboratory Report, element by element. Where the models were built for the closed loop (NW Genomics and DHCW), they largely agree. Interweave, built for a shared care record, leaves out some workflow identifiers. This suggests the **purpose** of a model, as much as the collaboration behind it, decides what it contains.

#### NW Genomics: an aggregator internally, a facade externally

The architecture NW Genomics has arrived at matches a pattern described in the HL7 Europe [EU Health Data API](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/). Its [Provider-Internal Exchange](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/usecase-provider-internal-exchange.html) use case notes that "a healthcare provider commonly deploys multiple EHR systems", and that these can be presented through "a gateway, facade, aggregator, or registry-style deployment ... [as] a single EHR system boundary". Its [EHR System Composition Patterns](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/ehr-system-composition.html#aggregator) describe the **aggregator**:

> "An aggregator can provide the API surface for multiple underlying systems. In this approach, the exposed EHR system boundary is the combination of the underlying systems. Testing and conformance are assessed at that combined boundary, not separately for each underlying system."

Internally, NW Genomics uses this aggregator pattern **around its own LIMS**, rather than around an EPR. The several LIMS, genomic and non-genomic, sit behind one boundary: the canonical model, the NW Genomics integration and the FHIR Repository. Conformance and testing are done once, at that boundary, not for each LIMS.

Externally, the same boundary is presented to national services (GOMS, UGR) through a [**facade**](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/ehr-system-composition.html#facade): adapters that turn the canonical model into each national service's API and interaction pattern, without changing the LIMS behind it. NHS Trusts and other regions connect to the canonical model itself, sometimes through a **transform** from their own HL7 v2. We call this a transform rather than a facade. The underlying workflow is still HL7 v2, and effectively based on [IHE LTW](https://nw-gmsa.github.io/en/LTW.html), and the canonical model follows that workflow, so connecting a Trust only changes the format of the data, not the interaction. A facade only appears where NHS England services are used, because their interaction patterns differ from that workflow, so the canonical model has to be presented as another service's API and interaction pattern.

```mermaid
flowchart LR
    subgraph SRC["Underlying systems"]
        L1["Primary LIMS<br/>(former Liverpool GLH)"]
        L2["Primary LIMS<br/>(former Manchester GLH)"]
        L3["Secondary LIMS"]
        L4["Non-genomic LIMS"]
    end

    subgraph AGG["NW Genomics - aggregator around its LIMS<br/>(single system boundary)"]
        CAN["Canonical model<br/>NW Genomics integration"]
        REPO[("FHIR Repository")]
        CAN <--> REPO
        FAC["Facade<br/>national service adapters"]
        CAN <--> FAC
    end

    subgraph CON["Connected parties"]
        T["NHS Trusts<br/>(LAB-1 / LAB-3)"]
        N["National services<br/>GOMS, UGR"]
        R["Other regions<br/>e.g. NE&Y"]
        H["EU Health Data API<br/>consumers"]
    end

    L1 & L2 & L3 & L4 <--> CAN
    CAN <--> T
    FAC <--> N
    CAN --> R
    REPO --> H
```

The **registry** pattern on the same page also appears in our design, in the planned shared care record feed for Lancashire and South Cumbria (IHE XDS / XCA). The converter in front of the Alder Hey and Liverpool Women's integration engines is a transform, not a facade: it maps the Trust's HL7 v2 to the canonical model without changing the Trust's own systems, and no NHS England service is involved.

#### A regional pattern that could scale

This combination, an aggregator internally and a facade externally, looks like a useful **regional integration architecture**, and one that could be repeated in other regions. In places, NW Genomics is already working this way for the region: the same canonical model and integration are being used for non-genomic LIMS, such as Clatterbridge pathology ([How organisations connect](#appendix-c-how-organisations-connect-to-the-canonical-model)), and the adapters built for GOMS and UGR could act as shared **national integration adapters** for the Trusts that connect to us.

```mermaid
flowchart LR
    subgraph EACH["Each Trust builds its own"]
        direction TB
        TA["Trust A<br/>v2 to FHIR + adapters"]
        TB["Trust B<br/>v2 to FHIR + adapters"]
        TC["Trust C<br/>v2 to FHIR + adapters"]
    end

    subgraph REG["Built once, regionally"]
        direction TB
        T1["Trust A"] & T2["Trust B"] & T3["Trust C"] -- "canonical HL7 v2" --> HUB["Regional integration service (facade)<br/>v2 to FHIR + adapters"]
    end

    EACH --> NAT1["National services"]
    HUB --> NAT2["National services"]
```

Converting HL7 v2 to FHIR, and adapting to each national interaction pattern ([2.6](#26-choosing-an-interaction-pattern)), is likely to be **cheaper done once, regionally, than separately by each NHS Trust**. Each Trust only has to send standardised HL7 v2, which its systems already support ([2.4](#24-hl7-v2-versions)), and the work to keep up with each national service is done in one place.

A shared service like this is also likely to be **quicker to deliver**. A new national service, or a change to one, can be built and tested once by the regional service, rather than waiting for each Trust to schedule the work with its integration engine team and its suppliers.

Where a Trust uses NHS England services, the regional integration service acts as its [**facade**](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/ehr-system-composition.html#facade), as described in the EU Health Data API:

> "In this approach, the base EHR system is not updated. The facade uses proprietary APIs or internal integration points to provide the Interoperability Component API surface. The boundary of the EHR system is still the grey box, so the facade is treated as part of the deployed EHR system."

For the Trust, the "internal integration points" are the HL7 v2 feeds its EPR, Order Comms and LIMS already produce. The facade turns these into the FHIR API surface, and the national interaction patterns, that national services expect, without the Trust's own systems being changed. The difference is that the facade does not have to be built by each Trust: one regional facade can serve every Trust in the region.

There are therefore two places this facade can sit: in each Trust's integration engine, as today, or once, regionally, on behalf of all the Trusts in the region, as NW Genomics does for GOMS and UGR. Where no NHS England service is involved, the same work is only a transform between HL7 v2 and the canonical model, because the underlying workflow is still HL7 v2, and effectively IHE LTW based.

We believe NHS England already expects a pattern of this kind. National FHIR services assume that a Trust can present a FHIR API surface, but most Trust systems still only send and receive HL7 v2 ([2.3](#23-the-cost-falls-on-nhs-trusts-not-suppliers)), so in practice a facade is needed somewhere. The open question is **where it should sit, and how it is resourced**: today it is built separately in each Trust's integration engine, whereas a regional facade, such as the NW Genomics integration services, would let it be built once. Recognising the facade as an expected pattern, and saying where it should sit, would help regions and Trusts plan for it.

#### Why NW Genomics is seeing this first: Conway's law

Conway's law observes that organisations design systems that copy their own communication structure. It appears throughout this page, nationally and regionally:

- **Nationally**, each diagnostic service is delivered by its own programme, so each has its own model and interaction style ([2.5](#25-national-services-are-designed-service-by-service)). A collective model needs a collective structure to own it.
- **Regionally**, how a diagnostic service integrates follows how it is organised and supplied.

Regional diagnostic services are new. They are a result of NHS England changing how genomics, pathology and imaging services are provided, and each region is working out its integration at the same time. NW Genomics has taken a different route from many:

| | NW Genomics | Many other regional diagnostic services (genomics, pathology, imaging) |
|---|---|---|
| **LIMS** | Several LIMS today (primary, secondary and non-genomic). A single LIMS supplier is also a long-term aim | Centralising on a single LIMS supplier |
| **Integration** | Own middleware: a regional / diagnostic service integration engine, with the canonical model | Mostly no internal middleware. Integration is more likely to be asked of the LIMS supplier |
| **Effect** | Integration capability is held by the service, so new connections can be reused | Integration is provided through the supplier's product and contract |
| **Visibility of cost** | Sees the cost of each national interaction pattern directly | Integration costs are bundled into supplier contracts, so are less visible nationally |

Both approaches are reasonable for the organisations involved. But it means the cost of the different national interaction patterns is **particularly visible to NW Genomics**. In other services the same cost is still paid, through supplier contracts and each Trust's integration engine, but it is less visible nationally. The issues on this page are therefore probably wider than our experience alone suggests. We are happy to share this experience with other regions and with NHS England.

#### A clinical informatics view

NW Genomics also has a **clinical informatics** component, alongside its integration engineering. This means we look at interoperability in terms of the **wider clinical pathway**, not just genomics. The cancer pathway in [section 1](#1-workflow-modelling) is an example. A genomic result is only useful at the MDT if it can be brought together with the imaging and pathology results, for the same patient and the same period of care.

This pathway view is probably critical to delivering the **10 Year Cancer Plan**, which depends on diagnostic results moving between services along the cancer pathway. It is the same health informatics view described in [4.1](#41-health-informatics), and the reason for R7.

<div class="alert alert-warning" role="alert">
<b>Funding:</b> NW Genomics is funded for genomic testing. It is not funded as a regional integration service for laboratory and radiology data, for interaction standards, to tackle pathway-wide interoperability, or to train NHS Trusts in FHIR. Where we already support non-genomic services, this has followed from the genomics work rather than from a funded remit, and the cross-service issues on this page are raised because our informatics work makes them visible, not because we have a remit to resolve them. Scaling the regional pattern ([above](#a-regional-pattern-that-could-scale)), in the North West or in other regions, would need that role to be recognised and funded, and we would welcome a discussion on how it could be supported.
</div>

How Alder Hey, Liverpool Women's, MFT, Clatterbridge and NE&Y connect to the canonical model is shown in [Appendix C](#appendix-c-how-organisations-connect-to-the-canonical-model).

### 2.8 Interactions and workflow data models

The identifiers needed at each step of the extended workflow ([2.1](#the-same-pathway-at-local-level), [3.1](#31-follow-the-workflow-trusts-already-use)): the order from the Trust (LAB-1), the report back (LAB-3), and the sub-orders and discrete results within and between laboratories (LAB-4 / LAB-5 and IHE ILW LAB-35 / LAB-36). Sub-orders are linked back to the Trust's order through the Order Placer Group Number. A sub-order placer number is optional (recommended in LAB-36): the order placer's specimen identifier can identify the sub-order instead.

```mermaid
sequenceDiagram
    participant EPR as Trust EPR<br/>(Order Placer)
    participant OF as Laboratory<br/>(Order Filler / Requester)
    participant SUB as Subcontractor or analyser<br/>(discrete results)

    EPR ->> OF: LAB-1 Order<br/>Order Placer Number, spell, MRN
    OF ->> SUB: LAB-4 / LAB-35 Sub-order<br/>Specimen Identifier or Sub Order Placer Number,<br/>Placer Group Number
    SUB ->> OF: LAB-5 / LAB-36 Discrete results<br/>Sub Order Filler Number
    OF ->> OF: Results reviewed and report authorised
    OF ->> EPR: LAB-3 Report<br/>Order Placer and Filler Numbers, spell, MRN
```


Each data item maps to **one place in HL7 v2 and one place in FHIR**, whichever interaction or step carries it. This is what makes a canonical model possible ([2.7](#27-case-study-nw-genomics-canonical-model)): the data item is defined once, and the same mapping is reused for the order, the report, the sub-order and the discrete results, in either standard.

| Data Item | HL7 v2 / FHIR | Order Placer (LAB-1) | Order Filler (LAB-3) <br/> Laboratory Report | Requestor (LAB-4/LAB-36) | Subcontractor (LAB-5/LAB-36) <br/> Discrete Results |
|-----------|---------------|----------------------|----------------------------------------------|--------------------------|-----------------------------------------------------|
| Hospital Spell Identifier (NHS Trust) | `PV1-19` / `Encounter.identifier` | &#x2713; (if available) | &#x2713; (if known) | | |
| Order Placer Number | `ORC-2` / `ServiceRequest.identifier` (`PLAC`) | &#x2713; | &#x2713; (if known) | n/a | n/a |
| Order Filler Number (is also Radiological accession number) | `ORC-3` / `ServiceRequest.identifier` (`FILL`) | n/a | &#x2713; | n/a | n/a |
| - Sub Order Placer Number (may be Order Filler Number) | `ORC-2` (sub-order) / `ServiceRequest.identifier` (`PLAC`) of the sub-order | n/a | n/a | Optional (recommended in LAB-36). The Specimen Identifier can identify the order instead | &#x2713; (if known) |
| - Sub Order Filler Number | `ORC-3` (sub-order) / `ServiceRequest.identifier` (`FILL`) of the sub-order | n/a | n/a | n/a | &#x2713; (if known) |
| Order Placer Group Number (Requisition) | `ORC-4` / `ServiceRequest.requisition` | &#x2713; (if known) | &#x2713; (if known) | &#x2713; | &#x2713; (if known) |
| Procedure code (NICIP, National Genomic Test Directory, PaLM Requestable Tests) | `OBR-4` / `ServiceRequest.code`, `DiagnosticReport.code` | &#x2713; | &#x2713; | &#x2713; (sub-order test) | &#x2713; (sub-order test) |
| NHS Number | `PID-3` (`NH`) / `Patient.identifier` (NHS Number) | &#x2713; (if known) | &#x2713; (if known) | &#x2713; (for external LIMS) | &#x2713; (for external LIMS) |
| Medical Record Number (NHS Trust) | `PID-3` (`MR`, assigner ODS code) / `Patient.identifier` (type `MR`, assigner) | &#x2713; | &#x2713; (if known) | | |
| Patient Identifier (Diagnostic Service) | `PID-3` (`PI`) / `Patient.identifier` (type `PI`) | &#x2713; (for subcontracted orders) | | &#x2713; | &#x2713; |
| Specimen Identifier (order placer's, not the accession identifier) | `SPM-2` / `Specimen.identifier` | &#x2713; | &#x2713; (if known) | &#x2713; (can identify the sub-order) | &#x2713; (if known) |
| Specimen Accession Identifier | `SPM-30` / `Specimen.accessionIdentifier` | | &#x2713; | &#x2713; | &#x2713; (if known) |

## 3. Towards a solution

### 3.1 Follow the workflow Trusts already use

Trusts already have a common workflow for pathology, genomics and radiology: the closed loop described by IHE LTW and RAD ([1.1](#11-the-closed-loop)). National services could follow the same workflow, whether they use HL7 v2 or FHIR. This would:

- carry the pathway identifiers end to end, because the workflow needs them;
- cover the whole loop (order, accept or reject, cancel, report), not just part of it;
- be the same for every diagnostic service on the pathway.

The real workflow is wider than the order and the report. Inside each service, the report is built from **sub-orders and discrete results**: analysers and automation in the laboratory (IHE LTW LAB-4 / LAB-5), modalities and images in radiology (DICOM), subcontracted laboratories (IHE ILW LAB-35 / LAB-36), and for genomics, data analysis that may be performed out of country. Point of care testing also sits outside the traditional diagnostic services. The IHE profiles already cover these steps, and the identifiers they need are shown in [2.8](#28-interactions-and-workflow-data-models).

None of these steps is covered by NHS England services. They are integrated locally, which again means the cost falls on Trusts and regional services ([2.3](#23-the-cost-falls-on-nhs-trusts-not-suppliers)).

#### Same interactions, different data model

Laboratory (IHE LTW) and radiology (IHE RAD SWF.b) are often treated as separate integrations. In HL7 v2 they use **the same interaction methods**: an order, an acknowledgement and a report, with the same order control codes and the same pathway identifiers. The report message, `ORU_R01`, is used by both. **The difference is in the data model**: what is ordered, and what the result is about.

| | IHE LTW (pathology, genomics) | IHE RAD SWF.b (radiology) | Same in both |
|---|---|---|---|
| **Order** | `LAB-1` - `OML_O21` | `RAD-2` - `OMG_O19` | Order message from placer to filler. `MSH`, `PID`, `PV1`, `ORC`, `OBR` segments. Order control (`ORC-1`: `NW`, `CA`, `OK`, `UA`). Order Placer Number, Order Filler Number and Order Group Number (`ORC-2` / `ORC-3` / `ORC-4`), spell number (`PV1-19`), MRN and NHS Number (`PID-3`) |
| **Acknowledgement** | `ORL_O22` | `ORG_O20` | Accept or reject the order |
| **Report** | `LAB-3` - `ORU_R01` | `RAD-128` - `ORU_R01` | The same message: `OBR` for the report, `OBX` for its content, the same identifiers |
| **What is ordered** | A test, e.g. PaLM Requestable Tests, National Genomic Test Directory | An imaging procedure, e.g. NICIP | Procedure code in `OBR-4` ([1.7](#17-common-diagnostic-coding)) |
| **What it is about** | A specimen (`SPM`) | An imaging study, scheduled on a modality and identified by an accession number (the Order Filler Number) | - |
| **Result content** | Mostly discrete, coded results (`OBX`) with units and reference ranges | Mostly narrative report text (`OBX`), with references to the images | - |
| **FHIR equivalent** | `ServiceRequest`, `Specimen`, `DiagnosticReport`, `Observation` | `ServiceRequest`, `ImagingStudy`, `DiagnosticReport`, `Observation` | `ServiceRequest`, `DiagnosticReport` |

```mermaid
flowchart TB
    COMMON["Same interaction and core segments<br/>MSH, PID, PV1, ORC, OBR<br/>order control, pathway identifiers<br/>report as ORU_R01"]
    LTW["IHE LTW - OML_O21<br/>+ SPM specimen<br/>+ discrete coded results"]
    RAD["IHE RAD - OMG_O19<br/>+ imaging procedure, modality<br/>+ accession number, image references"]

    COMMON --> LTW
    COMMON --> RAD

    classDef same fill:#E1F5EE,stroke:#0F6E56,color:#085041
    classDef diff fill:#FAEEDA,stroke:#854F0B,color:#633806
    class COMMON same
    class LTW,RAD diff
```

A Trust that already supports one of these has most of what it needs for the other. A common approach for national services ([3.2](#32-one-approach-for-orders-one-for-reports)) does not need a different interaction for each diagnostic area, only an agreed data model for each.

### 3.2 One approach for orders, one for reports

The interactions are already defined: IHE LTW and RAD set out the transactions for the closed loop (order, accept or reject, cancel, report) and IHE ILW for subcontracted work. HL7 v2 messages and FHIR Messages are two ways of carrying the same transactions.

If national services used **one approach for orders** (the IHE LTW / RAD order transactions, carried as HL7 v2 or FHIR Messages) and **one approach for reports** (the IHE report transaction, with the report itself as a clinically attested FHIR Document, see [4.4](#44-clinical-documents)), a Trust would build two translators once and reuse them for every service on the pathway. Better still, suppliers could build them into their products once, for every Trust.

```mermaid
flowchart LR
    subgraph NOW["Today - one translator per service"]
        direction TB
        T1["Trust integration engine"]
        T1 --> A1["GOMS"]
        T1 --> A2["Pathology FHIR API"]
        T1 --> A3["National Imaging Registry"]
    end

    subgraph TARGET["Consistent - one translator per approach"]
        direction TB
        T2["Trust integration engine<br/>or supplier product"]
        O["Orders translator"]
        R["Reports translator"]
        S["All national services<br/>on the pathway"]
        T2 --> O --> S
        T2 --> R --> S
    end
```

| | Today | With a common approach |
|---|---|---|
| **Pathway model** (identifiers, closed loop) | Defined by each Trust and regional service | Defined once, nationally |
| **Translators** | One per national service, built by every Trust | One for orders and one for reports, reused, and ideally built into supplier products |
| **Supplier HL7 v2 versions** | Negotiated by each Trust, one supplier at a time | A national minimum version, part of supplier assurance |
| **Matching reports to orders** | Often by hand | Automatic, through the pathway identifiers |

### 3.3 Define data standards in FHIR, backport to HL7 v2

Data standards for the diagnostic pathway should be **defined in FHIR and backported to HL7 v2**:

- **HL7 v2 is what Trusts and suppliers use.** It carries around 80% of diagnostic traffic today, so a standard that only exists in FHIR will not reach most of the pathway.
- **It is a stepping stone to FHIR.** If HL7 v2 and FHIR follow the same model, moving between them later is a mapping exercise, not a redesign ([2.7](#27-case-study-nw-genomics-canonical-model)).
- **It corrects data at source.** Fixing coding and identifiers where the data is created (the EPR, or the Trust integration engine) is more logical than correcting it in every downstream service. For example, NW Genomics asks Trusts to adopt its HL7 v2 and FHIR data model in their integration engine or EPR.

HL7 v2 is often criticised as semantically weak, with a wide mix of implementation standards. In our experience this need not be the case: standardising v2 and backporting coding standards has been relatively easy (see the [HL7 v2 Standardisation Article](08-CoreDataModel.md)). With IHE LTW and RAD, one pattern covers pathology, genomics and radiology.

In comparison, FHIR in the NHS is becoming **more varied than HL7 v2**: each national service uses a different FHIR or IHE interaction ([2.2](#22-what-each-national-service-covers)). The criticism usually made of HL7 v2 could now apply to FHIR. HL7 v2, once standardised, has proved more consistent than expected, which shows that a common model matters more than the choice of standard.

> **Railway analogy:** [Chapter 1: Steam, diesel and electric](01-DiagnosticRailNetwork.md#steam-diesel-and-electric)

### 3.4 Building on NHS England Genomics

NW Genomics welcomes the approach taken by NHS England Genomics, and has built on it:

- **Adoption of the HL7 FHIR Genomic Report** ([HL7 Genomics Reporting](https://build.fhir.org/ig/HL7/genomics-reporting/index.html)), rather than a local model.
- **Its FHIR profiles**, which give a clear, published model to implement against.
- **A whole system approach**, with GOMS for orders and the Unified Genomic Record for the shared record, rather than a single interface.

Much of this modelling is not specific to genomics. For example, binding `ServiceRequest.requester` to `PractitionerRole` (who requested the test, and for which organisation) applies to every diagnostic order. We have found it useful elsewhere, and have backported it to HL7 v2 as mandatory `ORC-12` (ordering provider) and `ORC-21` (ordering facility).

The main difference is **workflow**. For NW Genomics, and the NHS Trusts we work with, the closed loop and its identifiers matter most. This is why we ask for the additions in [section 1](#1-workflow-modelling): the spell number, Order Placer Number, Order Group Number and MRN.

We do not see either the NHS England Genomics FHIR profiles or the NW Genomics additions as specific to genomics. Many of the constraints are diagnostic wide, and are often already in place in NHS Trust HL7 v2. This is less visible in the NHS England Genomics work, which naturally proceeds use case by use case. As a regional service working across the pathway, we tend to see more of how the same constraints apply in pathology and imaging.

#### A natural division of standards work

From a data and interaction standards perspective, framing this work as "genomics" may limit it. In practice, a division of roles is emerging for diagnostics as a whole:

| | Focus | Similar to |
|---|---|---|
| **NHS England Genomics** | Data models and FHIR profiles: what an order, a report and a result contain. It provides assurance for NW Genomics' discrete results, orders and Genomic Report document (the document probably used in UGR Phase 2) | HL7 - an "HL7 England" for diagnostics |
| **NW Genomics** | Workflow and interactions: how orders and reports move between organisations, in HL7 v2 and FHIR, and the pathway identifiers that close the loop. It looks after workflow in the region, adapting IHE LTW for regional use and exploring how some of these interactions could be altered to use FHIR (and NHS England services such as GOMS and UGR) | IHE - an "IHE England" for diagnostics |

The two roles already work together. NHS England Genomics assures the content: the discrete results, the orders and the Genomic Report document that NW Genomics produces. NW Genomics, as the regional service, has naturally taken on the workflow: adapting IHE LTW for regional use, and exploring how some of these interactions could be altered to use FHIR (and NHS England services such as GOMS and UGR), in the same way an IHE national deployment committee adapts international profiles.

This mirrors how standards are organised internationally: HL7 defines the data, and IHE profiles how it is used in real workflows. It is natural behaviour in standards work, and we think it is a **good pattern for the NHS in England**. Rather than trying to keep each standard specific to one service or one interaction, we suggest it is accepted and built on: recognising the outputs as diagnostic wide, involving pathology and imaging, and giving the work a recognised home (for example through HL7 UK and IHE UK, see the [Question for NHS England](#question-for-nhs-england)).

### 3.5 National data models and EU standards

Two models are commonly presented to NHS organisations as the national models to follow:

- **[UK Core](https://simplifier.net/hl7fhirukcorer4)** - the national FHIR R4 base profiles. NHS England diagnostic services build on it. We understand that its diagnostic profiles are still considered draft, rather than an agreed standard.
- **The [NHS FDP Canonical Data Model](https://cdm.solutionexchange.federateddataplatform.nhs.uk/)** - described as a canonical data model, it serves as a **data dictionary for the Federated Data Platform**: it was designed to describe the data held in FDP, not how orders and reports are exchanged between organisations (see [FDP Canonical Data Model](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/FDPCanonicalDataModel.md)).

Whatever their formal status, Trusts and suppliers will interpret both as **the NHS England standards**. Neither was designed to provide the data modelling needed for an enterprise diagnostic service across the English NHS: the closed loop workflow and pathway identifiers ([section 1](#1-workflow-modelling)), the workflow data carried by orders, sub orders and results ([2.8](#28-interactions-and-workflow-data-models)), or detailed diagnostic content.

In several areas the HL7 Europe standards developed for the European Health Data Space (EHDS), the [EU Laboratory Report](https://hl7.eu/fhir/laboratory/) and the [EU Imaging Report](https://hl7.eu/fhir/imaging/1.0.0-ballot/en/), may form a **better core to build on**:

- **More detailed diagnostic content.** For example, specimen type and observations are modelled in more detail than in UK Core ([1.7](#17-common-diagnostic-coding)).
- **More value for suppliers.** A model that is portable across Europe is one suppliers can reuse in other markets, so they may be more willing to adopt it than an England-only model. This supports moving the cost of standards from NHS Trusts to suppliers ([2.3](#23-the-cost-falls-on-nhs-trusts-not-suppliers)).
- **Open standards.** The EHDS regulation does not apply in the UK, but the HL7 Europe implementation guides are open HL7 standards that anyone can build on.

This is already happening, but is not yet stated nationally. We believe both NHS England Pathology and NHS England Genomics are following the EU standards, and NW Genomics' models are based on the EU FHIR standards, tested against UK Core for conformance.

<div class="alert alert-info" role="alert">
<b>In effect, for diagnostic data standards, the NHS in England is already "rejoining the EU".</b> National and regional diagnostic services are building on the HL7 Europe models, while UK Core and the FDP Canonical Data Model are presented as the national standards. We suggest this is made explicit: national diagnostic models build on the EU Laboratory and Imaging Reports, with UK Core adding the England-specific constraints (NHS Number, ODS codes, the MRN and the pathway identifiers). This would tell Trusts and suppliers which model to implement, and avoid each service making the choice separately.
</div>

[Appendix D](#appendix-d-comparison-of-published-data-models) compares these models with the NW Genomics, DHCW and Interweave models, element by element.

> **Railway analogy:** [Chapter 1: The Channel Tunnel](01-DiagnosticRailNetwork.md#the-channel-tunnel)

## 4. Further areas

The areas below matter, but depend on sections 1 to 3. We suggest they are tackled once the workflow and interaction issues are agreed.

### 4.1 Health informatics

Health informatics (clinical informaticians, CCIOs and clinical safety officers) is particularly focused on the **clinical record**: what a clinician reads, signs off and relies on to make decisions. For a report, this means it must be:

- **Readable** by a person, exactly as the author intended, in any system.
- **Attested** - signed off by a named, responsible clinician.
- **Complete and fixed** - a single report that does not change once issued. Any change is a new, amended version.
- **Kept** in the patient's record.

Today these needs are usually met with a **PDF**. A PDF is readable and fixed, but the results inside it cannot be used by other systems: they cannot be searched, charted or used for decision support, the MDT or data analysis. FHIR Documents ([4.4](#44-clinical-documents)) are the way to meet both.

### 4.2 Diagnostic standards along the pathway

Each diagnostic area has its own NHS England content standard (what the report contains), separate from the interaction styles in [section 2](#2-interactions-and-services) (how it is exchanged):

- **Pathology and laboratory medicine** - [DAPB4101 Pathology and Laboratory Medicine Reporting](https://digital.nhs.uk/data-and-information/information-standards/governance/latest-activity/standards-and-collections/dapb4101-pathology-and-laboratory-medicine-reporting-information-standard) (SNOMED CT PaLM codes, units, report structure). See the [England PaLM Technical Framework](https://kevinmayfield.github.io/PathologyAndLaboratory/en/).
- **Cellular (cancer) pathology** - [COSD Pathology](https://www.ndrs.nhs.uk/data-collection/cosd/) (a subset of the RCPath cancer data sets), defined for registry submission only. See the [Cancer Pathology Report](https://kevinmayfield.github.io/CancerPathologyReport/en/index.html) proof of concept.
- **Genomics** - similar to pathology, but results are based on the [HL7 Genomics Reporting IG](https://build.fhir.org/ig/HL7/genomics-reporting/index.html) (variants, implications, genomic findings).
- **Imaging** - we are not aware of an NHS England content standard for imaging reports.

On a cancer pathway all of these probably come together. Internationally this is modelled by [mCODE (minimal Common Oncology Data Elements)](https://build.fhir.org/ig/HL7/fhir-mCODE-ig/), which draws pathology, genomics, imaging and staging into one cancer model. There is no NHS England equivalent; the nearest is COSD, which is downstream.

The table shows where each standard appears in the pipeline: **discrete** data used to run the workflow (FHIR Message or RESTful API), the **narrative** report the clinician reads and relies on (clinically assured FHIR Document, see [4.4](#44-clinical-documents)), and **downstream** analytics data stores.

| | Discrete - workflow<br/>(FHIR Message / RESTful) | Narrative - clinical report<br/>(clinically assured FHIR Document) | Downstream - analytics data store |
|---|---|---|---|
| **Pathology and laboratory medicine** | DAPB4101 content. HL7 v2 `ORU_R01` / FHIR Message within the Trust and between laboratories. The [Pathology FHIR API](https://simplifier.net/guide/pathology-fhir-implementation-guide?version=0.5.1) (to GP and PDM) is sent as a FHIR Document; narrative and attestation are not yet part of it ([2.6](#fhir-documents-need-narrative-and-attestation)) | **Possibly absent.** No clinically assured FHIR Document identified; the report the clinician relies on is the laboratory's own (often PDF or EPR display) | No national model identified |
| **Cellular (cancer) pathology** | **No national model.** Needed for genomic reflex testing and the MDT ([Cancer Pathology Report](https://kevinmayfield.github.io/CancerPathologyReport/en/index.html) proposed) | **No national model.** Usually a PDF or free text report | **COSD Pathology** - separate bulk process: results (possibly with the narrative) sent monthly to the cancer registry (NDRS) and/or an analytic repository |
| **Genomics** | HL7 Genomics Reporting. [GOMS](https://digital.nhs.uk/developer/api-catalogue/genomic-order-management-service-fhir) (FHIR Transaction and RESTful) with [MNS](https://digital.nhs.uk/developer/api-catalogue/multicast-notification-service/genomic-order-event) | PDF Genomic Report required today. FHIR Document proposed ([4.4](#44-clinical-documents)) | COSD (genomic items), via the Trust |
| **Imaging** | No national content standard. Local HL7 v2 and DICOM | No national content standard. [NIR](https://digital.nhs.uk/developer/api-catalogue/national-imaging-registry-api) shares the report (IHE XCA, FHIR planned) | Diagnostic Imaging Dataset (DID) - activity, not results |
| **Cancer pathway** | [mCODE](https://build.fhir.org/ig/HL7/fhir-mCODE-ig/) (international) - no NHS England equivalent | MDT outcome - no national model | **COSD** - all of the above, after the event |

Three patterns stand out:

- National models mostly sit at the **ends** of the pipeline (DAPB4101 at the report, COSD at the registry). The discrete, upstream data that runs the pathway, such as the pathology findings a genomic test needs, is usually left to Trusts ([4.3](#43-semantic-modelling)).
- The **narrative** column is where a shared national model would add most value. No area yet has a national, clinically assured report: pathology's FHIR Document does not yet carry narrative and attestation, genomics still requires a PDF, and cellular pathology and imaging have no national model ([4.4](#44-clinical-documents)).
- Each area uses a **different base model** (DAPB4101, COSD, HL7 Genomics Reporting, none for imaging). mCODE shows they can be aligned on one cancer pathway.

#### Cellular pathology: the consumer is defined, the producer has no owner

We have not found an NHS interoperability standard for **cancer pathology** in clinical
pathways. In particular, nothing nationally states what a **Cancer Pathology Report**
sent to other care providers should contain. This shows clearly in [Pathology to Genomics
Reflex Testing](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/PathologyToGenomicsReflex.md#data-contract-the-consumer-is-defined-the-producer-has-no-owner),
where pathology sends a tumour sample, with its findings, on to genomics.

In [data contract](https://en.wikipedia.org/wiki/Data_contract) terms, only one side of
that exchange has an NHS owner:

| Side | Who | NHS owner and standard |
|---|---|---|
| **Data consumer** | Genomics | **Defined.** NHS England Genomics has set out what genomics wants in the Genomics Master Dataset (MDS) - for example the specimen and tumour details in its Primary sample data group - with the FHIR Genomics Implementation Guide. Regionally, NW Genomics publishes a FHIR IG and an HL7 v2 guide |
| **Data producer** | Cellular pathology | **None found.** The nearest is COSD Pathology v5 Core, which is a **downstream** standard for the cancer registry, not for clinical pathways. The RCPath cancer datasets say what a pathologist reports, but have no published codes and no interface |
{:.grid}

Genomics should not define the structure of pathology content, although for practical
reasons it may have to elaborate on it until the producer side has an owner. We suggest
the owner is NHS England and/or the NHS pathology networks serving each ICB. Ideally they
would publish a FHIR Implementation Guide for cancer pathology, as NHS England Genomics
and NW Genomics have done for genomics, with an HL7 v2 guide for implementation, as NW
Genomics has done.

Adopting the [NW Genomics HL7 v2](https://nw-gmsa.github.io/en/hl7v2.html) guide is also
an option, as most of a pathology HL7 v2 standard would be the same. In particular, that
guide qualifies each local identifier with the **ODS code** of the organisation that
assigned it: order numbers (`ORC-2` / `ORC-3`, e.g. `1601737^R0A`), the Placer Group
Number (`ORC-4`), the MRN (`PID-3`, e.g. `633^^^R0A^MR`) and the Ordering Facility
(`ORC-21`). Local numbers are only unique within the organisation that assigned them;
with the ODS code they are unique across organisations, which allows HL7 v2 to be used
at a regional/ICB level within the English NHS, not only inside one Trust ([1.2](#12-pathway-identifiers)).

> **Railway analogy:** [Chapter 1: From a genomic network to a diagnostic network](01-DiagnosticRailNetwork.md#from-a-genomic-network-to-a-diagnostic-network)

### 4.3 Semantic modelling

The pathway identifiers in [section 1](#1-workflow-modelling) also need to be well defined, so that any receiver knows what they are and who issued them. The MRN is an example.

The MRN is not yet fully defined in UK Core. UK Core defines the NHS Number in detail, but an MRN is just another patient identifier. Nothing says what type of identifier it is, or which organisation issued it. MRN values are only unique within the issuing Trust, so a value on its own is ambiguous: `633` at one Trust is a different patient from `633` at another. This is part of the reluctance to use the MRN.

NHS England Genomics and NW Genomics use a much stronger definition ([Medical Record Number](https://nw-gmsa.github.io/en/StructureDefinition-MedicalRecordNumber.html)). It includes the identifier **type** (`MR`) and the **assigner** (the issuing Trust's ODS code). With both, the MRN is as unambiguous as an NHS Number, and any receiver can tell which Trust to go back to.

<details>
<summary><strong>Technical detail - Medical Record Number</strong></summary>

| Part | HL7 v2 (CX) | HL7 FHIR | Value |
|------|-------------|----------|-------|
| Number | `CX.1` | `value` | The Trust's local patient identifier, e.g. `633` |
| Type | `CX.5` | `type.coding` | `MR` (fixed), from `http://terminology.hl7.org/CodeSystem/v2-0203` |
| Assigner | `CX.4` | `assigner.identifier` | The issuing Trust's ODS code, e.g. `R0A`, system `https://fhir.nhs.uk/Id/ods-organization-code` |
| System | - | `system` | Optional local URI or OID from the Trust's PAS/EPR |

HL7 v2: `633^^^R0A^MR`

```json
{
  "type": {
    "coding": [
      {
        "system": "http://terminology.hl7.org/CodeSystem/v2-0203",
        "code": "MR"
      }
    ]
  },
  "value": "633",
  "assigner": {
    "identifier": {
      "system": "https://fhir.nhs.uk/Id/ods-organization-code",
      "value": "R0A"
    }
  }
}
```

</details>

The same applies to coding. Our experience with HL7 v2 ([3.3](#33-define-data-standards-in-fhir-backport-to-hl7-v2)) is that coding standards can be backported to existing systems, so semantic improvements do not have to wait for FHIR.

#### Semantic standards are often not implemented in interoperability standards

We have noticed that national semantic standards (what the data means) are often not carried through into the interoperability standards (how the data is exchanged between systems). There are exceptions: Transfer of Care and Genomics both build their semantic standards into their interoperability standards.

Cancer pathology is an example of the gap. Cancer pathology is only modelled nationally in the **Cancer Outcomes and Services Data set (COSD)**. COSD defines what pathology laboratories report to the cancer registry, after the event. It has not been modelled for use in **upstream systems**: the laboratory, the EPR and the interfaces between them, where the pathology report is created and used on the pathway. This matters for genomics, because the genomic test needs the pathology findings (see [Pathology to Genomics Reflex Testing](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/PathologyToGenomicsReflex.md)).

```mermaid
flowchart LR
    subgraph UP["Upstream - the clinical pathway (event by event)"]
        direction LR
        LIMS["Genomic<br/>laboratory system"]
        RES["Discrete results<br/>pathology findings<br/>no national model"]
        AUTH(["Genomic Clinical Scientist reviews<br/>and authorises the report<br/>(clinical attestation)"])
        RPT["Structured narrative report<br/>(clinically assured FHIR Document)<br/>no national model"]
        EPR["Trust EPR<br/>and MDT"]
        GEN["Genomics<br/>(reflex test)"]

        LIMS --> RES
        RES --> AUTH
        AUTH -- "only once assured" --> RPT
        RPT -- "exchanged" --> EPR
        RPT -- "authorised findings<br/>(FHIR Message / RESTful)" --> GEN
    end

    subgraph DOWN["Downstream - a separate process (bulk, after the event)"]
        direction LR
        BULK["Bulk extract<br/>results, possibly<br/>with the narrative"]
        CODE(["Clinical coders<br/>code the data<br/>(e.g. from the narrative)"])
        REG["Cancer registry (NDRS)<br/>COSD Pathology<br/>(national model)"]
        ANA["Analytic repository<br/>e.g. data warehouse,<br/>research environment"]

        BULK --> CODE
        CODE -- "COSD submission<br/>(monthly)" --> REG
        CODE -.-> ANA
    end

    RPT -- "authorised results" --> BULK
    RPT -.->|"narrative"| BULK

    classDef gap fill:#FAEEDA,stroke:#854F0B,color:#633806
    classDef national fill:#E1F5EE,stroke:#0F6E56,color:#085041
    classDef assure fill:#E6F1FB,stroke:#185FA5,color:#0C447C,stroke-width:3px
    class RES,RPT gap
    class AUTH assure
    class CODE gap
    class REG national
```

The upstream pipeline runs for each patient as the report is issued. The discrete results feed the structured narrative report, but **a clinician (the reporting pathologist) reviews and authorises the report before anything is exchanged**. Only the assured report, and the authorised findings in it, go to the EPR, the MDT and the genomics laboratory. This is the clinical attestation that a FHIR Document records in `Composition.attester` ([4.4](#44-clinical-documents)). The downstream pipeline is a separate process: results, possibly with the narrative, are sent in bulk to the cancer registry and/or an analytic repository. Only the downstream end, COSD, has a national model.

In the bulk extract we often find **clinical coders coding the data**, for example reading the narrative report to find the stage or grade. This coding happens after the event, and only the registry or analytic repository benefits from it. If the coding was moved **upstream**, into the structured report at the point the pathologist authorises it, every recipient would benefit: the EPR, the MDT, the genomics laboratory, and the registry, which would then receive data that is already coded. It would also be coded once, by the person who wrote the report, rather than interpreted later by someone else.

The result is that each NHS Trust, or regional service, has to work out how the COSD definitions apply to its own pathology reports and interfaces. NW Genomics has done this for its own use, with a proposed logical model [Pathology Report](https://github.com/nw-gmsa/CancerPathologyReport) based only on COSD Pathology. This is potentially another area where work is left to NHS Trusts.

The genomics side of the reflex loop is the reverse: the genomic report goes back to pathology, as well as to the EPR and national services. Genomics does have a national model for its results (HL7 Genomics Reporting), but the report still has to leave by several routes. See [2.2](#example-one-genomic-report-several-routes).

### 4.4 Clinical documents

**FHIR Documents** are designed to meet the same health informatics needs as a PDF ([4.1](#41-health-informatics)), and also carry the results as structured data. A FHIR Document is a `Bundle` of type `document`, which starts with a `Composition`:

```mermaid
flowchart TB
    DOC["FHIR Document<br/>(Bundle, type document)<br/>fixed once issued"]
    COMP["Composition<br/>title, author, date,<br/>attester (signing clinician)"]
    NARR["Human readable narrative<br/>what the clinician reads"]
    DATA["Structured data<br/>DiagnosticReport, Observations,<br/>Specimen, genomic variants"]
    PDFA["Optional PDF copy"]

    DOC --> COMP
    COMP --> NARR
    COMP --> DATA
    DOC -.-> PDFA
```

| Health informatics need | PDF | FHIR Document | FHIR Message or API data |
|-------------------------|-----|---------------|--------------------------|
| Human readable, as the author intended | Yes | Yes - narrative | No - each system displays the data its own way |
| Clinically attested | Yes - signed report | Yes - `Composition.attester` | No |
| Complete and fixed once issued | Yes | Yes | No - data can be updated in place |
| Results usable by other systems | No | Yes | Yes |
| Filed in the patient record as the report | Yes | Yes | Not on its own |

We see FHIR Documents, following the rules for FHIR Documents (human readable narrative, clinical attestation), as the replacement for PDF Genomic Reports. A FHIR "document" that leaves out the narrative or the attestation is, in effect, still a message, and does not meet the health informatics needs above.

#### A consistent layout: section headings

Sections can look like a technical HL7 requirement, but one of the core aims of a FHIR Document is to **present information to a clinician in a consistent way**, so that a busy practitioner can find and take in the clinical information quickly. This applies whatever the format: in a PDF it is seen as paragraph headings, in HL7 CDA and FHIR Documents as **sections** (`Composition.section`), and in PRSB terminology as **section headings**, as implemented in NHS England Transfer of Care.

Each section has a title, a code, a human readable narrative, and the structured data behind it. A viewer shows the narratives in order, top to bottom, like the pages of a printed report. Section titles can follow the laboratory's own headings, but the codes and the order stay the same, so the reader always knows where to look.

How the content within each section is presented (dates, patient identification, wording of negated and family history statements, results tables, truncation and abbreviations) is covered separately in [Clinical Document Display Guidance](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/ClinicalDocumentDisplayGuidance.md), drawn from the archived NHS Common User Interface (CUI) guidance.

Diagnostic reports follow a broadly standard layout. The table shows it for our two proposed reports, the [Cancer Pathology Report](https://kevinmayfield.github.io/CancerPathologyReport/en/PathologyReport.html) and the [Genomic Test Report](https://nw-gmsa.github.io/en/StructureDefinition-Composition-GenomicReport.html#what-the-reader-sees-inferred-layout) (both proposals, not agreed layouts), and for the HL7 Europe [Imaging Report](https://hl7.eu/fhir/imaging/1.0.0-ballot/en/imaging-report.html) (ballot).

| Part of the report | What the reader is looking for | Cancer pathology report | Genomic test report | Imaging report (HL7 Europe) |
|--------------------|--------------------------------|-------------------------|---------------------|-----------------------------|
| **Header** | Which patient, who asked, who reported, who authorised it, and when | Title, patient, report number, requester, reporting pathologist, laboratory, dates | Title, patient, laboratory number, requester, reporting laboratory, authorising clinical scientist, dates | Title, patient, report identifier, radiologist (author), legal authenticator and result validator, dates |
| **Why the test was done** | The clinical question | Clinical history | Referral | Order (indication), History |
| **What was tested** | The sample | Site of origin, gross description | Specimen | Imaging study |
| **The answer** | The headline result or diagnosis | Final diagnosis | Result summary | Impression |
| **The detail** | The full results behind the answer | Microscopic observation, synoptic report (tumour, lymph nodes, stage, biomarkers) | Results (variant table) | Findings (with key images), Comparison |
| **What it means** | Interpretation and what to do next | Final diagnosis, pathological stage | Interpretation, recommendations | Impression, Recommendation |
| **How it was done** | Method and its limitations | Gross and microscopic description | Methodology and limitations | Procedure (including radiation dose) |
| **Anything else** | Comments, and the original report | Annotations | Annotations, presented form (PDF) | Communication |

The same approach is used internationally. The HL7 Europe [Hospital Discharge Report](https://build.fhir.org/ig/hl7-eu/hdr/StructureDefinition-composition-obl-eu-hdr.html) and [Patient Summary](https://build.fhir.org/ig/hl7-eu/eps/en/StructureDefinition-composition-eu-eps.html) both define a fixed set of coded sections (for example alerts, problems, allergies, medications, results and plan of care), and require each section's narrative to contain enough detail to be clinically safe for a person to read on its own.

Section headings are also where a shared national model would add most value for diagnostics. When we mapped the Genomic Test Report to the NHS England clinical headings, there was no heading for the result itself, the most important part of the report. Agreeing section headings for diagnostic reports, with PRSB, would help every report format: PDF, CDA and FHIR Document.

#### Proposed layout: Genomic Test Report

Based on early ideas in NW Genomics, the [Genomic Test Report](https://nw-gmsa.github.io/en/StructureDefinition-Composition-GenomicReport.html#what-the-reader-sees-inferred-layout) is proposed as a FHIR Document (LOINC `51969-4` Genetic analysis report) with the layout below. The section codes are candidates and have not been agreed.

```text
+--------------------------------------------------------------------+
| GENOMIC TEST REPORT                         Reporting laboratory   |
| Patient: name, NHS Number, date of birth    Laboratory number      |
| Requested by: clinician, organisation       Reported: date         |
| Authorised by: clinical scientist           Status: final          |
+--------------------------------------------------------------------+
| Referral                 reason for testing, clinical question     |
| Specimen                 sample type, collected / received dates   |
| Result summary           the headline result                       |
| Results                  variant table                             |
| Interpretation           what the result means for the patient     |
| Recommendations          next steps, e.g. cascade testing          |
| Methodology and limits   test, panel, analysis, limitations        |
| Annotations              additional comments                       |
| Presented form           PDF copy of the report                    |
+--------------------------------------------------------------------+
```

| # | Section | Code (candidate) | What the reader sees | Structured data behind it |
|---|---------|------------------|----------------------|---------------------------|
| - | **Header** | - | Patient, requester, reporting laboratory, authorising clinical scientist, laboratory number, dates, status | `Composition` (subject, author, attester, custodian), `ServiceRequest` |
| 1 | **Referral** | LOINC `42349-1` | Why the test was requested | `ServiceRequest`, `Condition` |
| 2 | **Specimen** | SNOMED CT `123038009` | What was tested | `Specimen` |
| 3 | **Result summary** | LOINC `51968-6` | The headline result | `DiagnosticReport` |
| 4 | **Results** | LOINC `69548-6` | The variants found, as a table | Variant `Observation`s, genomic study analysis, molecular consequence |
| 5 | **Interpretation** | Local code | What the result means | Diagnostic and therapeutic implication `Observation`s |
| 6 | **Recommendations** | LOINC `62385-0` | What should happen next | `Task` |
| 7 | **Methodology and limitations** | Local code | How the test was done, and what it cannot detect | Genomic study, panel and analysis |
| 8 | **Annotations** | LOINC `48767-8` | Additional comments | Narrative only |
| 9 | **Presented form** | LOINC `77599-9` | The PDF copy of the report | `DocumentReference`, `Binary` |

Points from the early work:

- **The header carries the attestation.** The authorising Genomic Clinical Scientist is the `Composition.attester`, which is what makes this a clinical report rather than a message ([2.6](#fhir-documents-need-narrative-and-attestation)).
- **The PDF stays, inside the document.** The presented form section carries the existing PDF, so the FHIR Document can replace the PDF report without losing it.
- **The results come from discrete data already held.** The variants and implications are the same discrete results held in the NW Genomics FHIR Repository, and added to the document when it is built for UGR ([2.7](#27-case-study-nw-genomics-canonical-model), [ctDNA UGR](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/ctDNAUGR.md), [UGR Delivery](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/UGRDelivery.md)).
- **Open questions.** Whether the result summary should come first, straight after the header, so the headline result is the first thing read. Local codes for interpretation and methodology, where no LOINC code has been found. And, as above, the result has no matching NHS England clinical heading.

#### Imaging report layout

There is no NHS England layout for imaging reports ([4.2](#42-diagnostic-standards-along-the-pathway)). The HL7 Europe [Imaging Report](https://hl7.eu/fhir/imaging/1.0.0-ballot/en/imaging-report.html) (ballot) is a FHIR Document that contains both a `Composition` and a `DiagnosticReport`, with sections that follow the IHE Imaging Diagnostic Report (IHE IDR) structure. The text of each section must contain a readable version of everything listed in it.

| # | Section | LOINC | What the reader sees | Structured data behind it |
|---|---------|-------|----------------------|---------------------------|
| - | **Header** | `85430-7` | Patient, report identifier, radiologist, legal authenticator and result validator, custodian, dates, status | `Composition`, `DiagnosticReport` |
| 1 | **Imaging study** (required) | `18726-0` | The study or studies the report covers | `ImagingStudy` |
| 2 | **Order** (required) | `55115-0` | What was requested and why: referrer, indication, accession number | `ServiceRequest` |
| 3 | **History** (required) | `11329-0` | Clinical information relevant to the imaging, e.g. implants, pregnancy | `Observation`, `Condition`, `Device`, medication |
| 4 | **Procedure** (required) | `55111-9` | How the imaging was performed, including radiation dose and adverse events | `Procedure`, `AdverseEvent` |
| 5 | **Comparison** | `18834-2` | Previous studies compared against | `ImagingStudy`, `ImagingSelection` |
| 6 | **Findings** | `59776-5` | What the radiologist saw, with key images | Finding `Observation`s, key images |
| 7 | **Impression** | `19005-8` | The radiologist's conclusion | Finding `Observation`s, `Condition` |
| 8 | **Recommendation** | `18783-1` | Suggested follow-up | `ServiceRequest`, `CarePlan` |
| 9 | **Communication** | `73568-8` | Who was told about urgent findings, and when | `Communication` |

The imaging report follows the same pattern as the pathology and genomic reports: a header with attestation, why the test was done, what was examined, the findings, and the conclusion. The main difference is what was examined: an imaging study rather than a specimen. This is the same difference in data model seen in the HL7 v2 orders and reports ([3.1](#same-interactions-different-data-model)).

Current guidance requires Genomic Reports to be issued as PDF. Changing this rule to allow FHIR Documents may require central support from NHS England Genomics.

### 4.5 Terminology services

Terminology follows a similar pattern to reports ([4.4](#44-clinical-documents)): the key definitions exist in several formats, but not always in a computable one. For interoperability, a code list needs a **computable definition**, such as a FHIR `CodeSystem` or `ValueSet`, ideally available from a terminology server, so that systems can look up, validate and expand codes in the same way.

| Code list | Used for | Computable definition |
|---|---|---|
| National Genomic Test Directory | Genomic test orders and reports (procedure code, [1.7](#17-common-diagnostic-coding)) | Published by NHS England as documents. A FHIR `CodeSystem` is defined regionally by NW Genomics: [Genomic Test Code](https://nw-gmsa.github.io/en/CodeSystem-GenomicTestCode.html) |
| NICIP | Imaging procedures | A FHIR `CodeSystem` is defined regionally by Interweave: [Interweave NICIP](https://fhir.interweavedigital.com/R4/CodeSystem-Interweave-NICIP.html). NW Genomics' Enterprise Imaging proof of concept already uses it |
| PaLM (Pathology and Laboratory Medicine) | Laboratory tests and reports | SNOMED CT, as the Laboratory Report Codes value set, which may be available on a terminology server |

The National Genomic Test Directory is also changing. NW Genomics has added a FHIR `CodeSystem` for its replacement, the digital test directory codes ([Digital Genomic Test Services](https://nw-gmsa.github.io/en/CodeSystem-DigitalGenomicTestServices.html)), which replace the legacy R and M codes with test package (TP) and test (GT) codes. A change like this needs a **ConceptMap** from the old codes to the new, so that systems can move over without losing the meaning of existing orders and reports. NW Genomics has drafted maps for the M codes ([test codes](https://nw-gmsa.github.io/en/ConceptMap-GenomicTestCodeToDigitalGenomicTestServices.html) and [clinical indications](https://nw-gmsa.github.io/en/ConceptMap-GenomicClinicalIndicationToDigitalGenomicTestServices.html)), but a national map would give every Trust and laboratory the same transition.

These definitions would ideally be in **national FHIR guides and terminology servers**, such as the [NHS England Terminology Server](https://digital.nhs.uk/services/terminology-server), not in regional HL7 guides. When a region defines a code system, it gives it a regional identifier (URL). Other regions and suppliers then either depend on that regional definition, as the NW Genomics imaging proof of concept does for NICIP, or define their own, so the same codes end up with different identifiers.

NW Genomics and Interweave publish their code systems openly, so they can be reused across the English NHS. This is useful in the meantime, but not ideal: national code lists then depend on regional organisations continuing to maintain them, and users have no national source to check them against. For NW Genomics, this is outside its funded remit ([Funding](#a-clinical-informatics-view)).

Some genomic code lists will also need **mapping to SNOMED CT UK edition** for use outside genomics. The [Genomic Clinical Indication Codes](https://nw-gmsa.github.io/en/ValueSet-GenomicClinicalIndicationCodes.html) are genomics specific, but describe conditions or problems, which EPR systems generally record in SNOMED CT. The same is true of the [HPO phenotype terms](https://nw-gmsa.github.io/en/ValueSet-GMSWGSGuideHPOTermsVS.html) used for whole genome sequencing orders: in EPR systems, the patient's phenotype is generally recorded as SNOMED CT terms. NW Genomics has a draft [HPO to SNOMED CT map](https://nw-gmsa.github.io/en/ConceptMap-GMSWGSGuideHPOTermsToSCT.html), but these maps are national in scope.

NHS Trusts and ICBs are also likely to meet **other code systems**, such as LOINC (used by the EU Laboratory Report and by international suppliers, [3.5](#35-national-data-models-and-eu-standards)) or SNOMED CT's LOINC content. These need **ConceptMaps**, for example from LOINC to the SNOMED CT UK edition used by PaLM. Defining these maps needs terminology skills that NHS Trust integration teams may not have in house ([Skills and language](#skills-and-language)). Trusts are, however, capable of using maps that are **defined and supported centrally**, for example by calling a terminology server to translate a code, in the same way the national code systems would be used.

### 4.6 Sharing reports as documents

As well as being sent back to the Order Placer as messages, diagnostic reports are increasingly **shared as documents**, so that they can be found and read by other care settings:

- **IHE XDS / XCA**, used by regional shared care records and the [National Imaging Registry](https://digital.nhs.uk/developer/api-catalogue/national-imaging-registry-api).
- **IHE MHD / MHDS**, the FHIR equivalents of XDS and of a complete document sharing system.
- The **National Record Locator (NRL)**, used for UGR Phase 1 narrative reports ([2.2](#22-what-each-national-service-covers)).

IHE XDS / XCA may also be the method NW Genomics uses to share genomic reports with **local ICB radiology diagnostic services**, which already connect to XDS / XCA for imaging. A radiology service is not the Order Placer for a genomic test, but it needs to find the genomic report for the same patient and period of care (for example for the cancer MDT), so it relies on the same identifiers below, particularly the Hospital Provider Spell Number.

The options are described in [Document Sharing (XDS, XCA, MHD and MHDS)](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/DocumentSharingXDSXCAMHD.md), and the metadata NW Genomics uses is defined in the [NW Genomics DocumentReference](https://nw-gmsa.github.io/en/StructureDefinition-DocumentReference.html) profile, which maps XDS DocumentEntry, MHD `DocumentReference` and HL7 v2 (`TXA`, `OBX` type `ED`).

#### Finding the report for the order

The Order Placer is one of the main users of shared documents. A clinician in the EPR wants the report **for this order, or this period of care**, not every document held for the patient. The Order Placer therefore needs to search for its reports using the same pathway identifiers as the closed loop ([1.2](#12-pathway-identifiers)):

| Search by | Why | IHE XDS / XCA | IHE MHD (ITI-67) | NRL (consumer API) |
|---|---|---|---|---|
| **Hospital Provider Spell Number** | All reports for the period of care, e.g. for the MDT ([1.3](#13-hospital-provider-spell-number)) | `referenceIdList`, type `urn:ihe:iti:xds:2015:encounterId` | `related` (Reference ID Option) | Not searchable |
| **Order Placer Number** | The report for this order ([1.4](#14-order-placer-number)) | `referenceIdList`, type `urn:ihe:iti:xds:2013:order` | `related` (Reference ID Option) | Not searchable |
| **Order Group Number** | All reports for a group of orders, e.g. one genomic referral ([1.6](#16-order-group-number)) | No specific type. `urn:ihe:iti:xds:2013:referral` may fit where the group number is a referral number | `related` (Reference ID Option) | Not searchable |
| **Report Identifier** | A specific report, or its later versions | `referenceIdList` (no specific type). `uniqueId` identifies the document, not the report | `related` (Reference ID Option) | Not searchable |
| **MRN** (with assigning Trust) | Patients without a (correct) NHS Number ([1.5](#15-local-patient-identifier-mrn)) | `sourcePatientId` is held, but is not a query parameter | Not a search parameter | Not searchable |
| **NHS Number** | All documents for the patient | `patientId` (in England, generally the NHS Number) | `patient.identifier` | `subject:identifier` (required) |

In XDS, the pathway identifiers are searched with the **FindDocumentsByReferenceId** stored query ([ITI-18](https://profiles.ihe.net/ITI/TF/Volume2/ITI-18.html)), and in MHD with the `related` parameter of [ITI-67](https://profiles.ihe.net/ITI/MHD/ITI-67.html), which needs the Reference ID Option. Both are only useful if the Document Source **populates `referenceIdList`** when it publishes the report.

The same principle applies here as elsewhere on this page. MHD ports XDS to FHIR, and the HL7 v2 identifier modelling ports to XDS in a similar way: the NHS Number and MRN in `PID-3` become `patientId` and `sourcePatientId`, the spell number in `PV1-19` becomes an `encounterId`, and the order numbers in `ORC-2` / `ORC-4` become `referenceIdList` entries ([NW Genomics DocumentReference](https://nw-gmsa.github.io/en/StructureDefinition-DocumentReference.html) shows this mapping). We believe XDS suppliers have already done this when publishing documents from HL7 v2 feeds (`MDM_T02`, `ORU_R01`). So the identifiers the Order Placer needs are usually already available to the Document Source. What is missing is agreement that they are published with each report, and that national services can search on them.

The [NRL consumer API](https://digital.nhs.uk/developer/api-catalogue/national-record-locator-fhir/v3/consumer) (v3, in development) searches for pointers "restricted to a single Patient at a time", by NHS Number, with optional filters for custodian, document type and category. An Order Placer using NRL therefore has to retrieve every pointer for the patient and work out which one belongs to its order, which is the same manual matching described in [1.4](#14-order-placer-number). A patient without an NHS Number cannot be searched for at all.

```mermaid
sequenceDiagram
    participant EPR as Order Placer<br/>(EPR / Order Comms)
    participant REG as Document registry<br/>(XDS, MHD or NRL)

    Note over EPR,REG: What the Order Placer needs
    EPR ->> REG: Find documents for Order Placer Number<br/>or Hospital Provider Spell Number
    REG -->> EPR: The report for this order or period of care

    Note over EPR,REG: Search by NHS Number only (NRL today)
    EPR ->> REG: Find documents for NHS Number
    REG -->> EPR: Every document for the patient
    EPR ->> EPR: Match each document to the order<br/>(by hand, or by opening each one)
```

#### What the NW Genomics profile does today

The [NW Genomics DocumentReference](https://nw-gmsa.github.io/en/StructureDefinition-DocumentReference.html) profile carries the pathway identifiers in the document metadata, so that a registry can search on them:

| Identifier | DocumentReference | IHE XDS |
|---|---|---|
| Hospital Provider Spell Number | `context.encounter` (identifier reference). Preferred for diagnostic reports; a Visit Number may be used for other types of document | `referenceIdList` `encounterId` |
| Order Placer Number | `context.related` (identifier reference) | `referenceIdList` `order` |
| Order Group Number | `context.related` (identifier reference) | `referenceIdList` |
| Report Identifier | `context.related`, a Reference to the `DiagnosticReport` with its identifier | `referenceIdList` |
| MRN | `context.sourcePatientInfo` | `sourcePatientId` |
| NHS Number | `subject` | `patientId` |

Only the Report Identifier is a reference to another resource, the `DiagnosticReport` the document presents. The others are identifier references, so the Document Source does not need to hold the order or the spell as FHIR resources to publish them.

<div class="alert alert-warning" role="alert">
<b>Issue:</b> national document services are designed to find documents <b>for a patient</b>, by NHS Number. The Order Placer needs to find the document <b>for an order</b> or <b>a period of care</b>, using the same identifiers as the closed loop. If these identifiers are not published with the document and searchable, the Trust has to match documents to orders itself, and patients without an NHS Number cannot be found.
</div>

> **Railway analogy:** [Chapter 1: Depots and yards: where the UGR fits](01-DiagnosticRailNetwork.md#depots-and-yards-where-the-ugr-fits)

## Recommendations

### The ask

| # | Recommendation | Area |
|---|----------------|------|
| R0 | Deliver national diagnostic services (pathology, genomics, imaging) **collectively**, on one shared diagnostic data model and a small set of shared interaction patterns, defined in FHIR and backported to HL7 v2. R1, R2, R4 and R6 are the parts of this ask | [2.7](#27-case-study-nw-genomics-canonical-model), [3](#3-towards-a-solution) |

### Tackle first

| # | Recommendation | Area |
|---|----------------|------|
| R1 | NHS England to model the diagnostic closed loop (order, accept or reject, cancel, report) once, nationally, based on IHE LTW and RAD, and use it as the common workflow for national diagnostic services | [1](#1-workflow-modelling), [3.1](#31-follow-the-workflow-trusts-already-use) |
| R2 | NHS England to own the pathway identifiers (Hospital Provider Spell Number, Order Placer Number, Order Group Number, MRN) in national core models, through a function that spans the individual technical services ([2.5](#no-cross-service-owner-of-the-pathway-model)), and require national services to carry them end to end, rather than leaving them to Trusts and regional services | [1.2](#12-pathway-identifiers), [1.8](#18-who-resolves-this-today) |
| R3 | National services to accept the MRN (with its assigning Trust) alongside, or instead of, NHS Number, so that patients without a (correct) NHS Number can be ordered for and reported on safely | [1.5](#15-local-patient-identifier-mrn) |
| R4 | Agree one approach for orders and one for reports across all NHS England diagnostic services, before further national services are built. Recognise messaging as the shared pattern for the closed loop, whichever FHIR mechanism carries it | [2](#2-interactions-and-services), [2.6](#26-choosing-an-interaction-pattern), [3.2](#32-one-approach-for-orders-one-for-reports) |
| R5 | Assess the cost to NHS Trusts of each new national service as part of its design. Move the work of supporting the common approaches, including HL7 v2 to FHIR and IHE XDS / XCA conversion, to suppliers through supplier assurance, rather than to each Trust's integration engine | [2.3](#23-the-cost-falls-on-nhs-trusts-not-suppliers) |
| R6 | Set a national minimum HL7 v2 version for suppliers: 2.5.1 (`OML_O21` with Specimen) now, with a route to 2.8 where order fulfilment (`Task`) is needed. Recognise standardised HL7 v2 + IHE LTW / RAD as a valid route alongside FHIR | [2.4](#24-hl7-v2-versions), [3.3](#33-define-data-standards-in-fhir-backport-to-hl7-v2) |

### Then

| # | Recommendation | Area |
|---|----------------|------|
| R7 | Involve health informatics (CCIOs, clinical informaticians, clinical safety officers) in the design of national report services | [4.1](#41-health-informatics) |
| R8 | UK Core to define the MRN with its type (`MR`) and assigner (ODS code), as NHS England Genomics and NW Genomics already do | [4.3](#43-semantic-modelling) |
| R9 | Carry national semantic standards into interoperability standards, as Transfer of Care and Genomics already do. For example, model cancer pathology (COSD) for use in upstream systems and interfaces, not only for registry reporting | [4.3](#43-semantic-modelling) |
| R10 | Allow FHIR Documents, with human readable narrative and clinical attestation, as an alternative to PDF Genomic Reports, and require national services sending reports as FHIR Documents to follow the FHIR Document rules | [4.4](#44-clinical-documents) |
| R11 | Agree standard section headings for diagnostic reports (pathology, genomics and imaging) with PRSB, including a heading for the result, so that reports have a consistent layout whether issued as PDF, HL7 CDA or FHIR Document | [4.4](#a-consistent-layout-section-headings) |
| R12 | Consider regional integration services, such as the NW Genomics integration engine and canonical model, as shared national integration adapters (a facade to national services): converting standardised HL7 v2 from Trusts to FHIR and to each national interaction pattern once, regionally, rather than in every Trust. Recognise and fund this role where it is taken on | [2.7](#nw-genomics-an-aggregator-internally-a-facade-externally), [2.7](#a-regional-pattern-that-could-scale) |
| R13 | Recognise the emerging standards roles as diagnostic wide, not genomics only: NHS England Genomics for data models, FHIR profiles and assurance (similar to HL7), and regional services such as NW Genomics for workflow and interactions, adapting IHE LTW and moving to FHIR with national services such as GOMS and UGR (similar to IHE). Involve pathology and imaging, and give the work a recognised home, for example through HL7 UK and IHE UK | [3.4](#a-natural-division-of-standards-work) |
| R14 | NHS England to state which base model national diagnostic services build on, and to clarify the status of UK Core for diagnostics and of the FDP Canonical Data Model (a data dictionary for FDP, not an exchange model). Consider the HL7 Europe Laboratory and Imaging Reports as the core for diagnostic models, with UK Core adding the England-specific constraints | [3.5](#35-national-data-models-and-eu-standards) |
| R15 | Publish computable definitions of the national diagnostic code lists (National Genomic Test Directory, NICIP, PaLM) as FHIR `CodeSystem` and `ValueSet` resources in national FHIR guides and the NHS England Terminology Server, rather than leaving them to regional guides. Provide centrally maintained ConceptMaps, such as LOINC to SNOMED CT UK edition, for NHS Trusts and ICBs to use | [4.5](#45-terminology-services) |
| R16 | Publish national diagnostic FHIR specifications with an equivalent HL7 v2 definition, or a defined HL7 v2 mapping (for example based on IHE LTW), for as long as Trust systems remain HL7 v2 based, so that each change made in FHIR can also be implemented by suppliers and Trusts in HL7 v2 | [2.3](#changes-have-to-be-made-in-hl7-v2-as-well-as-fhir) |
| R17 | National document services (NRL, National Imaging Registry) to let the Order Placer find a report by the pathway identifiers, not only by NHS Number: Hospital Provider Spell Number, Order Placer Number, Order Group Number, Report Identifier and MRN (with assigning Trust). Align this with IHE XDS `referenceIdList` and MHD `related`, and ask Document Sources to publish these identifiers with each report | [4.6](#46-sharing-reports-as-documents) |
| R18 | Give the **producer side** of cancer pathology an owner: NHS England and/or the NHS pathology networks serving each ICB to define what a Cancer Pathology Report and a pathology-initiated order contain for clinical pathways, as NHS England Genomics has done for the consumer side (the MDS). Publish it as a FHIR Implementation Guide with an HL7 v2 guide, or adopt the NW Genomics HL7 v2 guide and its ODS-qualified identifiers | [4.2](#cellular-pathology-the-consumer-is-defined-the-producer-has-no-owner) |

### Question for NHS England

<div class="alert alert-info" role="alert">
<b>Could existing groups such as HL7 UK, IHE UK and PRSB be used to resolve some of these problems?</b> Many of the issues on this page are not specific to one national service, or to NHS England alone. They are shared by NHS Trusts, suppliers and national services, and existing standards groups already bring these together.
</div>

| Group | Who they are | Problems they could help resolve |
|-------|--------------|----------------------------------|
| **HL7 UK** | The UK affiliate of HL7 International, the standards body behind HL7 v2 and FHIR | Consistent FHIR patterns for orders and reports ([2](#2-interactions-and-services), [2.6](#26-choosing-an-interaction-pattern)), the definition of pathway identifiers and the MRN ([1.2](#12-pathway-identifiers), [4.3](#43-semantic-modelling)), and HL7 v2 minimum versions ([2.4](#24-hl7-v2-versions)) |
| **IHE UK** | The UK national deployment committee of IHE, which adapts international workflow profiles (e.g. IHE LTW and RAD) for UK use | A national closed loop workflow for diagnostic services, based on IHE LTW and RAD ([1.1](#11-the-closed-loop), [3.1](#31-follow-the-workflow-trusts-already-use)) |
| **PRSB** | The Professional Record Standards Body, which develops clinical record standards with clinicians, patients and professional bodies | Health informatics needs and the content of clinical reports, such as genomic reports as FHIR Documents, and standard section headings for diagnostic reports ([4.1](#41-health-informatics), [4.4](#44-clinical-documents), R11) |

Using these groups would also share the work, and the cost, of resolving the modelling issues, rather than leaving it to each NHS Trust ([1.8](#18-who-resolves-this-today)).

How the three groups, with openEHR UK, could each own one link of a delivery chain is worked through for cancer in [Chapter 6: a standards delivery chain](06-Delivery.md#a-standards-delivery-chain-for-cancer-care).

### Supplier perspective

Feedback from a supplier of order communications, clinical decision support and RIS workflow products to the NHS supports this direction. In their view, one of the biggest barriers to innovation is not the technology but the cost and complexity of integrating where standards are interpreted and implemented differently across systems and organisations. A consistent national approach to diagnostic workflows, identifiers and messaging would reduce duplication, speed up deployments, create a more level playing field for new suppliers competing with established vendors, and reduce unnecessary integration costs ([R4](#tackle-first), [R5](#tackle-first), [R6](#tackle-first)).

> **Railway analogy:** [Chapter 1: Who forms the clearing house?](01-DiagnosticRailNetwork.md#who-forms-the-clearing-house)

## Appendices

### Appendix A: FHIR interaction and how the NHS Trust handles it

Supports [2.2 What each national service covers](#22-what-each-national-service-covers).

Analysis from [NHS England Diagnostic Order Services](https://kevinmayfield.github.io/PatientCareCoordination/en/NHSEnglandDiagnostics.html). Trust systems (EPR, laboratory and radiology systems) mostly use HL7 v2, so in most cases the Trust integration engine has to translate.

| Area | Step | National service | FHIR interaction | How the NHS Trust handles it |
|------|------|------------------|------------------|------------------------------|
| **Pathology** | Order a test | None | None - not FHIR | Local order comms. The EPR sends an HL7 v2 order (`OML_O21` / `ORM_O01`) to the laboratory system |
| | Send the report back | [Pathology FHIR API](https://simplifier.net/guide/pathology-fhir-implementation-guide?version=0.5.1) | FHIR Document - a document `Bundle` sent to the API | The integration engine translates the laboratory's HL7 v2 report (`ORU_R01`) into the FHIR Document, and records itself as the converting organisation. The local `ORU_R01` to the Trust's own EPR carries on as before. Orders are not in scope; error handling and acknowledgements to be confirmed |
| | Share the report (via API) | None found | None | Local only, e.g. a regional shared care record |
| | Accept, reject, cancel | None | None - not FHIR | Local only. HL7 v2 order acknowledgement (`ORL_O22`) and order control codes (`ORC-1`) |
| **Genomics** | Order a test | [GOMS](https://digital.nhs.uk/developer/api-catalogue/genomic-order-management-service-fhir) | FHIR Transaction - `POST` a transaction `Bundle` (ServiceRequest, Task, and RequestGroup for test packages) | The integration engine translates the EPR's HL7 v2 order (`OML_O21`) into the GOMS transaction. The Trust has to apply GOMS's own rules (e.g. the Genomic Test Directory) when it builds the order |
| | Send the report back | [GOMS](https://digital.nhs.uk/developer/api-catalogue/genomic-order-management-service-fhir) with [MNS genomic order event](https://digital.nhs.uk/developer/api-catalogue/multicast-notification-service/genomic-order-event) | Notify, then read - an MNS notification (no clinical content), then FHIR RESTful `GET` of the `DiagnosticReport` | The integration engine subscribes to MNS (MESH or AWS SQS), reads the report from GOMS, and translates it into HL7 v2 (`ORU_R01`) or a PDF (`MDM_T02`) for the EPR. It must match the report to the Trust's order (see [1.4](#14-order-placer-number)) |
| | Share the report (via API) | Unified Genomic Record (UGR) | FHIR RESTful search - `GET` (e.g. `DiagnosticReport?patient=` or `?based-on=`) | The EPR, or a clinical portal, searches the UGR and displays the results. Few EPRs can do this natively, so it often needs a separate viewer or integration engine work |
| | Accept, reject, cancel | [GOMS](https://digital.nhs.uk/developer/api-catalogue/genomic-order-management-service-fhir) with [MNS genomic order event](https://digital.nhs.uk/developer/api-catalogue/multicast-notification-service/genomic-order-event) | FHIR RESTful `Task` update (`status`, `businessStatus`), notify then read | The integration engine reads the `Task` from GOMS and translates the status into HL7 v2 (`ORL_O22` / `ORC-1`) for the EPR. Codes for reject and cancel still to be confirmed |
| **Radiology** | Order a test | None | None - not FHIR | Local order comms. The EPR sends an HL7 v2 order (`OMG_O19` / `ORM_O01`) to the radiology system (RIS) |
| | Send the report back | None | None - not FHIR | Local only. The RIS sends an HL7 v2 report (`ORU_R01`) to the EPR |
| | Share the report (via API) | [National Imaging Registry (NIR)](https://digital.nhs.uk/developer/api-catalogue/national-imaging-registry-api) | Not FHIR today - IHE XCA query and retrieve (SOAP). FHIR (IHE MHD: `DocumentReference` search, `Binary` read) planned | The Trust, or its imaging network, needs an IHE XCA gateway with mTLS and user assertion (XUA). This will need reworking when NIR moves to FHIR |
| | Accept, reject, cancel | None | None - not FHIR | Local only. HL7 v2 order status between the RIS and the EPR |

### Appendix B: Interaction patterns in detail

Supports [2.6 Choosing an interaction pattern](#26-choosing-an-interaction-pattern).

#### Messaging

```mermaid
sequenceDiagram
    participant EPR as Trust EPR<br/>(Order Placer)
    participant LAB as Laboratory / Radiology system<br/>(Order Filler)
    participant REPO as Filler Repository

    note over EPR,LAB: Message (HL7 v2 / FHIR)
    EPR ->> LAB: Send Laboratory Order
    LAB ->> REPO: Persist Order <br/>following own business requirements
    LAB -->> EPR: Order accepted / rejected
    LAB ->> REPO: Persist Report <br/>following own business requirements
    LAB ->> REPO: Read Laboratory Report
    LAB ->> EPR: Send Laboratory Report
```

#### Orchestrated - single FHIR server

One FHIR server, usually owned by the filler or a national service, holds the order, its status and the report. The placer writes the order directly into it (RESTful `POST` / `PUT`, or a transaction `Bundle`), following the server owner's rules. Each step (order requested, accepted, completed) is then picked up either by an **event notification**, which carries no clinical content, or by **searching** the server for new or changed resources.

```mermaid
sequenceDiagram
    participant EPR as Trust EPR<br/>(Order Placer)
    participant FHIR as FHIR Server<br/>(e.g. GOMS)
    participant LAB as Laboratory / Radiology system<br/>(Order Filler)

    EPR ->> FHIR: POST ServiceRequest, Task <br/>(or transaction Bundle) <br/>following server owner's business rules
    alt Event notification (e.g. MNS)
      FHIR ->> LAB: Notification Order Requested
    else Search (polling)
      LAB ->> FHIR: GET Task?status=requested
    end
    LAB ->> FHIR: Read ServiceRequest, Task
    LAB ->> FHIR: PUT Task (status accepted)
    FHIR -->> EPR: Notification Order Accepted (or EPR searches)
    LAB ->> FHIR: POST DiagnosticReport, Observations
    LAB ->> FHIR: PUT Task (status completed)
    FHIR -->> EPR: Notification Order Complete (or EPR searches)
    EPR ->> FHIR: GET DiagnosticReport?based-on=...
```

#### Orchestrated - placer and filler FHIR servers

In this variation the placer and the filler each have their own FHIR server, and **each writes only to its own**. The placer holds the order; the filler holds the order status and the report. Each side notifies the other, which reads what it needs. Business logic stays with the system that owns the data, as it does with messaging. This is close to messaging, with the payload fetched instead of sent.

```mermaid
sequenceDiagram
    participant PFHIR as Placer FHIR Server
    participant EPR as Trust EPR<br/>(Order Placer)
    participant LAB as Laboratory / Radiology system<br/>(Order Filler)
    participant FFHIR as Filler FHIR Server

    EPR ->> PFHIR: POST ServiceRequest <br/>following own business rules
    EPR ->> LAB: Notification Order Requested
    LAB ->> PFHIR: GET ServiceRequest
    LAB ->> FFHIR: POST Task (status accepted) <br/>following own business rules
    LAB ->> EPR: Notification Order Accepted
    EPR ->> FFHIR: GET Task
    LAB ->> FFHIR: POST DiagnosticReport, Observations
    LAB ->> FFHIR: PUT Task (status completed)
    LAB ->> EPR: Notification Order Complete
    EPR ->> FFHIR: GET DiagnosticReport?based-on=...
    opt Keep a local copy
      EPR ->> PFHIR: POST DiagnosticReport
    end
```

#### Documents

The order is sent using one of the other patterns. The report is clinically assured and stored in a document repository, and the Trust is notified and reads it.

```mermaid
sequenceDiagram
    participant EPR as Trust EPR<br/>(Order Placer)
    participant LAB as Laboratory / Radiology system<br/>(Order Filler)
    participant REPO as Filler Repository
    participant DOCS as Document Repository

    EPR ->> LAB: Send Laboratory Order (any other pattern)
    LAB ->> REPO: Persist Report <br/>following own business requirements
    LAB ->> LAB: Clinical assurance
    LAB ->> DOCS: Store Laboratory Report <br/>typically IHE XDS or NRL
    LAB ->> EPR: Event notification Order Complete
    EPR ->> DOCS: Read Laboratory Report
```

#### Single FHIR server: the sender does the recipient's work

With **messaging**, the sender sends what happened (e.g. "here is an order"). The recipient applies its own business logic and populates its own database according to its own requirements.

With a **single orchestrated FHIR server**, the sender writes directly into the recipient's database. In practice, this moves the work from the recipient to the sender: the sender has to populate the recipient's database following the recipient's business logic, for example in a transaction `Bundle` built to the server's rules.

```mermaid
flowchart LR
    subgraph MSG["Messaging"]
        direction LR
        S1["Sender<br/>(Trust)"] -- "Order message<br/>what happened" --> R1["Recipient"]
        R1 --> L1["Recipient's own<br/>business logic"]
        L1 --> D1[("Recipient's<br/>database")]
    end

    subgraph TXN["Orchestrated - single FHIR server"]
        direction LR
        S2["Sender<br/>(Trust)"] --> L2["Recipient's<br/>business logic,<br/>run by the sender"]
        L2 -- "POST / transaction<br/>write these records" --> D2[("Recipient's<br/>FHIR server")]
    end
```

The trade-off is scalability:

- **With messaging**, one order message can go to any recipient. Each recipient applies its own rules, and can change them without affecting senders.
- **With a single FHIR server**, every sender has to know, build and keep up with every recipient's rules. A change to the recipient's rules means a change in every sending Trust. This is the "learning the other service's rules" cost in [2.3](#23-the-cost-falls-on-nhs-trusts-not-suppliers).

The **placer and filler FHIR servers** variation avoids this: each system writes only to its own server, to its own rules, so senders are not tied to recipients' business logic.

#### FHIR Documents need narrative and attestation

A **FHIR Document** gets its value from being **human readable** and **clinically attested** ([4.4](#44-clinical-documents)). Where a FHIR Document is used without these, it gains neither benefit:

- It is **not a document**: without the narrative and attestation, it cannot be filed and read as the clinical report, so it does not replace the PDF.
- It is **not a scalable messaging payload**: sent to a single interface, it is in effect a point to point interface.

So where a report is exchanged as a FHIR Document, it should carry narrative and attestation. Where only the structured data is needed, a FHIR Message is the better fit.

```mermaid
flowchart LR
    subgraph DOC["FHIR Document - as intended"]
        direction TB
        D1["Readable narrative<br/>+ clinical attestation<br/>+ structured data"]
        D2["Can be shared, filed and read<br/>by any recipient, as is"]
        D1 --> D2
    end

    subgraph SEEN["Without narrative and attestation"]
        direction TB
        P1["Structured data only<br/>no narrative, no attestation"]
        P2["Sent to one interface<br/>point to point"]
        P1 --> P2
    end
```

### Appendix C: How organisations connect to the canonical model

Supports [2.7 Case study: NW Genomics canonical model](#27-case-study-nw-genomics-canonical-model).

Each organisation connects in a way that suits its own systems, but all of them meet the same canonical model at NW Genomics integration, whether they send orders, receive reports, or receive shared records. See [iGene Orders and Reports](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/RegionalOrdersAndReports.md), [Regional Shared Care Records](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/RegionalSharedCareRecords.md), [dWGS](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/dWGS.md) and [NE&Y Management Information](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/NEYManagementInformation.md) for the detail.

```mermaid
flowchart LR
    subgraph AH["Alder Hey and Liverpool Women's<br/>(genomics)"]
        direction LR
        EPR1["EPR<br/>data capture forms"]
        TIE1["Trust integration engine"]
        CAM["v2 to FHIR transform<br/>(NW canonical model)<br/>Apache Camel in Docker"]
        EPR1 --> TIE1
        TIE1 -- "HL7 v2 ORM_O01" --> CAM
    end

    subgraph MFT["Manchester Foundation Trust<br/>(genomics)"]
        direction LR
        EPR3["EPR"]
        TIE3["Trust integration engine<br/>existing HL7 v2 integration,<br/>changed to canonical NW HL7 v2"]
        EPR3 -- "HL7 v2" --> TIE3
    end

    subgraph CL["Clatterbridge<br/>(pathology, not genomics)"]
        direction LR
        EPR2["EPR<br/>data capture forms"]
        TIE2["Trust integration engine<br/>transforms to canonical<br/>NW HL7 v2"]
        EPR2 -- "HL7 v2" --> TIE2
    end

    ROX["NW Genomics<br/>integration"]

    subgraph NEY["North East and Yorkshire Genomics<br/>(no TIE)"]
        DE["NE&Y Data Engineering"]
        LEEDS["Leeds Genetics Laboratory<br/>(Leeds Teaching Hospitals)"]
    end

    subgraph PATHF["Future - pathology"]
        CM["Cheshire and Merseyside ICB<br/>pathology"]
        LSCP["Lancashire and South Cumbria<br/>pathology"]
    end

    subgraph SCR["Shared care records"]
        GMCR["Greater Manchester Care Record"]
        LSCR["Lancashire and South Cumbria<br/>Shared Care Record (future)"]
    end

    CAM -- "FHIR Message O21<br/>(canonical)" --> ROX
    TIE2 -- "canonical NW HL7 v2" --> ROX
    TIE3 -- "canonical NW HL7 v2" --> ROX
    ROX -- "HL7 v2 ORU_R01" --> TIE1
    TIE1 -- "ORU_R01" --> EPR1
    ROX -- "HL7 v2 ORU_R01" --> TIE2
    TIE2 -- "ORU_R01" --> EPR2
    ROX -- "HL7 v2 ORU_R01" --> TIE3
    TIE3 -- "ORU_R01" --> EPR3
    ROX -- "copies of FHIR Messages O21 and R01<br/>clinical data (e.g. PDF) removed<br/>via AWS SQS" --> DE
    LEEDS -. "dWGS LAB-35 sub-order<br/>CSV manifest (in progress)" .-> ROX
    CM -. "lab orders<br/>OML_O21 or FHIR" .-> ROX
    LSCP -. "lab orders<br/>OML_O21 or FHIR" .-> ROX
    ROX -- "cancer reports<br/>HL7 v2 MDM_T02" --> GMCR
    ROX -. "IHE XDS / XCA" .-> LSCR

    classDef future fill:#FAEEDA,stroke:#854F0B,color:#633806,stroke-dasharray:4 3
    class LEEDS,CM,LSCP,LSCR future
```

| Organisation | Status | Orders to NW Genomics | Reports back | Notes |
|--------------|--------|-----------------------|--------------|-------|
| **Alder Hey** and **Liverpool Women's** (genomics) | Implemented | Data capture forms in the EPR → HL7 v2 `ORM_O01` in the Trust integration engine → v2 to FHIR transform (NW canonical model) in Apache Camel, running in Docker → NW Genomics integration | NW Genomics integration → Trust integration engine → EPR (HL7 v2 `ORU_R01`) | The transform runs outside the Trust integration engine, so the Trust only has to produce its existing `ORM_O01` |
| **Manchester Foundation Trust** (genomics) | Implemented | EPR → HL7 v2 in the Trust integration engine, transformed there to canonical NW HL7 v2 → NW Genomics integration | As Alder Hey and Liverpool Women's | An existing integration using HL7 v2 only. It has been changed to follow the NW canonical model, without moving to FHIR |
| **Clatterbridge** (pathology, not genomics) | Implemented | Data capture forms in the EPR → HL7 v2 in the Trust integration engine, transformed there to canonical NW HL7 v2 → NW Genomics integration | As Alder Hey and Liverpool Women's | The Trust integration engine does the transform to the canonical model itself |
| **North East and Yorkshire Genomics** - management information | Implemented | - | - | NW Genomics integration sends copies of the FHIR Messages O21 (order) and R01 (report) to NE&Y Data Engineering. There is no Trust integration engine. Clinical data, such as the PDF report, is removed from the messages for information governance reasons |
| **Leeds Genetics Laboratory** (NE&Y Genomics, hosted by Leeds Teaching Hospitals) - dWGS | In progress | IHE ILW `LAB-35` sub-order for decentralised whole genome sequencing, sent as an enriched digital manifest CSV → converted to FHIR Message O21 and the canonical HL7 v2 `OML_O21` | - | NE&Y is the requesting laboratory, NW Genomics the sequencing laboratory. See [dWGS](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/dWGS.md) |
| **Cheshire and Merseyside ICB** (pathology) | Future | Laboratory orders as HL7 v2 `OML_O21` or FHIR, to the canonical model | To be confirmed | Extends the approach used for Clatterbridge to regional pathology |
| **Lancashire and South Cumbria** (pathology) | Future | Laboratory orders as HL7 v2 `OML_O21` or FHIR, to the canonical model | To be confirmed | As Cheshire and Merseyside |
| **Greater Manchester Care Record** (shared care record) | Implemented | - | Cancer reports, wire-tapped from the LAB-3 report feed and sent as HL7 v2 `MDM_T02` | See [Regional Shared Care Records](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/RegionalSharedCareRecords.md) |
| **Lancashire and South Cumbria Shared Care Record** | Future | - | Reports shared via IHE XDS / XCA | Follows the same wire-tap, using the IHE document sharing (registry) pattern |

The NE&Y connection uses **AWS SQS** between organisations. This avoided the lengthy network changes that a traditional connection between organisations would have needed.

#### Internal connections

Inside NW Genomics, the LIMS and analysis systems also connect through NW Genomics integration and the FHIR Repository, rather than directly to each other. iGene, the master LIMS, keeps its existing HL7 v2 and CSV interfaces; the other systems work with FHIR resources in the repository. See [StarLIMS / iGene Integration](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/starLIMS.md), [OMICS DSS Result Integration](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/reportable-variants.md) and [ctDNA UGR](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/ctDNAUGR.md) for the detail.

```mermaid
flowchart LR
    IGENE["iGene<br/>(master LIMS)"]
    ROX["NW Genomics<br/>integration"]
    REPO[("FHIR Repository")]
    STAR["StarLIMS"]
    OMICS["Omics DSS"]
    SHIRE["Shire LIMS<br/>(cytogenetics)"]
    subgraph EXT["External - MFT"]
        HODS["HODS<br/>(haemato-oncology<br/>order comms)"]
        HISTO["Histotrac<br/>(Histocompatibility and<br/>Immunogenetics LIMS)"]
    end

    subgraph UGR["Future - NHS England Unified Genomic Record"]
        P1["Phase 1<br/>NRL and national data store"]
        P2["Phase 2<br/>FHIR Document"]
    end

    IGENE <-- "LAB-1 / LAB-3<br/>ORM_O01 / ORU_R01<br/>(Trust orders and reports)" --> ROX
    IGENE -- "CSV work orders<br/>LAB-35 (StarLIMS), LAB-4 (Omics DSS)" --> ROX
    ROX -- "converted to FHIR" --> REPO
    STAR -- "LAB-35<br/>picks up orders" --> REPO
    STAR -- "LAB-3<br/>stores reports" --> REPO
    REPO -- "LAB-3<br/>StarLIMS reports" --> ROX
    OMICS -- "LAB-4<br/>picks up orders" --> REPO
    OMICS -- "LAB-36<br/>stores reportable variants" --> REPO
    REPO -- "LAB-36<br/>reportable variants" --> ROX
    ROX -- "LAB-36<br/>reportable variants, CSV" --> IGENE
    ROX -- "LAB-1<br/>pathology orders, ORM_O01" --> HISTO
    HISTO -- "LAB-3<br/>pathology reports, ORU_R01" --> ROX
    SHIRE -- "LAB-36<br/>Cytogenetic Genomic Report" --> ROX
    ROX -- "LAB-36" --> HODS
    ROX -. "ctDNA reports" .-> P1
    REPO -. "reportable variants<br/>to enhance the report" .-> ROX
    ROX -. "enhanced ctDNA reports" .-> P2

    classDef future fill:#FAEEDA,stroke:#854F0B,color:#633806,stroke-dasharray:4 3
    class P1,P2 future
```

| Connection | IHE interaction | Status | How it works |
|------------|-----------------|--------|--------------|
| **iGene orders and reports** | LTW `LAB-1` order, `LAB-3` report | Current | iGene sends and receives HL7 v2 `ORM_O01` and `ORU_R01` through NW Genomics integration, which converts to and from the canonical model for each Trust |
| **iGene work orders** | ILW `LAB-35` sub-order (StarLIMS), LTW `LAB-4` work order (Omics DSS) | Current | iGene exports work orders as CSV: `LAB-35` for tests sent to StarLIMS, `LAB-4` for Omics DSS. NW Genomics integration converts them to FHIR and stores them in the FHIR Repository |
| **StarLIMS** | ILW `LAB-35` sub-order in, LTW `LAB-3` report out | Current | StarLIMS picks up its orders from the FHIR Repository, and stores its reports back in the repository. NW Genomics integration picks up the StarLIMS reports from the FHIR Repository |
| **Omics DSS** | LTW `LAB-4` work order in, ILW `LAB-36` reportable variants out | Current | Omics DSS picks up its orders from the FHIR Repository, and stores its discrete results (reportable variants) back in the repository |
| **Reportable variants to iGene** | ILW `LAB-36` sub-order results | Current | NW Genomics integration picks up the reportable variants from the FHIR Repository and sends them to iGene as CSV |
| **Histotrac** (Histocompatibility and Immunogenetics, non-genomic) | LTW `LAB-1` order, `LAB-3` report | Current | Histotrac is an MFT-owned service. NW Genomics integration sends pathology orders to Histotrac as HL7 v2 `ORM_O01`, and Histotrac sends its pathology reports back as HL7 v2 `ORU_R01`. See [Histocompatibility and Immunogenetics](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/HistocompatibilityAndImmunogenetics.md) |
| **Shire LIMS to HODS** (haemato-oncology) | ILW `LAB-36` sub-order results | Current | Shire LIMS (cytogenetics) sends the Cytogenetic Genomic Report through NW Genomics integration to HODS, an MFT-owned service that orchestrates the haemato-oncology pathway. See [Haemato-Oncology Pathway](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/HaematoOncologyPathway.md) |
| **ctDNA reports to UGR Phase 1** | Not LTW - document sharing (similar to IHE ITI-105) | Future | iGene ctDNA reports are sent to the Unified Genomic Record, registered with the National Record Locator and held in the national data store |
| **ctDNA reports to UGR Phase 2** | Not LTW - FHIR Document, possibly also document sharing (similar to IHE ITI-105) | Future | iGene ctDNA reports are enhanced with the reportable variants from the FHIR Repository, and sent to the Unified Genomic Record, probably as a FHIR Document |

<div class="alert alert-info" role="alert">
<b>UGR Phase 2 - another option.</b> The <a href="https://simplifier.net/guide/pathology-fhir-implementation-guide?version=0.5.1">NHS Pathology FHIR API</a> sends reports as <code>POST /FHIR/R4/Bundle</code>: a RESTful create of a whole <code>Bundle</code>. This may be another option for sending ctDNA reports to UGR Phase 2, alongside IHE ITI-105. It would only meet the health informatics needs of a report if the <code>Bundle</code> is a true FHIR Document, with narrative and clinical attestation. As sent today, the pathology <code>Bundle</code> appears to be modelled on the EU Laboratory Report but without narrative or attestation, so it behaves as a message rather than a document (<a href="#fhir-documents-need-narrative-and-attestation">Appendix B</a>). A shared national approach would avoid the two services settling on different patterns for the same kind of report.
</div>

This is the aggregator pattern ([2.7](#nw-genomics-an-aggregator-internally-a-facade-externally)) applied inside NW Genomics: no system integrates directly with another, and the discrete results held in the FHIR Repository are reused for both iGene and the national record.

**Routing.** NW Genomics integration routes and distributes orders and reports between the internal and external systems above, using the **National Genomic Test Directory code** and other order metadata (such as the ordering organisation, specimen type and patient catchment). This is why a common procedure code ([1.7](#17-common-diagnostic-coding)) matters: it is what lets one integration decide which LIMS, analysis system, Trust or national service each order and report should go to.

### Appendix D: Comparison of published data models

How each element of the NW canonical model ([2.8](#28-interactions-and-workflow-data-models)) is handled by other published models. Checked against the DHCW HL7 v2.5.1 `ORU_R01` specification (2.0.0 STU), the Interweave FHIR profiles (0.1.0, all draft), UK Core (as packaged with Interweave: Patient 2.6.0, ServiceRequest 2.5.0, Encounter 2.5.0, DiagnosticReport 2.4.0) the HL7 Europe Laboratory Report (2.1.0, trial use) and the GP pathology message (EDIFACT, ISB 1557), as mapped in the NHS England Pathology FHIR IG ([Appendix E](#appendix-e-gp-pathology-message-edifact-identifiers)). "Not constrained" means the element is available from base FHIR or HL7 v2, but the model adds no rule for it.

**Regional and devolved models**

| Element | NW canonical model | DHCW `ORU_R01` (Wales) | Interweave (Yorkshire and Humber) |
|---|---|---|---|
| **Hospital Provider Spell Number** | `PV1-19` / `Encounter.identifier` | `PV1-19` Visit Number, optional | Encounter grouping profile, with a local encounter identifier prefixed by ODS code |
| **Order Placer Number** | `ORC-2` / `ServiceRequest.identifier` (`PLAC`) | `ORC-2` / `OBR-2`, conditional; must be qualified by the assigning authority | Local ServiceRequest identifier prefixed by ODS code; no placer / filler distinction |
| **Order Filler Number** (accession) | `ORC-3` / `ServiceRequest.identifier` (`FILL`) | `OBR-3`, unique within Wales for the filler department; preferred order number for results | Local DiagnosticReport identifier prefixed by ODS code |
| **Order Group Number** | `ORC-4` / `ServiceRequest.requisition` | `ORC-4`, optional | `ServiceRequest.requisition` **excluded** (0..0) |
| **MRN** (with issuing organisation) | `PID-3` (`MR`) with ODS assigner / `Patient.identifier` | `PID-3` `MR` or `PI`, with assigning authority; the system must be registered as an assigning authority | No MRN slice; **NHS Number mandatory** |
| **Procedure code** | `OBR-4` / `ServiceRequest.code` (Genomic Test Directory, NICIP, PaLM) | `OBR-4` required, SNOMED CT | `DiagnosticReport.code`: SNOMED CT, NICIP and LOINC |
| **Specimen type** | `SPM-4` / `Specimen.type`, SNOMED CT aligned with the EU value sets | `SPM-4` required, SNOMED CT | No Specimen profile |
| **Requester** (clinician and organisation) | `ORC-12`, `ORC-21` mandatory / `ServiceRequest.requester` (`PractitionerRole`) | `ORC-12`, `ORC-21` optional | Not constrained |
| **Interpreter / authoriser** | `OBR-32` / `DiagnosticReport.resultsInterpreter`, `Composition.attester` | `OBR-32` optional | `DiagnosticReport.resultsInterpreter` **excluded** (0..0) |

**National and EU models**

| Element | UK Core | EU Laboratory Report | GP pathology message (EDIFACT) |
|---|---|---|---|
| **Hospital Provider Spell Number** | Not constrained | `DiagnosticReport.encounter`, `Composition.encounter` supported; identifier not constrained | Not carried |
| **Order Placer Number** | Not constrained | `ServiceRequest.identifier` 1..*, not sliced | Yes - `RFF+ROI` (E152) |
| **Order Filler Number** (accession) | Not constrained | `DiagnosticReport.identifier`, `Composition.identifier` (1..1), `Specimen.accessionIdentifier` | Yes - `RFF+SOI` (E153), report ID (E184) |
| **Order Group Number** | Not constrained | `ServiceRequest.requisition` 0..1 ("Composite Request ID") | Not carried |
| **MRN** (with issuing organisation) | NHS Number slice only; MRN not defined ([4.3](#43-semantic-modelling)) | EU core Patient (not checked) | E294 patient identifier: may be the MRN or a laboratory patient identifier; type and issuing organisation not identified |
| **Procedure code** | `ServiceRequest.code` SNOMED CT procedure (preferred) | `ServiceRequest.code` LOINC laboratory order codes (preferred) | Not checked |
| **Specimen type** | UK Core Specimen (not checked here; see [1.7](#17-common-diagnostic-coding)) | `Specimen.type` EU specimen types (preferred), plus body site and container type | Not checked; sample numbers carried (E262, E263) |
| **Requester** (clinician and organisation) | Not constrained | `ServiceRequest.requester` 0..1 | Practitioner registration (E084) and organisation name; no ODS code |
| **Interpreter / authoriser** | Not constrained | `resultsInterpreter` profiled; `Composition.attester` (legal and professional) | Not checked |

What the comparison shows:

- **Models built for the closed loop largely agree.** The NW model and DHCW carry the same order identifiers, in the same HL7 v2 fields, qualified by the issuing organisation. Both require SNOMED CT for the procedure and specimen type. The NW model makes more of them mandatory. This is partly reuse: NW Genomics built on DHCW.
- **Qualifying local identifiers by organisation is common to all three regional and devolved models.** DHCW uses the assigning authority. Interweave prefixes the ODS code. The NW model uses the ODS code as the assigner. This is the same need met in three ways.
- **A shared care record model leaves out workflow identifiers.** Interweave excludes the Order Group Number and the interpreter, and requires an NHS Number. These are reasonable choices for a shared care record, but they would not support the closed loop ([section 1](#1-workflow-modelling)).
- **The GP pathology message also leaves out workflow identifiers.** Like Interweave, it was built for a different purpose (results to GPs), and carries no spell number, no Order Group Number and no issuer for the patient identifier ([Appendix E](#appendix-e-gp-pathology-message-edifact-identifiers)).
- **UK Core leaves these elements open**, so it does not yet resolve the differences.
- **The EU Laboratory Report supports most elements**, with more detail on specimen and attestation, but leaves identifiers unconstrained. It would need England-specific identifier rules on top ([3.5](#35-national-data-models-and-eu-standards)).

### Appendix E: GP pathology message (EDIFACT) identifiers

Which of the [section 1](#1-workflow-modelling) identifiers the national GP pathology message (PMIP EDIFACT, NHS003, ISB 1557) carries. The EDIFACT specification itself could not be checked: the archived ISB 1557 pages no longer return the documents. The table is taken from the EDIFACT to FHIR [Data Mapping](https://simplifier.net/guide/pathology-fhir-implementation-guide/Home/Design/Data-Mapping?version=0.5.1) in the NHS England Pathology FHIR IG (0.5.1), which describes the mapping as "not a normative part of the implementation guide".

#### How it works from an NHS Trust or regional diagnostic service

NHS England's [Pathology and Laboratory Medicine Reporting API](https://digital.nhs.uk/developer/api-catalogue/pathology-laboratory-reporting) describes reports being sent from "laboratory middleware". From an NHS Trust, or a regional / ICB diagnostic service, perspective this middleware is usually the **order comms** application. The order is created in order comms and sent to the LIMS through the Trust integration engine. The report comes back the same way, and order comms passes it on to the GP practice:

```mermaid
flowchart TB
    subgraph TRUST["NHS Trust / regional or ICB diagnostic service"]
        direction LR
        OC["Order comms<br/>(the 'laboratory middleware')<br/>order created here"]
        TIE["Trust integration engine"]
        LIMS["LIMS"]
        OC -- "LAB-1 order<br/>HL7 v2 OML_O21 / ORM_O01" --> TIE
        TIE -- "LAB-1 order" --> LIMS
        LIMS -- "LAB-3 report<br/>HL7 v2 ORU_R01<br/>PID-3 MR / PI, assigning authority" --> TIE
        TIE -- "LAB-3 report" --> OC
    end

    subgraph NAT["National services"]
        direction LR
        MESH["MESH"]
        PAPI["Pathology API<br/>(replaces EDIFACT)"]
        PDM[("Patient Data<br/>Manager (PDM)")]
        MNS["Multicast Notification<br/>Service (MNS)"]
    end

    GP["GP system"]

    OC -- "today: EDIFACT report (MEDRPT)<br/>E294 patient identifier" --> MESH
    MESH --> GP
    OC -. "future: FHIR report" .-> PAPI
    PAPI -. "store report" .-> PDM
    PAPI -. "report stored event" .-> MNS
    MNS -. "event" .-> GP
    GP -. "retrieve report,<br/>store acknowledgement" .-> PDM
```

The identifiers in section 1 are set at the start of this flow: the order (and its Order Placer Number) is created in order comms, and the LIMS returns them in the HL7 v2 report. The conversion to EDIFACT, or to the Pathology API, happens **after** the closed loop has completed inside the Trust, which is why the GP message needs fewer workflow identifiers. It also means anything the conversion leaves out is not available to the GP practice.

#### Identifiers carried

| Section 1 identifier | Carried? | EDIFACT element | FHIR (Pathology FHIR IG) |
|---|---|---|---|
| **Order Placer Number** ([1.4](#14-order-placer-number)) | Yes | E152 "identification of laboratory service order by laboratory service requester", `RFF` qualifier `ROI` | `ServiceRequest.identifier` |
| **Order Filler Number** | Yes | E153 "identification of laboratory service order by laboratory service provider", `RFF` qualifier `SOI`. Also E184, the laboratory's report identifier | `ServiceRequest.identifier`; `DiagnosticReport.identifier` (E184) |
| **Order Group Number** ([1.6](#16-order-group-number)) | No | Not mapped | `ServiceRequest.requisition` left unmapped |
| **Hospital Provider Spell Number** ([1.3](#13-hospital-provider-spell-number)) | No | No episode, visit or encounter element | - |
| **MRN** ([1.5](#15-local-patient-identifier-mrn)) | Partly | E294 "identification of subject of investigation by laboratory service provider". This may be the MRN or a laboratory patient identifier: the message does not say which, or which organisation issued it | `Patient.identifier` |
| NHS Number | Yes | E202 "official patient identification" (`PNA` segment) | `Patient.identifier` |
| Specimen identifiers | Yes | E262 (requester's sample number), E263 (laboratory's sample number) | `Specimen.identifier`, `Specimen.accessionIdentifier` |
| Requester ([1.7](#17-common-diagnostic-coding)) | Partly | E084 practitioner registration number; E080 organisation name. No organisation code (ODS) | `Practitioner.identifier`, `Organization.name` |

The message carries the order and specimen identifiers needed to match a result to a request, which is what a GP practice needs. It does not carry the identifiers that run the hospital closed loop: the spell number, the Order Group Number, and a patient identifier tied to its issuing organisation. The Pathology FHIR API, which replaces it, maps the same identifiers, which suits results to GPs. Adding the workflow identifiers would be a natural next step if it is extended beyond GP reporting ([2.2](#22-what-each-national-service-covers)).

**MRN or laboratory patient identifier.** Whether E294 holds the MRN or a laboratory patient identifier is probably decided before the EDIFACT message is built. The LIMS sends its report as HL7 v2 `ORU_R01`, which order comms then converts to EDIFACT for GP practices (see the diagram above). In HL7 v2, `PID-3` distinguishes the two by identifier type (`MR` for the MRN, `PI` for a patient identifier) and carries the assigning authority, as in the DHCW `ORU_R01` specification. If only one value is passed into E294, the type and the issuing organisation are lost in the conversion. Where the distinction matters, the source `ORU_R01` is the place to look.

### Appendix F: Checking the NHS Number against PDS

How an integration engine (in an NHS Trust, or in a regional service such as NW Genomics) checks the NHS Number on an incoming order or an outgoing report against the Personal Demographics Service (PDS), before passing it on ([1.5](#use-nhs-number-only-hides-the-identity-checks)).

The PDS query is similar to the IHE [Mobile Patient Demographics Query (ITI-78)](https://profiles.ihe.net/ITI/PDQm/ITI-78.html) in the PDQm profile: a FHIR search on `Patient` using demographics such as family name, given name, gender, date of birth and postcode, or a read of the `Patient` by NHS Number. The NHS Number is verified when PDS returns a single patient with that NHS Number whose details match those in the message.

It is not the IHE [Patient Demographics Match (ITI-119)](https://profiles.ihe.net/ITI/PDQm/ITI-119.html) transaction, a FHIR `$match` that scores candidate patients using all the details supplied, including other identifiers. PDS does not hold local identifiers such as the MRN. It does hold other national identifiers internally, such as Scottish CHI Numbers and European Health Insurance Card (EHIC) numbers, but these are not exposed through the PDS FHIR API, so they cannot be used to match the patient. The check can only use the NHS Number and demographics. Internally, an NHS Trust or diagnostic service generally does hold the MRN and other local identifiers (for example in its PAS or master patient index), and may perform something like ITI-119 to match the patient on all of them.

```mermaid
sequenceDiagram
    participant SND as Sender<br/>(order comms, EPR or LIMS)
    participant IE as Integration engine<br/>(NHS Trust or NW Genomics)
    participant PDS as PDS<br/>(Personal Demographics Service)
    participant RCV as Recipient<br/>(LIMS, EPR or national service)
    participant DQ as Data quality team

    SND ->> IE: Order (LAB-1) or report (LAB-3)<br/>NHS Number, MRN, name, date of birth, gender, postcode
    IE ->> PDS: Patient demographics query<br/>(similar to IHE ITI-78)
    PDS -->> IE: Matching Patient(s)
    opt Internal match (similar to IHE ITI-119)
        IE ->> IE: Match on MRN / PI and demographics<br/>in the local PAS or master patient index
    end
    alt NHS Number verified (single match, details agree)
        IE ->> IE: Mark NHS Number as verified<br/>v2 PID NHS Number status / FHIR verification status 01
        IE ->> RCV: Order or report with verified NHS Number
    else NHS Number not verified (no match, several matches or details differ)
        alt Option 1 - keep the NHS Number, marked as not traced
            IE ->> IE: Mark NHS Number as not traced<br/>v2 PID NHS Number status / FHIR verification status 02 or 04
        else Option 2 - remove the NHS Number
            IE ->> IE: Remove NHS Number from PID-3 / Patient.identifier<br/>keep MRN with its assigning Trust
        end
        IE ->> RCV: Order or report, patient matched on MRN / PI
        opt Notify data quality team
            IE -->> DQ: Email: NHS Number not verified<br/>(message, patient and reason)
        end
    end
```

Where the NHS Number cannot be verified, the integration engine either:

- **keeps the NHS Number, marked as not traced**, so the recipient knows not to rely on it on its own; or
- **removes the NHS Number** from the order or report, so an unverified number is not passed on. The patient is then matched on the MRN or PI, with its assigning Trust.

In both cases the MRN or PI is what allows the order or report to continue: without it, the message has to stop for a manual check. An email may also be sent to the data quality team, so the patient's record can be corrected at source.

The verification status is carried as the NHS Number status: in HL7 v2 in the `PID` segment (the NHS Number status indicator, sent in `PID-32` in HL7 UK usage), and in FHIR in the UK Core `Patient` NHS Number verification status extension. The codes are the [NHS Number Status Indicator Code](https://www.datadictionary.nhs.uk/data_elements/nhs_number_status_indicator_code.html) from the NHS Data Dictionary:

| Code | Meaning | Use here |
|---|---|---|
| `01` | Number present and verified | NHS Number checked and matched in PDS |
| `02` | Number present but not traced | NHS Number kept, but not verified |
| `03` | Trace required | |
| `04` | Trace attempted - No match or multiple match found | NHS Number kept; PDS returned no single match |
| `05` | Trace needs to be resolved (NHS Number or patient detail conflict) | |
| `06` | Trace in progress | |
| `07` | Number not present and trace not required | |
| `08` | Trace postponed (baby under six weeks old) | |
