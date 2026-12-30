# A Genomic Clinical Repository: The Rail Yard

Beside every busy junction on a Victorian railway there was a yard. Trains
passing through left wagons in its sidings, and later trains picked them up
again. Goods that arrived on one train could leave on another, coupled to
whatever was going the same way.

The diagnostic network has a yard too. Every order and every report that
passes through the network leaves a copy there. We call it the **Genomic
Clinical Repository**. Technically it is a FHIR Repository, the **Regional
Genomic Data Repository**.

This chapter explains what the yard holds, how later trains pick up wagons
from it to build a fuller report (**message enrichment**), how people and
systems can look inside it (the **REST API**), and why it is an operational
repository and not an analytics platform.

> **Railway analogy:** [Chapter 1: Depots and yards: where the UGR fits](01-DiagnosticRailNetwork.md#depots-and-yards-where-the-ugr-fits)

## Every train leaves a copy in the yard

The Regional Orchestration Exchange (ROX) appears on the network twice, as two
switches ([Chapter 6](06-ImplementationPatterns.md), and the
[network map](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory.md#network-map)):

- the **Order Switch**, which sends each order to the right laboratory;
- the **Results Switch**, which sends each report back to whoever asked for it.

Each switch copies every train that passes it into the yard. Nothing is
taken off the running line to do this: the original train carries on to its
destination, and the copy goes into a siding. Over time the yard builds up
the whole story of each test request, from many separate trains.

| Train passing a switch | What is left in the yard |
|---|---|
| An order from a hospital (Order Switch) | The request: who the patient is, what test, who asked for it |
| A sub-order or work order from the laboratory (Order Switch) | Work sent on to another laboratory, an analyser or an analysis service |
| A result from an analyser or analysis service (Results Switch) | Structured results, such as a Cepheid BCR-ABL1 result or the reportable variants from Omics DSS |
| A report from the laboratory (Results Switch) | The authorised report, usually with its PDF |

The wagons are sorted in the yard by the labels they already carry: the
patient, the order number and the specimen. That is how wagons from different
trains, arriving days apart, are known to belong together.

So the patient's **genomic record** is **assembled during the pathway**, one train at a
time, not gathered up at the end. By the time the laboratory issues its
report, the yard already holds the order, the work sent to other laboratories
and analysers, the specimens and the structured results. No single train ever
carried all of that; the yard is the only place it comes together.

It is a genomic record, not the complete patient record. The yard only holds
what travels on this network: genomic orders, the work behind them, and the
results and reports that come back. The rest of the patient's record stays in
the Trust EPRs, shared care records and the Single Patient Record.

## Picking up wagons: message enrichment

Enrichment is what makes that assembled genomic record useful to the train that
leaves. Laboratory systems are good at writing a report, but most cannot send
the structured results alongside it. Analysers and analysis services are the
opposite: they produce structured results, but no report. Both have already
left their wagons in the yard as the pathway went on, so the yard can bring
the two together.

When a report train passes the Results Switch, the ROX checks the yard for
wagons that belong to the same order, and couples them on. The train that
leaves the switch carries both the report and the structured results.

```mermaid
graph LR

    subgraph Earlier[Earlier trains]
        Cepheid["Cepheid<br/>analyser result"]
        Omics["Omics DSS<br/>reportable variants"]
    end

    Yard[("Rail yard<br/>Genomic Clinical<br/>Repository")]

    iGene["iGene<br/>attested report<br/>(PDF)"]

    Switch{{"Results Switch<br/>couple on wagons<br/>for the same order"}}

    subgraph Out[Enriched report train]
        MRD["MRD report<br/>PDF + Cepheid result"]
        GR["Genomic Report<br/>PDF + variants"]
    end

    Dest["Hospital, UGR,<br/>shared care record"]

    Cepheid -.-> |"copy left in siding"| Yard
    Omics -.-> |"copy left in siding"| Yard
    iGene --> |"report train"| Switch
    Yard --> |"wagons picked up"| Switch
    Switch --> MRD
    Switch --> GR
    MRD --> Dest
    GR --> Dest

    classDef yard fill:#FFE6CC;
    classDef out fill:#D5E8D4;
    class Yard yard
    class MRD,GR out
```

*Structured results arrive first and wait in the yard. When the authorised
report passes the Results Switch, the matching wagons are coupled on and
travel with it.*

Two examples from the North West:

- **Measurable residual disease (MRD) monitoring.** The Cepheid GeneXpert
  analyser measures BCR-ABL1, and its result is left in the yard. When iGene
  sends the MRD report, the Cepheid result is coupled on. The hospital
  receives one report: the PDF that the clinical scientist signed, plus the
  structured result that can be charted over time.
- **Genomic reports.** Omics DSS returns the reportable variants, which are
  left in the yard. When iGene sends the Genomic Report, the variants are
  coupled on. The hospital, the Unified Genomic Record (UGR) and shared care
  records receive the PDF plus the structured variants, ready for decision
  support.

### The report is still the attested report

Reports from iGene go through **clinical assurance** before they leave the
laboratory: a Genomic Clinical Scientist reviews and authorises them. The
signed report, and its PDF, is the clinical record.

Enrichment doesn't change that. The wagons coupled on are structured copies
of the results the report was written from, for the same order. The
narrative, the conclusion and the PDF are not touched, and nothing is added
that the clinical scientist didn't review. If no matching wagons are found,
the report travels on as it arrived.

The technical detail, including the identifiers used to match the wagons and
how the result is carried in HL7 v2 and FHIR, is in
[Chapter 6: Message enrichment](06-ImplementationPatterns.md#5-message-enrichment-narrative-and-structured-results-in-one-report).

## Looking in the yard: the REST API

The yard is not only used by the ROX. Authorised systems can look inside it
through a **FHIR REST API**, which follows the
[HL7 Europe / IHE Euridice EU Health Data API](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/index.html).
The Health Data API offers the same data in two ways:

| Access | What the caller gets | Typical use |
|---|---|---|
| **Resource access** (IHE QEDm, HL7 IPA) | Individual, current records: orders (`ServiceRequest`), reports (`DiagnosticReport`), results and variants (`Observation`), specimens (`Specimen`) | A system that needs the data itself, for example to chart results or support a decision |
| **Document access** (IHE MHD) | The attested report as a whole document: the PDF, or a FHIR Document | A clinician, or a shared care record, that needs the report as it was signed |

The repository is an off-the-shelf FHIR server, so it supports the standard
FHIR search. Queries can be combined, filtered and joined, for example:

| Question | Example query |
|---|---|
| All genomic reports for a patient | `DiagnosticReport?patient.identifier=https://fhir.nhs.uk/Id/nhs-number\|9449305552` |
| Everything about one test request | `ServiceRequest?identifier=<order number>&_revinclude=DiagnosticReport:based-on` |
| A report with its structured results | `DiagnosticReport?identifier=<report id>&_include=DiagnosticReport:result` |
| Results of one kind over time, for charting | `Observation?patient=<id>&code=<LOINC code>&_sort=date` |
| Work waiting at a laboratory | `ServiceRequest?performer:identifier=<laboratory>&status=active` |
| What changed since the last check | `DiagnosticReport?_lastUpdated=gt2026-12-01` |
| Reports as documents | `DocumentReference?patient=<id>` (IHE MHD ITI-67) |

Some of these are already used on the network. Data Engineering picks up work
from the repository with a query like the "work waiting" one above, and stores
results back in it, instead of each system needing a separate interface to the
laboratory.

Because the API follows the EU Health Data API, it is also close to how NHS
England's Single Patient Record (SPR) is being built: a document API (the
National Record Locator, NRL) alongside a data API (the Patient Data Manager,
PDM). See [Chapter 4](04-CancerPathwaysAndStandards.md) for that comparison.

### More depth than the Patient Data Manager

The API looks like PDM, but what it holds can go much deeper. PDM is a
national depot: it receives copies of the **finished results** that services
send to it, such as laboratory results from the Pathology FHIR API and genomic
results from UGR Phase 2. The Genomic Clinical Repository sits on the running
line itself, so it sees every train along the way, not just the last one.

| | Genomic Clinical Repository (regional yard) | Patient Data Manager (national depot, SPR) |
|---|---|---|
| **Where it sits** | Beside the switches, on the running line | At the end of the line, receiving copies |
| **Orders** | The original order, sub-orders and work orders, linked to each other | Not the focus: results, not the requests behind them |
| **Progress** | Where each order is, and which laboratory or service is working on it | Only what has been reported |
| **Results** | Analyser results, reportable variants and the reports built from them, linked to the order and specimen | The results sent to it, as published |
| **Genomic detail** | The full detail the region's model carries (the NW Genomics IG) | What the national model carries, which is still developing |
| **Used for** | Running the work (Data Engineering picks up work from it) as well as sharing | Sharing the record across England |

So the two fit together. The yard feeds the depot: the enriched reports that
leave the Results Switch are what the UGR and PDM receive. But a question such
as "what orders for this patient are still in progress, and where?" can only
be answered by the yard.

### Open to anyone caring for the patient, not just the pathway

The messaging described in the rest of this handbook is a **closed loop**.
Each train runs between known stations: the clinician who ordered the test,
the laboratories that did the work, and the clinicians further along the
pathway who are sent a copy. If you are not on that train's route, the report
never reaches you.

The yard works differently. **Any practitioner with a legitimate reason to
see the patient's data can look in the yard**, whether or not they were on
the pathway that produced it. For example:

- a clinician in another Trust who takes over the patient's care, and needs
  the earlier genomic results;
- a clinician in a different specialty, such as a pharmacist checking
  pharmacogenomic results before prescribing, who never ordered the test;
- a clinician seeing the patient urgently, who needs to know whether a
  genomic test is already in progress before ordering another.

| | Messaging (the running line) | The yard (REST API) |
|---|---|---|
| **Who gets the data** | The clinicians on the pathway: the requester, and any copy recipients | Any practitioner with a legitimate reason to access the patient's data |
| **How** | Pushed to them when the report is issued | Looked up when they need it |
| **Who decides** | The sender, by routing the train | Access rules: the practitioner's role, their relationship with the patient, and consent |

Because the yard is open more widely, its access is controlled more tightly
than a closed loop needs to be: OAuth2 authorisation, scopes, audit logging of
every look-up, and patient consent, as described in
[Chapter 15: Security Considerations](15-SecurityConsiderations.md).

## Trains in, queries on the wagons

Seen from above, the arrangement is simple. **Trains come in, and queries
look at the wagons.**

### Trains into the yard

![Trains into the yard: message trains, in FHIR or HL7 v2, arrive at the Regional Orchestration Exchange FHIR Server, which sends each train on to the laboratory or hospital as before and unloads a copy of its wagons into the Regional Genomic Data Repository, where they are sorted by patient, order and specimen; the FHIR Server and the repository each have an inventory, a CapabilityStatement](images/trains_into_the_yard.svg)

- **Trains come in through one way in.** Orders, results and reports arrive
  as message trains, in FHIR or HL7 v2, at the **Regional Orchestration Exchange
  FHIR Server**. It does two things with each train: it sends the train on to
  the laboratory or hospital it was going to, exactly as before, and it
  **unloads a copy of every wagon into the yard**.
- **The yard keeps the wagons, not the trains.** The **Regional Genomic Data
  Repository** holds the wagons sorted by their labels (patient, order and
  specimen), however many trains they came on and however many days apart.

### Queries on the wagons

![Queries on the wagons: Data Engineering and the ROX query the Regional Genomic Data Repository directly (work waiting, results for an order); the Regional Genomic Document API is drawn from the repository, and clinical systems, shared care records and portals find and fetch documents through it (ITI-67, ITI-68), signposted by the National Record Locator; in future the Regional Genomic Data API, also drawn from the repository, lets systems outside the network query the wagons themselves; each has an inventory, a CapabilityStatement](images/queries_on_the_wagons.svg)

- **Inside, the yard is queried directly.** The yard is internal: only the
  ROX and Data Engineering work in it directly, picking up work that is
  waiting and the results for an order.
- **Everyone else queries a yard built for them.** Clinical systems, shared
  care records and portals don't walk into the main yard. They query the
  **Regional Genomic Document API**, a second, external yard drawn from the
  first, which holds each report as its label (the metadata) and the signed
  PDF. They find the reports for a patient, then fetch the one they need. The
  National Record Locator signposts the way to it. In future a third yard, the
  **Regional Genomic Data API**, will let systems outside the network query the
  wagons themselves (results, variants and orders in progress), following the
  EU Health Data API.
- **Each yard publishes an inventory.** Before anyone queries a yard, they
  need to know what is in it. That inventory is the CapabilityStatement,
  described next.

For leaders, the point is that **sending and asking are separated**. Trains
keep running between the stations on their routes, as they always have. The
yards add a second way to use the same data: anyone with a legitimate reason
can ask what is there, without a new train having to be sent to them.

## The yard's inventory: CapabilityStatement

Anyone coming to the yard first wants to know what is in the sidings: which
kinds of wagon, and what each one may carry. In FHIR that inventory is a
**CapabilityStatement**. It lists the resources a server holds and, for each,
the **profiles** their content conforms to: here the profiles of the
[NW Genomics IG](https://nw-gmsa.github.io/), such as `GenomicTestOrder` for a
`ServiceRequest`, or `Variant` and `LaboratoryAnalyteResult` for an
`Observation`.

So a CapabilityStatement describes **the content of the wagons, not the
trains**. It says what a `DiagnosticReport` in the yard contains and how it can
be found again (its search parameters, and what can be included with it), not
how it got there. The trains themselves, the FHIR Messages, appear in a
CapabilityStatement only by name: each `supportedMessage` points to a
`MessageDefinition`, which says which wagons that train carries.

A CapabilityStatement also says something about the API: which interactions
(read, search, create) and operations each resource supports, and the
security used. But it is a summary. The API itself, with its paths, headers,
error responses and worked examples, is better described with the
[OpenAPI](https://www.openapis.org/) standard, which developers' tools read
directly. The two work together: the CapabilityStatement says what is in the
yard, the OpenAPI definition says how to drive the API that reaches it.

The first step covers the FHIR systems on the network: the yard itself, for
internal use; the facades other systems use, one for documents now and one for
resources in future; and the ROX's own FHIR Server. The CapabilityStatements are held in the RIE-SourceCode repository
(`network/`), alongside the network GraphDefinition and Endpoints, and copies
are published in the [NW Genomics IG](https://nw-gmsa.github.io/en/artifacts.html):

| CapabilityStatement | Describes | Builds on |
|---|---|---|
| **Regional Genomic Data Repository, internal** (`CapabilityStatement-RegionalGenomicDataRepository.json`) | The yard itself, an internal system: the resources the switches copy into it (patients, orders, specimens, tasks, results, reports, documents), the profiles each conforms to, and the searches the network relies on, such as the "work waiting" query. It is used by the ROX and Data Engineering; other systems reach it through facades | None: for the network's own use |
| **Regional Genomic Data API, external (future)** (`CapabilityStatement-HealthDataAPI.json`) | A future read only FHIR facade to the repository for resources, so that systems outside the network can query the wagons: patients, results, variants, reports and encounters as the EU Health Data API expects, plus the regional depth (orders still in progress, specimens). Authorised with IHE IUA (SMART Backend Services), audited with IHE BALP, with the audit trail searchable with ITI-81 (`GET /AuditEvent`). A statement of requirements (`kind` = `requirements`), as it is not built yet | [HL7 Europe Health Data API](https://hl7.eu/fhir/health-data-api/1.0.0-ballot/en/) Resource Access Provider (`EEHRxF-ResourceAccessProvider`) |
| **Regional Genomic Document API** (`CapabilityStatement-RegionalGenomicDocumentAPI.json`) | A FHIR facade to the repository for documents, as an IHE MHD Document Responder: Find Document References [ITI-67] (`DocumentReference` search) and Retrieve Document [ITI-68] (the `Binary` the `DocumentReference` points to, the report PDF or a FHIR Document). The same `DocumentReference`s are published to the National Record Locator, so a pointer found in NRL is retrieved here. To meet the EU Health Data API it also offers patient search (IHE PDQm ITI-78). Access is authorised with IHE IUA (SMART Backend Services) and audited with IHE BALP, and the audit trail can be searched with IHE ATNA Retrieve ATNA Audit Event [ITI-81] (`GET /AuditEvent`) | IHE MHD Document Responder, and [HL7 Europe Health Data API](https://hl7.eu/fhir/health-data-api/1.0.0-ballot/en/) Document Access Provider (`EEHRxF-DocumentAccessProvider`) |
| **Regional Orchestration Exchange FHIR Server** (`CapabilityStatement-RegionalIntegrationEngine.json`) | The ROX's own FHIR interface, an external interface for incoming data: the FHIR Messages it accepts and sends through `$process-message` (laboratory orders, unsolicited observations, acknowledgements), which also unmarshals each incoming message into the repository, `$validate`, the message queue, and audit events (IHE ATNA Retrieve ATNA Audit Event [ITI-81]) | NW Genomics IG `RegionalIntegrationEngine` |

The repository is internal. External interfaces stand in front of it: one for
data coming in, and facades for queries going out (one now, one in future):

- **Incoming data: the Regional Orchestration Exchange FHIR Server.** Trains arrive
  as FHIR Messages at `$process-message`, the FHIR equivalent of the ROX's HL7
  v2 messaging. As well as switching each message on, `$process-message`
  **unmarshals** it into the repository: the wagons are taken off the train
  (the resources out of the message `Bundle`) and stored individually, matched
  on their identifiers to the patient, order and specimen already in the yard.
  HL7 v2 messages are converted to the same FHIR Messages and stored the same
  way.
- **Outgoing documents: the Regional Genomic Document API.** Other systems,
  and consumers following a National Record Locator pointer, find and retrieve
  reports through this FHIR facade (IHE MHD ITI-67 and ITI-68), not from the
  repository directly.
- **Outgoing resources, in future: the Regional Genomic Data API.** A second
  FHIR facade, following the EU Health Data API, will let systems outside the
  network query the wagons themselves: results, variants, reports and orders
  still in progress.

Inside, only the ROX and Data Engineering (picking up work and storing
results) use the repository itself.

```mermaid
graph LR

    subgraph Senders[Incoming: trains]
        V2["Order Placers and laboratories<br/>(HL7 v2 messages)"]
        FM["Order Placers and laboratories<br/>(FHIR Messages)"]
    end

    subgraph ROX[Regional Orchestration Exchange]
        V2In["HL7 v2 messaging<br/>(converted to FHIR Messages)"]
        FHIRServer["Regional Orchestration Exchange<br/>FHIR Server<br/><i>$process-message</i>"]
    end

    subgraph Internal[Internal]
        Repo[("Regional Genomic<br/>Data Repository<br/>(the yard: wagons)")]
        Labs["Data Engineering<br/>(picks up work)"]
    end

    DocAPI["Regional Genomic<br/>Document API<br/>(IHE MHD facade)"]
    DataAPI["Regional Genomic<br/>Data API<br/>(future: EU Health Data API)"]

    subgraph Consumers[Outgoing: documents]
        Cons["Clinical systems,<br/>shared care records,<br/>portals"]
        NRL["National Record<br/>Locator (NRL)"]
    end

    Outside["Systems outside<br/>the network (future)"]

    V2 --> |"HL7 v2"| V2In
    FM --> |"FHIR Message"| FHIRServer
    V2In --> FHIRServer
    FHIRServer --> |"unmarshal:<br/>wagons stored"| Repo
    FHIRServer -.-> |"switched on<br/>(Order and Results Switches)"| Out["Laboratories,<br/>NHS Trusts"]
    Labs <--> |"FHIR REST"| Repo
    DocAPI --> |"facade"| Repo
    Cons --> |"ITI-67 find<br/>ITI-68 retrieve"| DocAPI
    Repo -.-> |"DocumentReference pointers<br/>(published by the ROX)"| NRL
    NRL -.-> |"pointer leads to"| DocAPI
    DataAPI -.-> |"facade (future)"| Repo
    Outside -.-> |"resource queries<br/>(future)"| DataAPI

    classDef external fill:#DAE8FC;
    classDef internal fill:#FFE6CC;
    class FHIRServer,DocAPI external
    classDef future fill:#F2F6FB,stroke:#8a8f94,stroke-dasharray: 5 4,color:#55636e;
    class Repo,Labs internal
    class DataAPI,Outside future
```

*The external interfaces (blue) each have their own CapabilityStatement; so
does the internal repository (orange). The FHIR Server describes the trains it
accepts; the repository describes the wagons it holds; the Document API
describes how documents are found and fetched. The future Regional Genomic Data
API (dashed) will describe the resource queries systems outside the network can
make, following the EU Health Data API (`HealthDataAPI`).*

Each built system has a statement about itself (`kind` = `instance`); the
future Regional Genomic Data API has a statement of requirements. Each names the
CapabilityStatement it follows (the NW Genomics IG's, IHE MHD's, or the EU
Health Data API's) in `instantiates`; the internal statement follows none. The Regional Genomic Data Repository is an off-the-shelf FHIR
server, so its own `metadata` endpoint lists everything it can do; the
statement here lists what the network uses and expects to find.

The Regional Orchestration Exchange FHIR Server's `metadata` endpoint still returns a CapabilityStatement
written in code (`ROX.FHIR.Process.CapabilityStatement`). The plan is for it to
return the resource from RIE-SourceCode instead, so the published inventory
and the running system are the same document.

## An operational yard, not a clearing house

The Genomic Clinical Repository is an **operational data repository**. It is
part of running the railway, not of studying it afterwards
([Chapter 19: Where operational ends and analytics begins](19-MonitoringNetworkPerformance.md#where-operational-ends-and-analytics-begins)).

| | Genomic Clinical Repository (operational) | Analytics platforms (the clearing house) |
|---|---|---|
| **Examples** | NW Genomics FHIR Repository, Trust EPRs, shared care records | OMOP research databases, the Federated Data Platform (FDP), NDRS |
| **Purpose** | Care of one patient, and the work on one order, now | Population questions: planning, registries, research |
| **When** | While the test is in progress, and when the report is issued | Afterwards, from copies |
| **Typical question** | "What are this patient's variants?", "What orders are waiting at a laboratory?" | "How many patients with this variant had this outcome?" |
| **Who uses it** | Clinicians, laboratories, the ROX, other clinical systems | Analysts, planners, researchers |
| **Data model** | The clinical model the network uses (FHIR, the NW Genomics IG) | Models built for analysis, such as the OMOP Common Data Model |
| **Updates** | Read and written along the workflow; corrections replace earlier versions | Loaded in batches; history kept for analysis |

The two are not competing. The yard is one of the places an analytics
platform can take its copies from, and the data it holds is better for having
been used in care first: it has been checked by the people who rely on it.
But the yard is not built for population-scale analysis, and an analytics
platform is not the place to look up one patient's report at the time of
care.

## The analogy at a glance

| Railway | Diagnostic network |
|---|---|
| The yard beside the junction | The Genomic Clinical Repository (a FHIR Repository) |
| A copy of every train left in the sidings | The Order and Results Switches copying every message into the repository |
| Wagon labels used to sort the sidings | Patient, order and specimen identifiers |
| Picking up waiting wagons onto a passing train | Message enrichment: adding stored results to the attested report |
| The yard master's ledger, open to authorised staff | The REST API, following the EU Health Data API |
| The way in, where each train's wagons are unloaded into the yard | The Regional Orchestration Exchange FHIR Server: `$process-message` unmarshals each message into the repository |
| Querying the wagons in a yard | FHIR search on the Regional Genomic Data Repository (internal), and IHE MHD ITI-67 / ITI-68 on the Regional Genomic Document API (external) |
| The yard's inventory: what kinds of wagon are in the sidings, and what each may carry | The CapabilityStatement: the resources held and the profiles they conform to (the API itself is described in OpenAPI) |
| A train runs only between the stations on its route; the yard can be visited by anyone with a pass | Messaging reaches the clinicians on the pathway; the repository can be viewed by any practitioner with a legitimate reason |
| The Railway Clearing House, working from copies later | Analytics platforms: OMOP, FDP, NDRS |

## Summary

- **Every train leaves a copy.** Orders and reports passing either switch are
  copied into the Genomic Clinical Repository, building up the whole story of
  each test request.
- **Later trains pick up waiting wagons.** Structured results from Cepheid and
  Omics DSS are added to iGene's attested reports as they pass the Results
  Switch, so the hospital gets the signed PDF and the structured results
  together. The attested report itself is not changed.
- **The yard is open to authorised systems.** A FHIR REST API following the EU
  Health Data API supports a wide range of queries, and is already used by
  Data Engineering to pick up work.
- **Its inventory is a CapabilityStatement.** It describes the content of the
  wagons (the resources and their profiles), not the trains. The Regional
  Genomic Data Repository, the Regional Genomic Document API (its IHE MHD
  facade) and the Regional Orchestration Exchange FHIR Server each have one in
  RIE-SourceCode; the API detail is better described in OpenAPI.
- **It is open to anyone caring for the patient.** Messaging exchanges data
  between the clinicians on the pathway. Any practitioner with a legitimate
  reason to access the patient's data can look in the yard, with access
  controlled and audited.
- **It goes deeper than the national depot.** Its API looks like the SPR's
  Patient Data Manager, but it holds the orders, the work in progress and the
  full genomic detail, not just the finished results. It feeds PDM rather than
  competing with it.
- **It is operational, not analytical.** It supports care and laboratory work
  as it happens. Population analysis belongs to platforms such as OMOP, FDP and
  NDRS, which can take their copies from it.

## Worked examples

Notebooks that work through this chapter's ideas, shown with their saved outputs:

- [Notebook 07: RESTful writes to a FHIR repository: aggregates, transactions and status changes](notebooks/07-fhir-repository-events-and-aggregates.ipynb)

## Further reading

- [Chapter 6: Message enrichment](06-ImplementationPatterns.md#5-message-enrichment-narrative-and-structured-results-in-one-report), the technical version of the enrichment in this chapter
- [Chapter 6: The general pattern](06-ImplementationPatterns.md#the-general-pattern), how the repository is populated by a wiretap and assembles the aggregate
- [FHIR Resource Access and FHIR Document Access](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/FHIRResourceAndDocumentAccess.md)
- [OMICS DSS Result Integration](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/reportable-variants.md) and [BCR-ABL1 Monitoring (Cepheid)](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/BCRABLMonitoring.md)
- [HL7 Europe / IHE Euridice EU Health Data API](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/index.html)
