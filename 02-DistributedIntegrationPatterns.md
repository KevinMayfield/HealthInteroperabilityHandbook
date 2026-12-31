# Distributed Systems/Organisations Integration Patterns

Status: draft, December 2026. A first iteration: it describes the levels systems are distributed across, from the
GP practice and NHS Trust up to national services.

No railway company built the whole network. Local lines served a town, regional companies joined the towns, and a
few national bodies kept the timetable, the clearing house and the rules every company followed
([Chapter 1](01-DiagnosticRailNetwork.md)). Each line ran on its own, but together they carried a passenger from
any station to any other.

NHS systems are distributed the same way.

The [introduction](00-Introduction.md#the-nhs-distributed-systems-of-distributed-systems) describes the NHS as distributed systems of
distributed systems: four levels of scope, from care settings to national services, made up of organisations that are
distributed systems themselves, joined by communication that is often not defined. This chapter looks inside each level in turn, and at
the health standards that can define the communication between them.

## Level 1: care settings

The first level is where care is given: primary care (GP practices), secondary care (NHS Trusts), tertiary care
(specialist centres), social care (local authorities) and community-based support. Each is already a system of
systems. This section describes two of them, the GP practice and the NHS Trust.

### GP practice

A GP practice runs a small number of systems, most of them provided as a service:

```mermaid
flowchart LR
    subgraph gp["GP practice"]
        direction TB
        GPS["GP clinical system<br/>(the patient record)"]
        DOC["Document management<br/>(letters and reports in)"]
        APP["Appointments and<br/>online services"]
        DOC --> GPS
        APP --> GPS
    end
    subgraph nat["NHS England services"]
        direction TB
        ERS["e-RS<br/>(referrals)"]
        EPS["EPS<br/>(prescriptions)"]
    end
    GPS -- "referrals" --> ERS
    ERS -- "referrals" --> TR["NHS Trust"]
    GPS -- "prescriptions" --> EPS
    EPS -- "prescriptions" --> PH["Pharmacy"]
    GPS -- "laboratory orders" --> OC["Order comms"]
    OC -- "laboratory orders" --> TR
    TR -- "letters, reports" --> DOC
    TR -- "pathology results" --> GPS
```

- **GP clinical system**: the patient's record, prescribing, and results filed against the patient.
- **Document management**: letters and reports from hospitals are received, coded and filed into the record.
- **Appointments and online services**: booking and the patient's own access, including through the NHS App.

Referrals and prescriptions leave the practice through national services: referrals go to NHS Trusts through the
e-Referral Service (e-RS), and prescriptions go to pharmacies through the Electronic Prescription Service (EPS),
both run by NHS England (see [Level 4](#level-4-national)). Laboratory orders go to NHS Trusts through order comms,
and the pathology results come back to the GP clinical system.

### NHS Trust

An NHS Trust runs many more systems, joined by its Trust integration engine (TIE):

```mermaid
flowchart LR
    subgraph trust["NHS Trust"]
        direction TB
        TIE(["Trust integration engine (TIE)"])
        EPR["EPR and PAS<br/>(patients, orders, results)"]
        EDMS["EDMS<br/>(documents)"]
        LIMS["LIMS<br/>(pathology)"]
        RIS["RIS<br/>(radiology)"]
        PACS["PACS<br/>(images)"]
        OC["Order comms<br/>(optional: may be part of the EPR)"]
        EPR <--> TIE
        OC <-. "orders, results" .-> TIE
        TIE <--> LIMS
        TIE <--> RIS
        RIS <--> PACS
        TIE --> EDMS
    end
```

- **EPR and PAS**: the patient administration system (patients, admissions, appointments) and the electronic
  patient record, where orders are placed and results are seen.
- **Order comms** (optional): where tests are ordered and results reviewed, for the Trust's own clinicians and, as
  in the [GP practice](#gp-practice), for GP practices. Many EPRs include this feature, so a separate order comms
  system is optional.
- **LIMS, RIS and PACS**: the diagnostic systems: the laboratory, the radiology information system and the image
  archive.
- **EDMS**: the electronic document management system, where reports and letters are filed.
- **TIE**: joins them, using the closed loops described in [Chapter 5](05-ProcessModels.md): orders out to each
  diagnostic system, and reports back to the EPR and EDMS.

## Level 2: Integrated Care System (ICS)

The GP practices and NHS Trusts in an area are grouped into an Integrated Care System (ICS). In the North West
these are Greater Manchester, Lancashire and South Cumbria, and Cheshire and Merseyside. The ICS adds systems
shared by the care settings within it:

```mermaid
flowchart LR
    subgraph l1["Level 1"]
        direction TB
        GP["GP practices"]
        T1["NHS Trust A"]
        T2["NHS Trust B"]
    end
    subgraph ics["Integrated Care System (ICS)"]
        direction TB
        SCR[("HIE: shared care record or<br/>operational data platform<br/>e.g. IHE XDS")]
        subgraph dx["Shared diagnostics (emerging)"]
            direction LR
            LIMS["LIMS<br/>(pathology network)"]
            RISPACS["RIS and PACS<br/>(imaging network)"]
        end
    end
    T1 -- "documents" --> SCR
    T2 -- "documents" --> SCR
    SCR -- "query" --> GP
    T1 <-- "orders, reports" --> dx
    T2 <-- "orders, reports" --> dx
```

- **Shared care records**: each care setting publishes its documents once, and the others in the ICS can find
  and read them, for example through IHE XDS. See [Chapter 12](12-SharedCareRecordsAndSPR.md).
- **Operational data platforms**: a platform that keeps a copy of the orders, reports and data exchanged, for use
  in direct care, can also sit at ICS level. It may be the shared care record system itself
  ([Chapter 13](13-GenomicClinicalRepository.md) describes one at regional level).

> **Health Information Exchange (HIE).** This chapter uses Health Information Exchange (HIE) as a catch-all term
> for shared care records and operational data platforms: any service that holds or shares patients' records,
> documents or data across organisations, for direct care. An HIE can sit at ICS level (a shared care record), at
> regional level (the genomics operational data platform) or at national level (the Single Patient Record).
- **Shared diagnostics: RIS, PACS and LIMS.** Pathology and imaging are being consolidated into networks that
  serve several Trusts, so the LIMS, RIS and PACS move from each Trust to the ICS (see [Chapter 7](07-CoreDataModel.md#summary)).
  This is a new structure, and it is expected to become more apparent. It changes who the Order Filler is: a
  Trust's order goes to a shared system outside the Trust, which is why the closed loops and identifiers in
  [Chapter 5](05-ProcessModels.md) need to work across organisations, not only within one.

## Level 3: region

Some services run across several ICSs. Genomics runs at regional level: NW Genomics serves all three ICSs in the
North West.

```mermaid
flowchart LR
    subgraph l2["Level 2: ICSs"]
        direction TB
        GM["Greater Manchester"]
        LSC["Lancashire and South Cumbria"]
        CM["Cheshire and Merseyside"]
    end
    subgraph reg["Region: NW Genomics"]
        direction TB
        ROX(["ROX<br/>(regional integration engine)"])
        LIMSG["Genomic LIMS"]
        REPO[("HIE: operational<br/>data platform")]
        ROX <--> LIMSG
        ROX --> REPO
    end
    GM <-- "orders, reports" --> ROX
    LSC <-- "orders, reports" --> ROX
    CM <-- "orders, reports" --> ROX
    ROX -- "reports" --> SCRS[("ICS shared care records")]
```

- **The ROX** joins every Trust in the region to the genomics laboratory, and the region to the other regions
  ([Chapter 6](06-ImplementationPatterns.md)).
- The **Genomic LIMS** does the testing, and the **operational data platform** keeps a copy of every order and
  report ([Chapter 13](13-GenomicClinicalRepository.md)).
- Genomic reports are published to each ICS's shared care record, so they sit alongside the pathology and imaging
  reports there.

## Level 4: national

NHS England runs services that every level uses. They fall into three groups:

```mermaid
flowchart LR
    subgraph nat["NHS England services"]
        direction TB
        subgraph dir["Care directory services"]
            direction LR
            PDS["PDS<br/>(patients)"]
            ODS["ODS<br/>(organisations)"]
            DOS["Directory of Services<br/>(services)"]
        end
        subgraph help["Helper services"]
            direction LR
            ERS["e-RS<br/>(referrals)"]
            EPS["EPS<br/>(prescriptions)"]
        end
        ODP[("HIE: operational data platforms<br/>e.g. Single Patient Record")]
    end
    L1["Level 1: GP practices, NHS Trusts"] --> dir
    L1 --> help
    L3["Levels 2 and 3: ICS, region"] --> dir
    L3 -- "reports" --> ODP
```

- **Care directory services**: several national directories that the other levels look things up in, such as the
  Personal Demographics Service (PDS) for patients and NHS Numbers, the Organisation Data Service (ODS) for
  organisation codes, and the Directory of Services for the services organisations offer. See
  [Chapter 9](09-DirectoryServicesAndRouting.md).
- **Helper services**: services that carry a particular kind of exchange between care settings, such as the
  e-Referral Service (e-RS) for referrals and the Electronic Prescription Service (EPS) for prescriptions.
- **Operational data platforms**: HIEs also work at national level, such as the Single Patient Record ([Chapter 12](12-SharedCareRecordsAndSPR.md)), holding copies of reports from the levels below.

Other national services described in this handbook, such as the Multicast Notification Service (MNS), the
Genomic Order Management Service (GOMS), the National Imaging Registry (NIR) and the Single Patient Record (SPR),
are covered in [Chapter 6: Use cases](06-ImplementationPatterns.md#use-cases).

## Infrastructure products at each level

Most people meet this infrastructure as **products**: the shared care record their ICS bought, the integration
engine in their Trust, a national service. Behind each product is one or more infrastructure patterns, described
for developers in [Health Infrastructure Patterns](infrastructure/index.md) at the end of Part 3. Knowing the pattern
behind a product helps to see what it can and can't do, and what it can be joined to.

| Level | Products you will hear about | The pattern underneath |
| --- | --- | --- |
| **1. Care settings** | The GP system, the Trust's EPR, and the Trust's integration engine | [EHR](infrastructure/05-HealthInformationExchange.md#part-1-the-ehr); [Trust Integration Engine](infrastructure/01-TrustIntegrationEngine.md) |
| **2. ICS** | The ICS's shared care record, known by its own name; pathology and imaging networks | a [Document Registry and Repository](infrastructure/02-DocumentRegistryAndRepository.md) (IHE XDS or MHD), a [Centralised Clinical Repository](infrastructure/05-HealthInformationExchange.md#centralised-a-centralised-clinical-repository) or a [federated HIE](infrastructure/05-HealthInformationExchange.md#federated-the-hie-version-of-xca), often more than one |
| **3. Region** | Regional shared care records, and regional exchanges for orders and reports, such as the NW Genomics ROX | [Cross-Community Document Sharing](infrastructure/03-CrossCommunityDocumentSharing.md) between shared care records; the [Regional Orchestration Exchange](infrastructure/06-RegionalOrchestrationExchange.md) |
| **4. National** | The National Record Locator (NRL), the Multicast Notification Service (MNS), the Personal Demographics Service (PDS), the Single Patient Record | A national [document registry](infrastructure/02-DocumentRegistryAndRepository.md), [Message/Topic Broker](infrastructure/04-MessageTopicBroker.md), [Master Patient Index](infrastructure/05-HealthInformationExchange.md#every-hie-needs-a-master-patient-index) and Centralised Clinical Repository |
{:.grid}

The products are what is bought and announced; the patterns are what is built and run, and they often stay out of
sight ([the hidden infrastructure](infrastructure/index.md#the-hidden-infrastructure)). These patterns are also
called **Health Software Distribution Patterns**: the infrastructure across which health software and its data are
distributed.

## Health standards at each level

The standards build up with the levels. Within one organisation, base standards are enough. As systems are shared
across organisations, then across communities, the standards add the rules for working together: who does what,
which identifiers close each loop, and how to find the other party.

```mermaid
flowchart LR
    subgraph s1["Level 1: within an organisation"]
        direction TB
        V2["HL7 v2<br/>orders, results, ADT"]
        API["FHIR API<br/>read and write data"]
    end
    subgraph s2["Level 2: across organisations in an ICS"]
        direction TB
        XDS["IHE XDS<br/>share documents"]
        LTW["IHE LTW<br/>closed loop orders and reports"]
    end
    subgraph s3["Levels 3 and 4: across communities"]
        direction TB
        XCA["IHE XCA<br/>query other communities"]
        MCSD["IHE mCSD<br/>find organisations, services, endpoints"]
    end
    s1 ==> s2 ==> s3
```

| Level | Standards | What they add |
| --- | --- | --- |
| **1. Within an organisation** (GP practice, NHS Trust) | **HL7 v2** and **FHIR APIs** | HL7 v2 carries orders, results and patient updates between the EPR, LIMS, RIS and the TIE. FHIR APIs give apps and other systems access to the data. Both define the message or resource, but not the workflow between organisations |
| **2. Across organisations in an ICS** | **IHE XDS** and **IHE LTW** (with IHE RAD for imaging) | XDS lets each organisation publish its documents once to the shared care record, for the others to find and read. LTW defines the closed loop when the Order Placer and Order Filler are in different organisations, as with shared LIMS, RIS and PACS: the actors, the transactions and the identifiers that match each report to its order ([Chapter 5](05-ProcessModels.md)) |
| **3 and 4. Across communities** (region, national) | **IHE XCA** with **IHE mCSD** | XCA joins communities, such as ICS shared care records, so a query in one reaches the documents held in others, as the [National Imaging Registry](11-APIImplementationPatterns.md#radiology-national-imaging-registry) does for imaging. mCSD is the directory that makes this work at scale: which organisations exist, the services they offer, and the endpoints to reach them ([Chapter 9](09-DirectoryServicesAndRouting.md)) |
{:.grid}

Each level keeps the standards of the level below: XDS documents and LTW messages are still HL7 v2, CDA or FHIR
underneath, and the IHE profiles have FHIR versions too (MHD for XDS, and mCSD is FHIR already). What changes is
the scope. HL7 v2 and FHIR APIs connect systems; IHE XDS and LTW connect organisations; IHE XCA and mCSD connect
communities.

## Further reading

- [Chapter 9: System of Systems](09-DirectoryServicesAndRouting.md#8-system-of-systems-systems-built-from-systems): the
  integration engines that join the systems
- [Chapter 9: Directory Services, Routing and Subscriptions](09-DirectoryServicesAndRouting.md)
- [Chapter 12: Regional Shared Care Records and the Single Patient Record](12-SharedCareRecordsAndSPR.md)
- [North West network map](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory.md#network-map)
