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
