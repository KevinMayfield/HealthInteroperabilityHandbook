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

Regional shared care records show the same journey. These are the examples named in the Handbook; most combine more
than one pattern, and each is still evolving.

| Shared care record or service | Patterns | Notes |
|---|---|---|
| One London | XDS, XCA | Built on IHE XDS ([Handbook, Introduction](../00-Introduction.md)) |
| Lancashire and South Cumbria | XDS, XCA | Built on IHE XDS; NW Genomics reports are planned to be shared through it by XDS and XCA |
| Cheshire and Merseyside | XDS, XCA | Built on IHE XDS |
| Greater Manchester Care Record (GMCR) | Document feed (`MDM_T02`) | Receives cancer reports from NW Genomics as HL7 v2 `MDM_T02` |
| Yorkshire and Humber Care Record (YHCR, Interweave) | MHD, data APIs; federated HIE | Data providers publish `DocumentReference` metadata, and a regional FHIR Aggregator answers each query from all of them ([Handbook, Chapter 11](../11-APIImplementationPatterns.md)) |
| SIDeR (Somerset) | MHD, data APIs | The next generation, adding IHE MHD and data APIs ([Handbook, Introduction](../00-Introduction.md)) |
| National Record Locator (NRL) | Registry, XCA | The national equivalent of a document registry |
| NHS England Multicast Notification Service (MNS) | Message/Topic Broker | National publish-subscribe for events |
| NW Genomics ROX and Genomic Clinical Repository | ROX; Centralised Clinical Repository | Orders and results orchestrated regionally, and copied into a repository fed by events |
{:.grid}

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

