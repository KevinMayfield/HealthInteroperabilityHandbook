# Health Infrastructure Patterns

*The end of Part 3 of the Health Interoperability Handbook. Also called **Health Software Distribution Patterns**:
the infrastructure across which health software and its data are distributed.*

## The hidden infrastructure

Managers and projects describe **products, not infrastructure**. A shared care record is announced by its name and
its supplier, and perhaps one standard it uses. The registries, repositories, exchanges, feeds and APIs underneath,
and how they join to the systems around them, are rarely written down, even in books on NHS digital health.

![The hidden infrastructure as an iceberg: above the waterline, the shared care record and its supplier, as described in strategies, business cases and books; below it, Health Information Exchanges, IHE XDS registries and repositories, XCA gateways, FHIR APIs, Master Patient Indexes, clinical repositories, Trust Integration Engines, brokers, feeds, links between regions and data sharing agreements](../images/hidden_infrastructure.svg)

Yet most regions run several patterns side by side, each added when it was needed: a document registry next to a
clinical repository, a supplier's exchange next to an IHE one. A description that names only the product, or only
one of its patterns, leaves the rest out of sight.

This is the **hidden infrastructure of the NHS**. It is shared, long-lived and critical, yet it appears in few
strategies, business cases or books, so each new project risks building it again. Naming it in patterns is a first
step to seeing what already exists, and what could be reused or joined.

## What these patterns bring together

Each pattern is a type of infrastructure that NHS Trusts, regions and national programmes build, buy and run, and
each brings together patterns described earlier in the handbook:

- the Enterprise Integration Patterns of [Chapter 6](../06-ImplementationPatterns.md), such as the Message Broker,
  Message Translator, Scatter-Gather and Process Manager;
- the events, messages and topics of [Chapter 8](../08-EventNotifications.md);
- the directories, routing and subscriptions of [Chapter 9](../09-DirectoryServicesAndRouting.md);
- the document and data APIs of [Chapter 11](../11-APIImplementationPatterns.md);
- and the shared care records and repositories of [Chapters 12](../12-SharedCareRecordsAndSPR.md) and
  [13](../13-GenomicClinicalRepository.md).

For a non-technical view of where each one sits, see
[Chapter 2](../02-DistributedIntegrationPatterns.md#infrastructure-products-at-each-level).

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

## Patterns

| # | Pattern | Summary |
|---|---|---|
| 1 | [Trust Integration Engine](01-TrustIntegrationEngine.md) | A Message Broker with a Message Store, routing and translation, joining a Trust's systems over HL7 v2 point-to-point channels |
| 2 | [Document Registry and Repository](02-DocumentRegistryAndRepository.md) | An EDMS logically split into a Document Registry and a Document Repository, with a document feed in (`MDM_T02`, ITI-41 or ITI-65) and a standard API out: documents registered once and fetched when needed. Implemented with IHE XDS (SOAP), MHD (FHIR), or both |
| 3 | [Cross-Community Document Sharing](03-CrossCommunityDocumentSharing.md) | Registries and repositories in different communities joined with Scatter-Gather, so a consumer asks once: IHE XCA (SOAP), MHD (FHIR), or both |
| 4 | [Message/Topic Broker](04-MessageTopicBroker.md) | Tells every interested system that something has happened: topics (DSUB, DSUBm) or messages (`MDM_T01`); often an extension of the TIE |
| 5 | [Health Information Exchange](05-HealthInformationExchange.md) | Joining many organisations' records. Part 1: the EHR as a hexagon, in secondary care (HL7 v2 messages; MHD, IPA and QEDm APIs) and NHS primary care (national interfaces; GP Connect and IM1). Part 2: a Master Patient Index; federated (Scatter-Gather over EHR APIs) or a Centralised Clinical Repository |
| 6 | [Regional Orchestration Exchange](06-RegionalOrchestrationExchange.md) | An evolution of the TIE and the Message/Topic Broker for a region, with a Process Manager; stricter than a TIE, translating between formats, not within them: ADT/PIX, `OML_O21` and events in; `ORU_R01`, events and topic events out. ROXes join into a mesh, each delivering locally |

## The journey: evolved, not designed

The patterns are not alternatives to choose between. Each grew from one or more simpler patterns that worked, and
in doing so the infrastructure has mirrored what health has done: messages inside organisations first, then
documents shared between them, then data, and now workflow and events across a region. It is a graph, not a line:
the Message/Topic Broker can grow from the TIE, from XDS, or both; the ROX grows from the TIE and the broker; a
Centralised Clinical Repository grows from XDS's repository.

This is **[Gall's law](https://en.wikipedia.org/wiki/John_Gall_(author)#Gall's_law)** at work: *"A complex system
that works is invariably found to have evolved from a simple system that worked."* A regional exchange designed from
scratch would be unlikely to work; one that grows from TIEs, document registries and brokers that already work has
a far better chance.

![The health infrastructure journey as a graph over time: the Trust Integration Engine in the 1990s; IHE XDS and XCA in the 2000s; MHD, the Message/Topic Broker, the Centralised Clinical Repository and the federated HIE in the 2010s; the Regional Orchestration Exchange and a mesh of ROXes in the 2020s; and next, events everywhere. Arrows show which patterns each grew from](../images/infrastructure_journey.svg)

| Pattern | Grows from | What it adds |
|---|---|---|
| 1. [Trust Integration Engine](01-TrustIntegrationEngine.md) | — | One connection per system, inside an organisation |
| 2. [Document Registry and Repository](02-DocumentRegistryAndRepository.md) | The TIE's `MDM_T02` feed, as the document feed | Documents shared between organisations: a registry and a repository; first with XDS, then with MHD's FHIR API |
| 3. [Cross-Community Document Sharing](03-CrossCommunityDocumentSharing.md) | Document Registries and Repositories, one per community | Communities joined, with Scatter-Gather |
| 4. [Message/Topic Broker](04-MessageTopicBroker.md) | The TIE, the Document Registry and Repository, or both | Notifications: telling subscribers that something exists or has happened |
| 5. [Health Information Exchange](05-HealthInformationExchange.md) | Cross-community Scatter-Gather (federated), or the document repository (centralised) | Data, not only documents |
| 6. [Regional Orchestration Exchange](06-RegionalOrchestrationExchange.md) | The TIE and the Message/Topic Broker | Workflow between organisations, with a Process Manager and events |
| 6. [A mesh of ROXes](06-RegionalOrchestrationExchange.md#a-mesh-of-roxes) | Each region's own ROX | Regions joined, each delivering locally |
| Next: events everywhere | Every pattern above, as sources of events | With real-time events, operational data lakes move to the operational plane ([Handbook, Chapter 17](../17-DataEngineeringPatterns.md)) |
{:.grid}

## Which shared care records adopted which pattern

Almost every Integrated Care System in England now runs a shared care record, and together they cover most of the
population: Orion Health reports eight ICSs and more than 12 million people on its platform, the Greater Manchester
Care Record covers about 2.8 million, and the West Midlands Collaborative Care Record about 3.2 million. That reach
is why the infrastructure matters.

● the pattern is in use; ◐ in use, but how it is built is not confirmed.

| Shared care record or service | Region | Platform | [Document Registry and Repository](02-DocumentRegistryAndRepository.md) | [Cross-Community Document Sharing](03-CrossCommunityDocumentSharing.md) | [Federated HIE](05-HealthInformationExchange.md#federated-the-hie-version-of-xca) | [Centralised Clinical Repository](05-HealthInformationExchange.md#centralised-a-centralised-clinical-repository) | [Message/Topic Broker](04-MessageTopicBroker.md) | [ROX](06-RegionalOrchestrationExchange.md) |
|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|
| [Greater Manchester Care Record](https://graphnethealth.com/knowledge-hub/case-studies/the-greater-manchester-care-record-story) | Greater Manchester | Graphnet |  |  |  | ● |  |  |
| [Cheshire and Merseyside Shared Care Record](https://www.cheshireandmerseyside.nhs.uk/media/udnh2hsj/ics-dpia-shared-care-record-january-2024-v10.pdf); Share2Care | Cheshire and Merseyside | Graphnet; Share2Care (XDS); Cerner Wirral HIE | ● | ● | ◐ | ● |  |  |
| Lancashire and South Cumbria Shared Care Record | Lancashire and South Cumbria | XDS, linked to Share2Care | ● | ● |  |  |  |  |
| [Thames Valley and Surrey Care Records](https://www.digitalhealth.net/2019/03/thames-valley-and-surrey-lhcre-picks-graphnet-for-regional-shared-record/) | Thames Valley and Surrey | Graphnet |  |  |  | ● |  |  |
| Kent and Medway; Shropshire; Staffordshire and Stoke-on-Trent ([Graphnet](https://en.wikipedia.org/wiki/Graphnet)) | South East; West Midlands | Graphnet |  |  |  | ● |  |  |
| [Dorset Care Record](https://news.dorsetcouncil.gov.uk/dorset-care-record/?p=1287) | Dorset | Orion Health |  |  |  | ● |  |  |
| [Care and Health Information Exchange (CHIE)](https://orionhealth.com/uk/media-releases/hampshire-and-the-isle-of-wights-care-and-health-information-exchange-completes-move-to-orion-health-platform/) | Hampshire and Isle of Wight | Orion Health (moved from Graphnet) |  |  |  | ● |  |  |
| [Connecting Care](https://bnssg.icb.nhs.uk/wp-content/uploads/2023/11/FOI.ICB-2223_017-Final-Response.pdf) | Bristol, North Somerset and South Gloucestershire | Orion Health |  |  |  | ● |  |  |
| [Mid and South Essex Shared Care Record](https://www.midandsouthessex.ics.nhs.uk/news/mid-and-south-essex-integrated-care-system-building-new-shared-care-record-with-orion-health/) | Mid and South Essex | Orion Health |  |  |  | ● |  |  |
| [Cambridgeshire and Peterborough Shared Care Record](https://orionhealth.com/global/knowledge-hub/press-releases/cambridgeshire-and-peterborough-to-build-shared-care-record-with-orion-health/) | Cambridgeshire and Peterborough | Orion Health |  |  |  | ● |  |  |
| [Devon and Cornwall Care Record](https://healthtechdigital.com/devon-and-cornwall-care-record-goes-live-on-orion-health-platform/) | Devon and Cornwall | Orion Health |  |  |  | ● |  |  |
| [Collaborative Care Record](https://www.digitalhealth.net/2022/10/west-midlands-integrated-care-system-collaborates-with-intersystems/) | Birmingham and Solihull, Coventry and Warwickshire, Herefordshire and Worcestershire | InterSystems HealthShare |  |  |  | ◐ |  |  |
| [Lincolnshire Care Record](https://lincolnshire.icb.nhs.uk/lcr-staff-hub/) | Lincolnshire | InterSystems HealthShare |  |  |  | ◐ |  |  |
| [London Care Record](https://onelondon.online/?p=1836) (OneLondon) | London | XDS and XCA; Oracle Health (Cerner) HIEs | ● | ● | ◐ |  |  |  |
| [Great North Care Record](https://www.digitalhealth.net/tag/great-north-care-record/) | North East and North Cumbria | Oracle Health (Cerner) HIE |  |  | ◐ |  |  |  |
| Yorkshire and Humber Care Record (YHCR) | Yorkshire and Humber | Interweave (NHS-built, FHIR; MHD) | ● |  | ● |  |  |  |
| SIDeR | Somerset | MHD and data APIs | ● |  |  |  |  |  |
| National Record Locator (NRL) | England | NHS England | ● |  |  |  |  |  |
| Multicast Notification Service (MNS) | England | NHS England |  |  |  |  | ● |  |
| NW Genomics ROX and Genomic Clinical Repository | North West (genomics) | InterSystems Health Connect |  |  |  | ● | ● | ● |
{:.grid}

Three things stand out:

- **The Centralised Clinical Repository is the most common pattern.** Most shared care records copy data from each
  organisation into one record. Federated exchanges, which ask each source when the record is opened, are fewer.
- **Many regions run more than one pattern side by side,** each added as a need arose: Gall's law again.
- **Regions are starting to join up.** London's local HIEs are linked through a central HIE, Cheshire and
  Merseyside's XDS is linked to Lancashire and South Cumbria's, and the West Midlands has tested exchange between an
  InterSystems record and a Graphnet record. Joining regions is the step the
  [mesh of ROXes](06-RegionalOrchestrationExchange.md#a-mesh-of-roxes) describes for workflow.

*Platforms and coverage are from ICB, supplier and trade press sources, some several years old, and suppliers'
own figures; regions change supplier (Hampshire and Isle of Wight moved from Graphnet to Orion Health), so check
before relying on any row.*

## What is next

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

## Earlier guidance: the NHS England Interoperability Handbook

These patterns build on NHS England's [Interoperability Handbook](https://www.england.nhs.uk/wp-content/uploads/2017/03/interoperabilty-handbk.pdf) (2015), whose section 4 describes
architecture patterns for application sharing, document exchange and data sharing. It also says patterns are often
*"evolving over time from simpler to more complex patterns"*, the point of [the journey](#the-journey-evolved-not-designed).

| NHS England Interoperability Handbook (2015) | Pattern in this book |
|---|---|
| Hub and spoke (2.4); Message broker (4.2, 4.3) | [Trust Integration Engine](01-TrustIntegrationEngine.md); at regional scale, the [Regional Orchestration Exchange](06-RegionalOrchestrationExchange.md) |
| Shared repository; Registry repository, "an evolution of the shared repository pattern" (4.2) | [Document Registry and Repository](02-DocumentRegistryAndRepository.md), with IHE XDS or MHD |
| Store and notify (4.2) | [Message/Topic Broker](04-MessageTopicBroker.md): a notification with a pointer to the document |
| Point-to-point portal, federated (4.3); Click-through (4.1) | [Federated Health Information Exchange](05-HealthInformationExchange.md#federated-the-hie-version-of-xca) |
| Shared repository (4.3) | [Centralised Clinical Repository](05-HealthInformationExchange.md#centralised-a-centralised-clinical-repository) |
{:.grid}

What this book adds is the next steps: FHIR (MHD, IPA), events and topics, orchestration between organisations, and
joining regions together.

