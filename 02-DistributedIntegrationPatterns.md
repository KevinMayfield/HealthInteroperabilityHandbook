# Health Infrastructure / Distributed Software

Status: draft, December 2026. It describes the levels systems are distributed across, from the GP practice and NHS
Trust up to national services, and the health infrastructure that joins them.

No railway company built the whole network. Local lines served a town, regional companies joined the towns, and a
few national bodies kept the timetable, the clearing house and the rules every company followed
([Chapter 1](01-DiagnosticRailNetwork.md)). Each line ran on its own, but together they carried a passenger from
any station to any other.

NHS systems are distributed the same way.

The [introduction](00-Introduction.md#the-nhs-distributed-systems-of-distributed-systems) describes the NHS as distributed systems of
distributed systems: four levels of scope, from care settings to national services, made up of organisations that are
distributed systems themselves, joined by communication that is often not defined. This chapter starts with the infrastructure most people never see, looks inside each
level in turn, names the infrastructure products at each level and how they grew from each other, and ends with the
health standards that can define the communication between them.

## The hidden infrastructure

Most people in health IT can name the tip of the infrastructure: the **Trust Integration Engine**, **IHE XDS**, and
the shared care record. Below the waterline sit the patterns that make them work together, and these are rarely
written down. Managers and projects describe **products, not infrastructure**: a shared care record is announced by
its name and its supplier, and perhaps one standard it uses, while the registries, repositories, exchanges, brokers,
feeds and APIs underneath, and how they join to the systems around them, go undescribed, even in books on NHS
digital health.

![The hidden infrastructure as an iceberg: above the waterline, the infrastructure people name, the Trust Integration Engine, IHE XDS and the shared care record; below it, the infrastructure patterns (Trust Integration Engine, Enterprise Document Sharing, Cross-Community Document Sharing, Topics Broker (Pub/Sub), Health Information Exchange, Regional Orchestration Exchange and a mesh of ROXes) and what joins them: the Master Patient Index, FHIR APIs, feeds, orders and results, links between regions and data sharing agreements](images/hidden_infrastructure.svg)

Yet most regions run several patterns side by side, each added when it was needed: a document registry next to a
clinical repository, a supplier's exchange next to an IHE one. A description that names only the product, or only
one of its patterns, leaves the rest out of sight.

This is the **hidden infrastructure of the NHS**. It is shared, long-lived and critical, yet it appears in few
strategies, business cases or books, so each new project risks building it again. Naming it in patterns, as
Chapters [11](12-EnterpriseIntegrationInfrastructure.md) and [17](18-DocumentAndDataSharingInfrastructure.md) do, is a first step to seeing what already exists, and what could be reused or joined.

### The consequence: the core data model isn't defined

There is a corollary. If the infrastructure is hidden, so is the data it carries, and **the core NHS data model never
gets defined**.

People often say that HL7 v2 has too many variations, so we need to replace it with FHIR. But the variations aren't
only down to the standard. HL7 v2 gives the structure of a message; it was for the NHS to define what it means by a
patient, an order or a report, and which identifiers and codes each must carry. That was only done in part, so each
Trust and supplier filled the gaps in its own way, and the
[Trust Integration Engine](12-EnterpriseIntegrationInfrastructure.md#trust-integration-engine-message-broker)
translates between the results.

**The same problem is now occurring in FHIR.** UK Core is a general-purpose base, not a core data model: of the
identifiers that close the loop between an order and its report, it defines only the NHS Number
([Chapter 8](08-CoreDataModel.md#closing-the-loop-identifiers)). National services each add their own FHIR profiles,
so the same order or report is modelled differently from one service to the next. A new standard on top of an undefined
model gives new variations.

The model has to come first, independent of the format. HL7 v2, FHIR and documents can then all carry it.
[Chapter 8](08-CoreDataModel.md#a-core-data-model-built-use-case-by-use-case) shows one built this way, use case by use
case.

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
  and read them, for example through IHE XDS. See [Chapter 14](14-SharedCareRecordsAndSPR.md).
- **Operational data platforms**: a platform that keeps a copy of the orders, reports and data exchanged, for use
  in direct care, can also sit at ICS level. It may be the shared care record system itself
  ([Chapter 15](15-GenomicClinicalRepository.md) describes one at regional level).

> **Health Information Exchange (HIE).** This chapter uses Health Information Exchange (HIE) as a catch-all term
> for shared care records and operational data platforms: any service that holds or shares patients' records,
> documents or data across organisations, for direct care. An HIE can sit at ICS level (a shared care record), at
> regional level (the genomics operational data platform) or at national level (the Single Patient Record).
- **Shared diagnostics: RIS, PACS and LIMS.** Pathology and imaging are being consolidated into networks that
  serve several Trusts, so the LIMS, RIS and PACS move from each Trust to the ICS (see [Chapter 8](08-CoreDataModel.md#summary)).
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
  ([Chapter 7](07-ImplementationPatterns.md)).
- The **Genomic LIMS** does the testing, and the **operational data platform** keeps a copy of every order and
  report ([Chapter 15](15-GenomicClinicalRepository.md)).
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
  [Chapter 10](10-DirectoryServicesAndRouting.md).
- **Helper services**: services that carry a particular kind of exchange between care settings, such as the
  e-Referral Service (e-RS) for referrals and the Electronic Prescription Service (EPS) for prescriptions.
- **Operational data platforms**: HIEs also work at national level, such as the Single Patient Record ([Chapter 14](14-SharedCareRecordsAndSPR.md)), holding copies of reports from the levels below.

Other national services described in this handbook, such as the Multicast Notification Service (MNS), the
Genomic Order Management Service (GOMS), the National Imaging Registry (NIR) and the Single Patient Record (SPR),
are covered in [Chapter 7: Use cases](07-ImplementationPatterns.md#use-cases).

## Infrastructure products at each level

Most people meet this infrastructure as **products**: the shared care record their ICS bought, the integration
engine in their Trust, a national service. Behind each product is one or more infrastructure patterns, described
for developers in [Chapter 12: Enterprise Integration Infrastructure](12-EnterpriseIntegrationInfrastructure.md) and
[Chapter 18: Document and Data Sharing Infrastructure](18-DocumentAndDataSharingInfrastructure.md). Knowing the pattern
behind a product helps to see what it can and can't do, and what it can be joined to.

| Level | Products you will hear about | The pattern underneath |
| --- | --- | --- |
| **1. Care settings** | The GP system, the Trust's EPR, and the Trust's integration engine | [EHR](18-DocumentAndDataSharingInfrastructure.md#part-1-the-ehr); [Trust Integration Engine](12-EnterpriseIntegrationInfrastructure.md#trust-integration-engine-message-broker) |
| **2. ICS** | The ICS's shared care record, known by its own name; pathology and imaging networks | [Enterprise Document Sharing](18-DocumentAndDataSharingInfrastructure.md#enterprise-document-sharing) (IHE XDS or MHD), a [Centralised Clinical Repository](18-DocumentAndDataSharingInfrastructure.md#centralised-a-centralised-clinical-repository) or a [federated HIE](18-DocumentAndDataSharingInfrastructure.md#federated-the-hie-version-of-xca), often more than one |
| **3. Region** | Regional shared care records, and regional exchanges for orders and reports, such as the NW Genomics ROX | [Cross-Community Document Sharing](18-DocumentAndDataSharingInfrastructure.md#cross-community-document-sharing) between shared care records; the [Regional Orchestration Exchange](12-EnterpriseIntegrationInfrastructure.md#regional-orchestration-exchange) |
| **4. National** | The National Record Locator (NRL), the Multicast Notification Service (MNS), the Personal Demographics Service (PDS), the Single Patient Record | A national [document registry](18-DocumentAndDataSharingInfrastructure.md#enterprise-document-sharing), [Topics Broker (Pub/Sub)](12-EnterpriseIntegrationInfrastructure.md#topics-broker-pubsub), [Master Patient Index](18-DocumentAndDataSharingInfrastructure.md#every-hie-needs-a-master-patient-index) and Centralised Clinical Repository |
{:.grid}

The products are what is bought and announced; the patterns are what is built and run, and they often stay out of
sight ([the hidden infrastructure](#the-hidden-infrastructure)). These patterns are also
called **Health Software Distribution Patterns**: the infrastructure across which health software and its data are
distributed.

## The journey: evolved, not designed

The patterns are not alternatives to choose between. Each grew from one or more simpler patterns that worked, and
in doing so the infrastructure has mirrored what health has done: messages inside organisations first, then
documents shared between them, then data, and now workflow and events across a region. It is a graph, not a line:
the Topics Broker (Pub/Sub) can grow from the TIE, from XDS, or both; the ROX grows from the TIE and the broker; a
Centralised Clinical Repository grows from XDS's repository.

This is **[Gall's law](https://en.wikipedia.org/wiki/John_Gall_(author)#Gall's_law)** at work: *"A complex system
that works is invariably found to have evolved from a simple system that worked."* A regional exchange designed from
scratch would be unlikely to work; one that grows from TIEs, document registries and brokers that already work has
a far better chance.

![The health infrastructure journey as a graph over time: the Trust Integration Engine in the 1990s; IHE XDS and XCA in the 2000s; MHD, the Topics Broker (Pub/Sub), the Centralised Clinical Repository and the federated HIE in the 2010s; the Regional Orchestration Exchange and a mesh of ROXes in the 2020s; and next, events everywhere. Arrows show which patterns each grew from](images/infrastructure_journey.svg)

| Pattern | Chapter | Grows from | What it adds |
|---|---|---|---|
| [Trust Integration Engine (Message Broker)](12-EnterpriseIntegrationInfrastructure.md#trust-integration-engine-message-broker) | 11 | — | One connection per system, inside an organisation |
| [Enterprise Document Sharing](18-DocumentAndDataSharingInfrastructure.md#enterprise-document-sharing) | 17 | The TIE's `MDM_T02` feed, as the document feed | Documents shared between organisations: a registry and a repository; first with XDS, then with MHD's FHIR API |
| [Cross-Community Document Sharing](18-DocumentAndDataSharingInfrastructure.md#cross-community-document-sharing) | 17 | Enterprise Document Sharing, one per community | Communities joined, with Scatter-Gather |
| [Topics Broker (Pub/Sub)](12-EnterpriseIntegrationInfrastructure.md#topics-broker-pubsub) | 11 | The TIE, Enterprise Document Sharing, or both | Notifications: telling subscribers that something exists or has happened |
| [Health Information Exchange](18-DocumentAndDataSharingInfrastructure.md#health-information-exchange) | 17 | Cross-community Scatter-Gather (federated), or the document repository (centralised) | Data, not only documents |
| [Regional Orchestration Exchange](12-EnterpriseIntegrationInfrastructure.md#regional-orchestration-exchange) | 11 | The TIE and the Topics Broker (Pub/Sub) | Workflow between organisations, with a Process Manager and events |
| [A mesh of ROXes](12-EnterpriseIntegrationInfrastructure.md#a-mesh-of-roxes) | 11 | Each region's own ROX | Regions joined, each delivering locally |
| Next: events everywhere | — | Every pattern above, as sources of events | With real-time events, operational data lakes move to the operational plane ([Handbook, Chapter 20](20-DataEngineeringPatterns.md)) |
{:.grid}

## Which shared care records adopted which pattern

Almost every Integrated Care System in England now runs a shared care record, and together they cover most of the
population: Orion Health reports eight ICSs and more than 12 million people on its platform, the Greater Manchester
Care Record covers about 2.8 million, and the West Midlands Collaborative Care Record about 3.2 million. That reach
is why the infrastructure matters.

● the pattern is in use; ◐ in use, but how it is built is not confirmed; ○ planned.

| Shared care record or service | Region | Platform | [Enterprise Document Sharing](18-DocumentAndDataSharingInfrastructure.md#enterprise-document-sharing) | [Cross-Community Document Sharing](18-DocumentAndDataSharingInfrastructure.md#cross-community-document-sharing) | [Federated HIE](18-DocumentAndDataSharingInfrastructure.md#federated-the-hie-version-of-xca) | [Centralised Clinical Repository](18-DocumentAndDataSharingInfrastructure.md#centralised-a-centralised-clinical-repository) |
|---|---|---|:-:|:-:|:-:|:-:|
| [Greater Manchester Care Record](https://graphnethealth.com/knowledge-hub/case-studies/the-greater-manchester-care-record-story) | Greater Manchester | Graphnet |  |  |  | ● |
| [Cheshire and Merseyside Shared Care Record](https://www.cheshireandmerseyside.nhs.uk/media/udnh2hsj/ics-dpia-shared-care-record-january-2024-v10.pdf); Share2Care | Cheshire and Merseyside | Graphnet; Share2Care (XDS); Cerner Wirral HIE | ● | ● | ◐ | ● |
| Lancashire and South Cumbria Shared Care Record | Lancashire and South Cumbria | XDS, linked to Share2Care | ● | ● |  |  |
| [Thames Valley and Surrey Care Records](https://www.digitalhealth.net/2019/03/thames-valley-and-surrey-lhcre-picks-graphnet-for-regional-shared-record/) | Thames Valley and Surrey | Graphnet |  |  |  | ● |
| Kent and Medway; Shropshire; Staffordshire and Stoke-on-Trent ([Graphnet](https://en.wikipedia.org/wiki/Graphnet)) | South East; West Midlands | Graphnet |  |  |  | ● |
| [Dorset Care Record](https://news.dorsetcouncil.gov.uk/dorset-care-record/?p=1287) | Dorset | Orion Health |  |  |  | ● |
| [Care and Health Information Exchange (CHIE)](https://orionhealth.com/uk/media-releases/hampshire-and-the-isle-of-wights-care-and-health-information-exchange-completes-move-to-orion-health-platform/) | Hampshire and Isle of Wight | Orion Health (moved from Graphnet) |  |  |  | ● |
| [Connecting Care](https://bnssg.icb.nhs.uk/wp-content/uploads/2023/11/FOI.ICB-2223_017-Final-Response.pdf) | Bristol, North Somerset and South Gloucestershire | Orion Health |  |  |  | ● |
| [Mid and South Essex Shared Care Record](https://www.midandsouthessex.ics.nhs.uk/news/mid-and-south-essex-integrated-care-system-building-new-shared-care-record-with-orion-health/) | Mid and South Essex | Orion Health |  |  |  | ● |
| [Cambridgeshire and Peterborough Shared Care Record](https://orionhealth.com/global/knowledge-hub/press-releases/cambridgeshire-and-peterborough-to-build-shared-care-record-with-orion-health/) | Cambridgeshire and Peterborough | Orion Health |  |  |  | ● |
| [Devon and Cornwall Care Record](https://healthtechdigital.com/devon-and-cornwall-care-record-goes-live-on-orion-health-platform/) | Devon and Cornwall | Orion Health |  |  |  | ● |
| [Collaborative Care Record](https://www.digitalhealth.net/2022/10/west-midlands-integrated-care-system-collaborates-with-intersystems/) | Birmingham and Solihull, Coventry and Warwickshire, Herefordshire and Worcestershire | InterSystems HealthShare |  |  |  | ◐ |
| [Lincolnshire Care Record](https://lincolnshire.icb.nhs.uk/lcr-staff-hub/) | Lincolnshire | InterSystems HealthShare |  |  |  | ◐ |
| [London Care Record](https://onelondon.online/?p=1836) (OneLondon) | London | XDS and XCA; Oracle Health (Cerner) HIEs | ● | ● | ◐ |  |
| [Great North Care Record](https://www.digitalhealth.net/tag/great-north-care-record/) | North East and North Cumbria | Oracle Health (Cerner) HIE |  |  | ◐ |  |
| Yorkshire and Humber Care Record (YHCR) | Yorkshire and Humber | Interweave (NHS-built, FHIR; MHD) | ● |  | ● |  |
| SIDeR | Somerset | MHD and data APIs | ● |  |  |  |
| National Record Locator (NRL) | England | NHS England | ● |  |  |  |
| [National Imaging Registry (NIR)](https://digital.nhs.uk/services/national-imaging-registry) | England (imaging networks) | NHS England (federated, XCA); moving towards private beta |  | ● |  |  |
| NW Genomics (Genomic Clinical Repository) | North West (genomics) | InterSystems Health Connect | ○ | ○ |  | ● |
{:.grid}

Three things stand out:

- **The Centralised Clinical Repository is the most common pattern.** Most shared care records copy data from each
  organisation into one record. Federated exchanges, which ask each source when the record is opened, are fewer.
- **Many regions run more than one pattern side by side,** each added as a need arose: Gall's law again.
- **Regions are starting to join up.** London's local HIEs are linked through a central HIE, Cheshire and
  Merseyside's XDS is linked to Lancashire and South Cumbria's, and the West Midlands has tested exchange between an
  InterSystems record and a Graphnet record. Joining regions is the step the
  [mesh of ROXes](12-EnterpriseIntegrationInfrastructure.md#a-mesh-of-roxes) describes for workflow.

*Platforms and coverage are from ICB, supplier and trade press sources, some several years old, and suppliers'
own figures; regions change supplier (Hampshire and Isle of Wight moved from Graphnet to Orion Health), so check
before relying on any row.*

## Which services use which messaging and workflow pattern

The table above is about sharing documents and data. This one covers the messaging and workflow patterns.

● the pattern is in use.

| Organisation or service | Where | [TIE / Message Broker](12-EnterpriseIntegrationInfrastructure.md#trust-integration-engine-message-broker) | [Topics Broker (Pub/Sub)](12-EnterpriseIntegrationInfrastructure.md#topics-broker-pubsub) | [Regional Orchestration Exchange](12-EnterpriseIntegrationInfrastructure.md#regional-orchestration-exchange) | Notes |
|---|---|:-:|:-:|:-:|---|
| NHS secondary care Trusts | Within each Trust | ● |  |  | Each Trust runs its own TIE, joining its EPR, LIMS, RIS and other systems |
| [Message Exchange for Social Care and Health (MESH)](https://digital.nhs.uk/services/message-exchange-for-social-care-and-health-mesh) | England | ● |  |  | Fewer features than a TIE: it delivers messages and files between mailboxes, but doesn't translate them |
| Multicast Notification Service (MNS) | England |  | ● |  | Tells subscribers that something has happened |
| NW Genomics | North West (genomics) | ● | ● | ● | Combines the broker and topics, and adds workflow from order to result |
{:.grid}

## What is next

Reading the tables against the journey shows where each region is, and what its next step could be:

- **A region on XDS** can add MHD in front of its registry and repository, then a Topics Broker (Pub/Sub), without
  replacing what works.
- **A region with document sharing** can move to data, as a federated HIE over its EHRs' APIs, or a Centralised
  Clinical Repository fed by events.
- **A region with a HIE** can add workflow, as a ROX, so orders and results move between organisations, not only
  records.
- **Regions with ROXes** can join them into a mesh, each delivering locally under its own governance.
- **Everywhere,** the step after that is events: each pattern becomes a source of events, and operational data
  lakes move to the operational plane.

## Earlier guidance: the NHS England Interoperability Handbook

These patterns build on NHS England's [Interoperability Handbook](https://www.england.nhs.uk/wp-content/uploads/2017/03/interoperabilty-handbk.pdf) (2015), whose section 4 describes
architecture patterns for application sharing, document exchange and data sharing. It also says patterns are often
*"evolving over time from simpler to more complex patterns"*, the point of [the journey](#the-journey-evolved-not-designed).

| NHS England Interoperability Handbook (2015) | Health Infrastructure Pattern |
|---|---|
| Hub and spoke (2.4); Message broker (4.2, 4.3) | [Trust Integration Engine](12-EnterpriseIntegrationInfrastructure.md#trust-integration-engine-message-broker); at regional scale, the [Regional Orchestration Exchange](12-EnterpriseIntegrationInfrastructure.md#regional-orchestration-exchange) |
| Shared repository; Registry repository, "an evolution of the shared repository pattern" (4.2) | [Enterprise Document Sharing](18-DocumentAndDataSharingInfrastructure.md#enterprise-document-sharing), with IHE XDS or MHD |
| Store and notify (4.2) | [Topics Broker (Pub/Sub)](12-EnterpriseIntegrationInfrastructure.md#topics-broker-pubsub): a notification with a pointer to the document |
| Point-to-point portal, federated (4.3); Click-through (4.1) | [Federated Health Information Exchange](18-DocumentAndDataSharingInfrastructure.md#federated-the-hie-version-of-xca) |
| Shared repository (4.3) | [Centralised Clinical Repository](18-DocumentAndDataSharingInfrastructure.md#centralised-a-centralised-clinical-repository) |
{:.grid}

What the health infrastructure patterns add is the next steps: FHIR (MHD, IPA), events and topics, orchestration between organisations, and
joining regions together.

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
| **3 and 4. Across communities** (region, national) | **IHE XCA** with **IHE mCSD** | XCA joins communities, such as ICS shared care records, so a query in one reaches the documents held in others, as the [National Imaging Registry](13-APIImplementationPatterns.md#radiology-national-imaging-registry) does for imaging. mCSD is the directory that makes this work at scale: which organisations exist, the services they offer, and the endpoints to reach them ([Chapter 10](10-DirectoryServicesAndRouting.md)) |
{:.grid}

Each level keeps the standards of the level below: XDS documents and LTW messages are still HL7 v2, CDA or FHIR
underneath, and the IHE profiles have FHIR versions too (MHD for XDS, and mCSD is FHIR already). What changes is
the scope. HL7 v2 and FHIR APIs connect systems; IHE XDS and LTW connect organisations; IHE XCA and mCSD connect
communities.

## Further reading

- [Chapter 10: System of Systems](10-DirectoryServicesAndRouting.md#8-system-of-systems-systems-built-from-systems): the
  integration engines that join the systems
- [Chapter 10: Directory Services, Routing and Subscriptions](10-DirectoryServicesAndRouting.md)
- [Chapter 14: Regional Shared Care Records and the Single Patient Record](14-SharedCareRecordsAndSPR.md)
- [North West network map](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory.md#network-map)
