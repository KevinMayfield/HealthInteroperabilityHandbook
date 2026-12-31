# Health Infrastructure Patterns

*A companion book to the [Health Interoperability Handbook](../00-Introduction.md)*

The handbook describes how orders, reports and results move between NHS organisations. This book describes the
infrastructure they move on: the engines, registries, repositories and services that NHS Trusts, regions and
national programmes build, buy and run.

Each pattern names a type of infrastructure and describes it in the same way:

| Section | What it covers |
|---|---|
| **Context** | Where the pattern is found, and what is around it |
| **Problem** | What it solves |
| **Solution** | What it is, in terms of established patterns such as the [Enterprise Integration Patterns](https://www.enterpriseintegrationpatterns.com/) and IHE profiles |
| **Structure** | A diagram, drawn as a [hexagonal architecture](https://alistair.cockburn.us/hexagonal-architecture/) where that helps: the core in the middle, and the ports and adapters that connect it to other systems |
| **Typical flows** | The messages or interactions that go in and come out |
| **Consequences** | What it gives you, and what it costs |
| **Known uses** and **related patterns** | Where it is in use, and which patterns it leads to |

## Earlier guidance: the NHS England Interoperability Handbook

These patterns build on NHS England's [Interoperability Handbook](https://www.england.nhs.uk/wp-content/uploads/2017/03/interoperabilty-handbk.pdf) (2015), whose section 4 describes
architecture patterns for application sharing, document exchange and data sharing. It also says patterns are often
*"evolving over time from simpler to more complex patterns"*, the point of [the journey](#the-journey-evolved-not-designed).

| NHS England Interoperability Handbook (2015) | Pattern in this book |
|---|---|
| Hub and spoke (2.4); Message broker (4.2, 4.3) | [Trust Integration Engine](01-TrustIntegrationEngine.md); at regional scale, the [Regional Orchestration Exchange](04-RegionalOrchestrationExchange.md) |
| Shared repository; Registry repository, "an evolution of the shared repository pattern" (4.2) | [IHE XDS](02-XDSDocumentSharing.md): a Document Registry and Document Repository |
| Store and notify (4.2) | [Message/Topic Broker](02-XDSDocumentSharing.md#notifications-a-messagetopic-broker): a notification with a pointer to the document |
| Point-to-point portal, federated (4.3); Click-through (4.1) | [Federated Health Information Exchange](03-HealthInformationExchange.md#federated-the-hie-version-of-xca) |
| Shared repository (4.3) | [Centralised Clinical Repository](03-HealthInformationExchange.md#centralised-a-centralised-clinical-repository) |
{:.grid}

What this book adds is the next steps: FHIR (MHD, IPA), events and topics, orchestration between organisations, and
joining regions together.

## Patterns

| # | Pattern | Summary |
|---|---|---|
| 1 | [Trust Integration Engine](01-TrustIntegrationEngine.md) | A Message Broker with a Message Store, routing and translation, joining a Trust's systems over HL7 v2 point-to-point channels |
| 2 | [IHE XDS: Cross-Enterprise Document Sharing](02-XDSDocumentSharing.md) | An EDMS logically split into a Document Registry and a Document Repository, with a document feed in (`MDM_T02`, or ITI-41) and a standard API out: documents registered once and fetched when needed. Modernised with MHD (FHIR); across communities, XCA uses Scatter-Gather; notifications through a Message/Topic Broker (DSUB, DSUBm, `MDM_T01`) |
| 3 | [Health Information Exchange](03-HealthInformationExchange.md) | Joining many organisations' records. Part 1: the EHR as a hexagon, in secondary care (HL7 v2 messages; MHD, IPA and QEDm APIs) and NHS primary care (national interfaces; GP Connect and IM1). Part 2: federated (the HIE version of XCA, Scatter-Gather over EHR APIs) or a Centralised Clinical Repository |
| 4 | [Regional Orchestration Exchange](04-RegionalOrchestrationExchange.md) | An evolution of the TIE and the Message/Topic Broker for a region, with a Process Manager; stricter than a TIE, translating between formats, not within them: ADT/PIX, `OML_O21` and events in; `ORU_R01`, events and topic events out. ROXes join into a mesh, each delivering locally |

## The journey: evolved, not designed

The patterns are not alternatives to choose between. Each one grew out of a simpler one that worked, and in doing
so the infrastructure has mirrored what health has done: messages inside organisations first, then documents shared
between them, then data, and now workflow and events across a region.

This is **[Gall's law](https://en.wikipedia.org/wiki/John_Gall_(author)#Gall's_law)** at work: *"A complex system
that works is invariably found to have evolved from a simple system that worked."* A regional exchange designed from
scratch would be unlikely to work; one that grows from TIEs, document registries and brokers that already work has
a far better chance.

![The health infrastructure journey: the Trust Integration Engine, then IHE XDS, MHD and XCA, the Message/Topic Broker, the Health Information Exchange, the Regional Orchestration Exchange, a mesh of ROXes, and next, events everywhere and operational data lakes](../images/infrastructure_journey.svg)

| Step | Pattern | What it adds | What it keeps |
|---|---|---|---|
| 1 | [Trust Integration Engine](01-TrustIntegrationEngine.md) | One connection per system, inside an organisation | — |
| 2 | [IHE XDS](02-XDSDocumentSharing.md) | Documents shared between organisations: a registry and a repository | The TIE's `MDM_T02` feed, as the document feed |
| 2 | [MHD](02-XDSDocumentSharing.md#modernising-xds-mhd-adds-a-fhir-api) and [XCA](02-XDSDocumentSharing.md#across-communities-xca-and-scatter-gather) | FHIR access to the same documents; communities joined | XDS's data model and its registry and repository |
| 2 | [Message/Topic Broker](02-XDSDocumentSharing.md#notifications-a-messagetopic-broker) | Notifications: telling subscribers a document exists | Often an extension of the TIE |
| 3 | [Health Information Exchange](03-HealthInformationExchange.md) | Data, not only documents: federated over EHR APIs, or a Centralised Clinical Repository | XCA's Scatter-Gather, or XDS's repository |
| 4 | [Regional Orchestration Exchange](04-RegionalOrchestrationExchange.md) | Workflow between organisations, with a Process Manager and events | The TIE's routing and translation, and the broker's topics |
| 4 | [A mesh of ROXes](04-RegionalOrchestrationExchange.md#a-mesh-of-roxes) | Regions joined, each delivering locally | Each region's own ROX and governance |
| Next | Events everywhere | With real-time events, operational data lakes move to the operational plane ([Handbook, Chapter 17](../17-DataEngineeringPatterns.md)) | Every pattern above, as sources of events |
{:.grid}

### Which shared care records adopted which pattern

Almost every Integrated Care System in England now runs a shared care record, and together they cover most of the
population: Orion Health reports eight ICSs and more than 12 million people on its platform, and the Greater
Manchester Care Record alone covers about 2.8 million. That reach is why the infrastructure matters: the patterns in
this book are what sit underneath records that clinicians open hundreds of thousands of times a month.

Most records are bought from a small number of suppliers, and each supplier's platform leans to one pattern. Most
regions also combine patterns, so read this as a guide, not a classification.

| Shared care record | Region | Platform | Pattern |
|---|---|---|---|
| [Greater Manchester Care Record (GMCR)](https://graphnethealth.com/knowledge-hub/case-studies/the-greater-manchester-care-record-story) | Greater Manchester, about 2.8 million people | Graphnet CareCentric | Centralised Clinical Repository: data from each organisation combined into one record; also receives NW Genomics cancer reports as `MDM_T02` |
| [Cheshire and Merseyside Shared Care Record](https://www.cheshireandmerseyside.nhs.uk/media/udnh2hsj/ics-dpia-shared-care-record-january-2024-v10.pdf) and Share2Care | Cheshire and Merseyside | Graphnet CareCentric; Share2Care; the Cerner Wirral Health Information Exchange | Three side by side: a Centralised Clinical Repository (Graphnet), IHE XDS (Share2Care, linked to the Lancashire and South Cumbria XDS), and a local HIE |
| [Thames Valley and Surrey Care Records](https://www.digitalhealth.net/2019/03/thames-valley-and-surrey-lhcre-picks-graphnet-for-regional-shared-record/) | Thames Valley and Surrey, about 3.8 million people (2019) | Graphnet CareCentric | Centralised Clinical Repository |
| Kent and Medway Care Record; Shropshire; Staffordshire and Stoke-on-Trent ([Graphnet](https://en.wikipedia.org/wiki/Graphnet)) | Kent and Medway; West Midlands | Graphnet CareCentric | Centralised Clinical Repository |
| [Dorset Care Record](https://news.dorsetcouncil.gov.uk/dorset-care-record/?p=1287) | Dorset (Wessex Care Records) | Orion Health Amadeus | Centralised Clinical Repository: Amadeus is built on a clinical data repository |
| [Care and Health Information Exchange (CHIE)](https://orionhealth.com/uk/media-releases/hampshire-and-the-isle-of-wights-care-and-health-information-exchange-completes-move-to-orion-health-platform/) | Hampshire and Isle of Wight (Wessex Care Records) | Orion Health Amadeus, moved from Graphnet | Centralised Clinical Repository |
| [Connecting Care](https://bnssg.icb.nhs.uk/wp-content/uploads/2023/11/FOI.ICB-2223_017-Final-Response.pdf) | Bristol, North Somerset and South Gloucestershire | Orion Health | Centralised Clinical Repository |
| [Mid and South Essex Shared Care Record](https://www.midandsouthessex.ics.nhs.uk/news/mid-and-south-essex-integrated-care-system-building-new-shared-care-record-with-orion-health/) | Mid and South Essex, about 1.2 million people | Orion Health Amadeus | Centralised Clinical Repository |
| [Cambridgeshire and Peterborough Shared Care Record](https://orionhealth.com/global/knowledge-hub/press-releases/cambridgeshire-and-peterborough-to-build-shared-care-record-with-orion-health/) | Cambridgeshire and Peterborough | Orion Health Amadeus | Centralised Clinical Repository |
| [Devon and Cornwall Care Record](https://healthtechdigital.com/devon-and-cornwall-care-record-goes-live-on-orion-health-platform/) | Devon and Cornwall | Orion Health Amadeus | Centralised Clinical Repository |
| [Collaborative Care Record](https://www.digitalhealth.net/2022/10/west-midlands-integrated-care-system-collaborates-with-intersystems/) | Birmingham and Solihull, Coventry and Warwickshire, Herefordshire and Worcestershire: about 3.2 million people | InterSystems HealthShare | Unified record across three ICSs; tested exchange with a neighbouring Graphnet record |
| [Lincolnshire Care Record](https://lincolnshire.icb.nhs.uk/lcr-staff-hub/) | Lincolnshire | InterSystems HealthShare | Unified record for all ICS providers |
| [London Care Record](https://onelondon.online/?p=1836) (OneLondon) | London and some surrounding areas | Oracle Health (Cerner) Health Information Exchange; IHE XDS and XCA | Both: a network of HIEs (a central OneLondon HIE connected to local HIEs in each ICS), and extensive IHE XDS and XCA |
| [Great North Care Record](https://www.digitalhealth.net/tag/great-north-care-record/) | North East and North Cumbria | Oracle Health (Cerner) Health Information Exchange | Health Information Exchange |
| Yorkshire and Humber Care Record (YHCR) | Yorkshire and Humber | Interweave, an NHS-built FHIR exchange | Federated HIE, with MHD and data APIs: data providers publish `DocumentReference` metadata, and a regional FHIR Aggregator answers each query from all of them ([Handbook, Chapter 11](../11-APIImplementationPatterns.md)) |
| SIDeR | Somerset | — | MHD and data APIs ([Handbook, Introduction](../00-Introduction.md)) |
| Lancashire and South Cumbria Shared Care Record | Lancashire and South Cumbria | IHE XDS (possibly also called Share2Care) | IHE XDS, linked to Cheshire and Merseyside's Share2Care; NW Genomics reports are planned to be shared through it by XDS and XCA |
{:.grid}

National services follow the same patterns: the **National Record Locator (NRL)** is a national document registry,
the **Multicast Notification Service (MNS)** is a national Message/Topic Broker, and the **NW Genomics ROX** and
**Genomic Clinical Repository** are a Regional Orchestration Exchange and a Centralised Clinical Repository fed by
events.

Three things stand out:

- **The Centralised Clinical Repository is the most common pattern.** Most English shared care records copy data
  from each organisation into one record. Federated exchanges, which ask each source when the record is opened, are
  fewer: Interweave in Yorkshire and Humber, and the network of HIEs in London.
- **Many regions run more than one pattern side by side.** Cheshire and Merseyside has a Graphnet repository and an
  XDS (Share2Care); London has Cerner HIEs and XDS and XCA. Each was added as a need arose: Gall's law again.
- **Regions are starting to join up.** London's local HIEs are linked through a central HIE, and the West Midlands
  has tested exchange between an InterSystems record and a Graphnet record. Joining regions is the step the
  [mesh of ROXes](04-RegionalOrchestrationExchange.md#a-mesh-of-roxes) describes for workflow.

*Platforms and coverage are from ICB, supplier and trade press sources, some several years old, and suppliers'
own figures; regions change supplier (Hampshire and Isle of Wight moved from Graphnet to Orion Health), so check
before relying on any row.*

### The hidden infrastructure

One reason this table is hard to compile is that **managers and projects describe products, not infrastructure**.
A shared care record is announced by the name of the record and the supplier of the viewer, and the registries,
repositories, exchanges, feeds and APIs underneath are rarely written down.

![The hidden infrastructure as an iceberg: above the waterline, the shared care record's name, supplier and viewer, as described in strategies, business cases and books; below it, Cerner HIEs, IHE XDS registries and repositories, XCA gateways, FHIR APIs, Master Patient Indexes, a Graphnet repository, Trust Integration Engines, brokers, feeds, links between regions and data sharing agreements](../images/hidden_infrastructure.svg)

London shows how much can be missed. *An Introduction to Digital Healthcare in the NHS* (third edition) describes
One London in terms of IHE XDS, and does not mention the Cerner Health Information Exchanges that clinicians across
London use, which probably rely on Cerner's own FHIR APIs. Both are true, and both matter: one region, two patterns,
and only one of them visible in the description.

This is the **hidden infrastructure of the NHS**. It is shared, long-lived and critical, yet it appears in few
strategies, business cases or books, so each new project risks building it again. Naming it in patterns, as this
book does, is a first step to seeing what already exists, and what could be reused or joined.


### What is next

Reading the table against the journey shows where each region is, and what its next step could be:

- **A region on XDS** can add MHD in front of its registry and repository, then a Message/Topic Broker, without
  replacing what works.
- **A region with document sharing** can move to data, as a federated HIE over its EHRs' APIs, or a Centralised
  Clinical Repository fed by events.
- **A region with a HIE** can add workflow, as a ROX, so orders and results move between organisations, not only
  records.
- **Regions with ROXes** can join them into a mesh, each delivering locally under its own governance.
- **Everywhere,** the step after that is events: each pattern becomes a source of events, and operational data
  lakes move to the operational plane.

