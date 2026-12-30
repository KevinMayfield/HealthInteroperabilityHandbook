# Health (Diagnostics) Implementation Patterns

*Executive summary*

**One exchange for regional diagnostics. Connect each system once, then reach every partner.**

The NW Genomics Regional Orchestration Exchange (ROX) connects laboratories, NHS Trusts, other
Genomic Laboratory Hubs (GLHs), NHS England national services and shared care records. Each
system connects to the ROX once, in its own format. The ROX then delivers orders and reports to
every partner in the format that partner needs.

The ROX is built on **InterSystems Health Connect**, the integration engine that many NHS Trusts
already run. It is in live use at NW Genomics, and the code is NHS owned.

![ROX overview](images/rie-overview.svg)

## Why it matters

- **Lower cost per connection.** Each new laboratory or Trust is connected once to a shared
  standard. It does not need a separate interface for every partner.
- **National services become a configuration change.** Delivery through the NHS England Genomic
  Order Management Service (GOMS) uses the same processing as direct delivery. It does not need a
  new project.
- **Narrative and structured results together.** Reports can carry the laboratory narrative and
  structured results, such as variants and analyser results, so they can be used for decision
  support, the Single Patient Record (UGR) and research.
- **Standards based.** The ROX uses one data model that conforms to NHS, EU and international
  standards. It is not a local interface specification.
- **Built on NHS skills and platforms.** Health Connect skills already exist in NHS Trust
  integration teams, and the ROX can run as one more production on an existing Trust
  integration engine (TIE).
- **NHS owned.** NW Genomics owns the source code, which is held in a private GitHub repository.
  It could potentially be shared with other Genomic Medicine Service Alliances (GMSAs) and Trusts
  as open source.

> **Railway analogy:** [Chapter 1: Genomic testing is already a rail network](01-DiagnosticRailNetwork.md#genomic-testing-is-already-a-rail-network)

## The ROX is an intermediary

The ROX is itself a pattern. Enterprise Integration Patterns sorts conversations between more than two
parties into kinds, and the ROX is an
[**intermediary**](https://www.enterpriseintegrationpatterns.com/patterns/conversation/MultiIntro.html): it
sits in the message stream, so the orders, reports and events between NHS Trusts, laboratories, other
regions and national services pass through it. That sets it apart from a **connector**, such as a
directory, which helps the parties find each other and then steps aside
([Chapter 9: Dynamic Discovery](09-DirectoryServicesAndRouting.md#14-dynamic-discovery-find-each-destination-when-it-is-needed)).

The pattern names four reasons to put an intermediary in the stream, and the ROX has all four:

| Reason | In the ROX |
|---|---|
| **Communication restrictions** | Not every system can reach every other: a LIMS inside a laboratory network, or a national service that only some systems are onboarded to. The ROX connects to each, and connects them to each other |
| **Control** | Audit and policy on every exchange: the [Wire Tap](#12-wire-tap-an-audit-record-of-every-exchange) records each one, and the [Message Filter](09-DirectoryServicesAndRouting.md#13-message-filter-only-what-each-recipient-should-receive) sends each recipient only what it should receive |
| **Convenience** | Each system connects once, to the ROX, and needs to know only the ROX, not every partner it exchanges with |
| **Value added** | Translation to the [Core Data Model](07-CoreDataModel.md#the-integration-pattern-why-the-other-patterns-stay-simple), [enrichment](#5-message-enrichment-narrative-and-structured-results-in-one-report) of reports with structured results, and routing |
{:.grid}

The name says what it does: it **orchestrates** the regional workflow, orders out and reports back, and it is
the **exchange** that every party in the region connects to.

## How it works: fifteen proven patterns

The ROX is built from established
[Enterprise Integration Patterns](https://www.enterpriseintegrationpatterns.com/), the common
language integration architects use worldwide. The diagrams follow the same notation. Grey boxes
are systems, pipes are message channels, yellow boxes are patterns, and the small token on each
pipe shows the message format. Most are Enterprise Integration Patterns. Pattern 8, System of
Systems, comes from systems engineering and describes how systems are built from other systems.
Pattern 15, Gossip, comes from distributed systems, and keeps the engines' knowledge of each other's
destinations in step.

This chapter describes the engine itself. The patterns for **what kind** of message it carries, and for
events, are in [Chapter 8: Events and Message Patterns](08-EventNotifications.md#event-patterns), and the
patterns that decide **where** a message goes are in
[Chapter 9: Directory Services, Routing and Subscriptions](09-DirectoryServicesAndRouting.md#routing-patterns). The patterns for sharing data
and documents through APIs, REST API, API Gateway and API Composition, are in
[Chapter 11: API Implementation Patterns](11-APIImplementationPatterns.md).

| # | Pattern | What it does | Where |
|---|---|---|---|
| 1 | [Message Channel](#1-message-channel-the-pipe-between-two-systems) | The pipe between two systems | This chapter |
| 2 | [Message Translator](#2-message-translator-any-format-in-the-regional-standard-out) | Any format in, the regional standard out | This chapter |
| 3 | [Content-Based Router](09-DirectoryServicesAndRouting.md#3-content-based-router-one-inbound-channel-many-destinations) | One inbound channel, many destinations | Chapter 9 |
| 4 | [Messaging Gateway](#4-messaging-gateway-one-way-to-reach-every-external-api) | One way to reach every external API | This chapter |
| 5 | [Message enrichment](#5-message-enrichment-narrative-and-structured-results-in-one-report) | Narrative and structured results in one report | This chapter |
| 6 | [Canonical Data Model](07-CoreDataModel.md#the-integration-pattern-why-the-other-patterns-stay-simple): in this handbook, the **Core Data Model** | One model, so the other patterns stay simple | Chapter 7 |
| 7 | [Message Dispatcher](09-DirectoryServicesAndRouting.md#7-message-dispatcher-one-message-many-systems) | One message, many systems | Chapter 9 |
| 8 | [System of Systems](#8-system-of-systems-systems-built-from-systems) | Systems built from systems | This chapter |
| 9 | [Messaging Bridge](09-DirectoryServicesAndRouting.md#9-messaging-bridge-joining-two-integration-engines) | Joining two integration engines | Chapter 9 |
| 10 | [Event Message](08-EventNotifications.md#10-event-message-notify-dont-send-the-document) | Notify, don't send the document | Chapter 8 |
| 11 | [Publish-Subscribe Channel](08-EventNotifications.md#11-publish-subscribe-channel-every-subscriber-gets-the-event) | Every subscriber gets the event | Chapter 8 |
| 12 | [Wire Tap](#12-wire-tap-an-audit-record-of-every-exchange) | An audit record of every exchange | This chapter |
| 13 | [Message Filter](09-DirectoryServicesAndRouting.md#13-message-filter-only-what-each-recipient-should-receive) | Only what each recipient should receive | Chapter 9 |
| 14 | [Dynamic Discovery](09-DirectoryServicesAndRouting.md#14-dynamic-discovery-find-each-destination-when-it-is-needed) | Find each destination when it is needed, ideally from a central IHE mCSD directory | Chapter 9 |
| 15 | [Gossip](09-DirectoryServicesAndRouting.md#15-gossip-every-engine-learns-every-route) | Every engine learns every route | Chapter 9 |
{:.grid}

### The general pattern

Across the use cases one pattern emerged:

- **Source to destination** following the canonical model, in practice the NW standard HL7 v2.
- A [Message Dispatcher](09-DirectoryServicesAndRouting.md#7-message-dispatcher-one-message-many-systems) also sends a copy of each message to an **aggregate in a FHIR repository**.

```mermaid
flowchart LR
    S["Source<br/>(Trust EPR, LIMS,<br/>analytic pipeline)"]
    ROX["Regional Orchestration Exchange"]
    D["Destination<br/>(LIMS, Trust EPR)"]
    FR[("FHIR repository<br/>aggregate")]
    C["Consumers<br/>(shared care records,<br/>national services)"]

    S -- "canonical model<br/>NW standard HL7 v2" --> ROX
    ROX -- "canonical model<br/>NW standard HL7 v2" --> D
    ROX -. "copy (Message Dispatcher)" .-> FR
    FR -- "FHIR RESTful" --> C
```

The FHIR repository was off the shelf and came with a comprehensive FHIR
RESTful API. That makes it very close to providing the
[HL7 Europe / IHE Euridice EU Health Data API](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/index.html).

The repository also feeds back into the messages. A hospital needs the
Account Number (Hospital Spell) and Placer Order Number to file a report
against the right spell and order. Where a report arrives without them, the
integration engine looks them up in the repository and adds them (see
[Content Enricher](#5-message-enrichment-narrative-and-structured-results-in-one-report)).

### 1. Message Channel: the pipe between two systems

A [Message Channel](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageChannel.html)
connects one system to another. The sender puts a message on the channel and the receiver takes it off.
Neither needs to know how the other works, only the channel and the message format.

![Message Channel: the pipe between two systems](images/rie-channel.svg)

NHS England's
[Message Exchange for Social Care and Health (MESH)](https://digital.nhs.uk/developer/api-catalogue/message-exchange-for-social-care-and-health-api)
is an example. Each organisation has a mailbox; MESH stores each message and forwards it to the
recipient's mailbox, and the recipient collects it when it is ready.

A channel on its own only carries messages from one system to another. Most of the patterns that follow
need an integration engine on the channel: a Trust integration engine (TIE), or the ROX. A Regional
Integration Engine is often implemented using the same middleware solutions used to deliver a TIE. The
NW Genomics ROX, for example, runs on InterSystems Health Connect, which many NHS Trusts already use as
their TIE.

### 2. Message Translator: any format in, the regional standard out

The [Message Translator](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageTranslator.html)
converts each system's format into the regional standard, and back again.

![Message Translator](images/rie-translator.svg)

| From | To | Example |
|---|---|---|
| HL7 v2 | FHIR Message | Primary or Secondary LIMS reports (`ORU_R01`) delivered to Trusts as FHIR |
| FHIR Message | HL7 v2 | Trust or GOMS orders delivered to a LIMS that only accepts HL7 v2 |
| CSV | FHIR Message | Digital Whole Genome Sequencing (dWGS) manifests from a partner GLH |
| ASTM | FHIR Message | Cepheid GeneXpert analyser results (for example BCR-ABL1 monitoring) |

Each laboratory system needs only one translator, written by the people who know that system
best.

In Domain Driven Design terms a Message Translator is an
[Anti-Corruption Layer](https://learn.microsoft.com/en-us/azure/architecture/patterns/anti-corruption-layer):
a translating layer at the boundary between two systems, which stops one system's model leaking into
the other's. Each LIMS keeps its own model, the network keeps the canonical model, and only the
translator knows both. See
[Chapter 20: a ubiquitous language problem](20-InformaticsModels.md#a-ubiquitous-language-problem).

> **Railway analogy:** [Chapter 1: Steam, diesel and electric](01-DiagnosticRailNetwork.md#steam-diesel-and-electric)

### 4. Messaging Gateway: one way to reach every external API

The [Messaging Gateway](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessagingGateway.html)
hides the details of each external system's API. Inside the ROX, everything is a FHIR Message.
The gateway does the rest.

![Messaging Gateway](images/rie-gateway.svg)

- **NHS England GOMS**: FHIR RESTful transactions and `Task` polling, secured with OAuth2. This is
  how the ROX will connect to the Genomic Order Management Service.
- **FHIR repositories**: FHIR RESTful, for example the optional regional FHIR repository.
- **IHE XDS**: XML SOAP (ITI-41), or the FHIR based IHE MHD equivalent (ITI-105), for shared care
  records.

Because the gateway is separate, the ROX can switch a partner from direct FHIR Messaging to GOMS
by changing a setting. The rest of the ROX does not change.

### 5. Message enrichment: narrative and structured results in one report

The [Content Enricher](https://www.enterpriseintegrationpatterns.com/patterns/messaging/DataEnricher.html)
adds data the sender didn't include, looked up from somewhere else. In the ROX, that somewhere
else is the FHIR Repository, and the data is structured results stored earlier on the same
order. Because the result arrives separately and is joined to the report later, this is also an
[Aggregator](https://www.enterpriseintegrationpatterns.com/patterns/messaging/Aggregator.html):
two messages about the same order become one report.

![Content Enricher](images/rie-enricher.svg)

**Every message that passes a switch leaves a copy in the yard.** The ROX appears on the network
twice, as the Order Switch and the Results Switch (see the
[network map](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory.md#network-map)). Each switch's
[Message Dispatcher](09-DirectoryServicesAndRouting.md#7-message-dispatcher-one-message-many-systems) writes a copy of every message passing
it into the FHIR Repository: orders, sub-orders and work orders from the
Order Switch, and reports and results from the Results Switch. The FHIR Repository is the rail
yard beside the line. Wagons from earlier trains wait in its sidings.

**The patient's genomic record is assembled during the pathway.** No single message carries the whole
test request, so the repository builds it up as each message passes, correlated on the patient,
order and specimen identifiers (the aggregate of
[Chapter 20](20-InformaticsModels.md#assembling-the-aggregate-from-many-messages)). Enrichment reads
from that assembled genomic record: by the time the report arrives, the order, sub-orders, work orders,
specimens and structured results for the same request are already there. See
[Chapter 13: A Genomic Clinical Repository](13-GenomicClinicalRepository.md) for the repository itself.

**When a report passes the Results Switch, the ROX picks up wagons from the yard.** It looks in
the FHIR Repository for structured results that belong to the same order, matching on the
patient, order (placer and filler order numbers) and specimen identifiers, and couples them to
the report before it is routed on. Two examples:

| Report from the Primary LIMS | Wagons picked up from the yard | Enriched report |
|---|---|---|
| MRD (BCR-ABL1) monitoring report, narrative and PDF | Cepheid GeneXpert result (BCR-ABL1 ratio), stored when the analyser result passed the Results Switch | MRD report with the PDF and the structured Cepheid result |
| Genomic report, narrative and PDF | Reportable Variants from Omics DSS, stored when Omics DSS returned its results | Genomic Report with the PDF and structured variants |

```mermaid
graph LR

    subgraph Analysis[Earlier on the same order]
        Cepheid["Cepheid GeneXpert<br/>(ASTM)"]
        OmicsDSS["Omics DSS<br/>(FHIR)"]
    end

    PrimaryLIMS["Primary LIMS<br/>(report authorised by a<br/>Genomic Clinical Scientist)"]

    subgraph ROX[ROX]
        ResultsSwitch["Results Switch"]
        Enricher["Message enrichment<br/>match on patient,<br/>order and specimen ids"]
    end

    FHIRRepository[("FHIR Repository<br/>(rail yard)")]

    Recipient["Order Placer, Single Patient<br/>Record (UGR), shared care record"]

    Cepheid --> |"BCR-ABL1 result"| ResultsSwitch
    OmicsDSS --> |"Reportable Variants"| ResultsSwitch
    ResultsSwitch -.-> |"copy of every result"| FHIRRepository
    ResultsSwitch --> |"CSV for import"| PrimaryLIMS

    PrimaryLIMS --> |"Report: narrative + PDF<br/>(ORU_R01)"| ResultsSwitch
    ResultsSwitch --> Enricher
    FHIRRepository --> |"stored results<br/>for the same order"| Enricher
    Enricher --> |"Enriched report<br/>PDF + structured results<br/>(HL7 v2 or FHIR)"| Recipient

    classDef yard fill:#FFE6CC;
    class FHIRRepository yard
```

*Results from Cepheid and Omics DSS pass the Results Switch first and a copy is kept in the FHIR
Repository. When the Primary LIMS's authorised report passes the same switch, the ROX adds those stored
results to it.*

```mermaid
sequenceDiagram

participant Analyser as Cepheid / Omics DSS
participant RS as Results Switch (ROX)
participant Repo as FHIR Repository
participant PrimaryLIMS as Primary LIMS
participant Recipient as Order Placer / Single Patient Record (UGR)

Analyser ->> RS: Structured result (BCR-ABL1 ratio, Reportable Variants)
RS ->> Repo: Store copy (Observation)
RS ->> PrimaryLIMS: Result as CSV for import
PrimaryLIMS ->> PrimaryLIMS: Report written, clinical assurance,<br/>authorised by Genomic Clinical Scientist
PrimaryLIMS ->> RS: Report (ORU_R01: narrative + PDF)
RS ->> Repo: Store copy (DiagnosticReport)
RS ->> Repo: Search results for the same patient, order and specimen
Repo -->> RS: Observations
RS ->> RS: Add Observations to the report
RS ->> Recipient: Enriched report (PDF + structured results)
```

**The report is attested; the enrichment must not change that.** Reports from the Primary LIMS go through
clinical assurance and are authorised by a Genomic Clinical Scientist before they are sent, so the
report, and its PDF, is the attested record. Enrichment only adds structured copies of results the
report was written from. It doesn't change the narrative, the conclusion or the PDF, and it doesn't
add results that weren't part of the reviewed report. This keeps the rules simple:

- **The PDF (or narrative) stays the attested report.** The structured results are carried
  alongside it, linked to the same `DiagnosticReport` (`DiagnosticReport.result`), and the
  attester (`OBR-32`, `DiagnosticReport.resultsInterpreter`, `Composition.attester`) still
  refers to the whole report.
- **Only results for the same order are added**, matched on identifiers, never on patient alone.
  If no match is found, the report is sent as it arrived rather than held back.
- **Status follows the report.** A preliminary or amended report is enriched with the results it
  was written from, and a corrected result needs a corrected report, not a silent update.

The recipient gets one report with both the attested narrative and the structured results, in
HL7 v2 or FHIR. That is what the HTML + structured document train for shared care records and the
Single Patient Record (UGR) needs ([Chapter 12](12-SharedCareRecordsAndSPR.md#marshalling-the-document-train)). Most LIMS
cannot produce this kind of report on their own, and none of them have to: the analyser and the
LIMS each send what they already have.

**The same pattern can enrich an order.** The data doesn't have to come from the ROX's own FHIR
Repository. For a reflex order from pathology to genomics, the pathology laboratory sends an
`OML_O21` with only a reference to its report, and the ROX looks the report up from a **data
repository** (the laboratory's EU Health Data API, for example Epic or Magentus FHIR) or a
**document repository** (the EU Health Document API: GMCR, or the regional IHE XDS / MHD
systems). It adds the report to the order as prior results before passing it on: to the
genomics LIMS as HL7 v2, or to NHS England GOMS as a FHIR `ServiceRequest` and `Task` when the
order goes to another Genomic Laboratory Hub. The same rules apply: match on identifiers, and if nothing is found, pass the
order on as it arrived. See [Pathology to Genomics Reflex, option
2](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/PathologyToGenomicsReflex.md#option-2-messaging-with-the-pathology-report-looked-up-enrichment).

![Content Enricher: order enriched with the pathology report](images/rie-enricher-order.svg)

For a less technical version, see
[Chapter 13: A Genomic Clinical Repository](13-GenomicClinicalRepository.md#picking-up-wagons-message-enrichment).

> **Railway analogy:** [Chapter 1: Depots and yards: where the UGR fits](01-DiagnosticRailNetwork.md#depots-and-yards-where-the-ugr-fits)

### 8. System of Systems: systems built from systems

A [System of Systems](https://en.wikipedia.org/wiki/System_of_systems) is a set of systems that each
work on their own, often owned and run by different organisations, joined so that together they
deliver something none of them can deliver alone. Integration engines build systems this way.

![System of Systems: systems built from systems](images/rie-system-of-systems.svg)

The diagram joins the three
[Message Dispatcher](09-DirectoryServicesAndRouting.md#7-message-dispatcher-one-message-many-systems) diagrams. It uses the same layout as the
[North West network map](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory.md#network-map): orders go out on the right and reports come back
on the left.

- **A Trust integration engine (TIE).** A TIE takes a laboratory report and files it in the EPR and in
  the electronic document management system (EDMS), each a system in its own right. Joined by the TIE's
  Message Dispatcher, they form a small system of systems: the NHS Trust.
- **The Order Switch.** The Trust's TIE sends each order (`OML_O21`) to the ROX's Order Message
  Dispatcher, which places it in the laboratory LIMS and files a copy in the FHIR Repository. A
  [Content-Based Router](09-DirectoryServicesAndRouting.md#3-content-based-router-one-inbound-channel-many-destinations) picks the LIMS that does the
  test (the Primary LIMS or a Secondary LIMS). On the network map this is the **Order Switch**.
- **The Results Switch.** The LIMS sends each report (`ORU_R01`) to the ROX's Report Message Dispatcher,
  which returns it to the Trust's TIE, files it in the FHIR Repository and publishes it to the shared care
  records. On the network map this is the **Results Switch**.

Each of these is a system of its own, and the Trust is a system of systems itself. The ROX, connecting
them through its two dispatchers, is a system of systems too: the
[North West Diagnostic Network](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory.md#network-map). The network map draws the whole
network this way, with more Order Placers, more laboratories and more shared care records.

The [Messaging Bridge](09-DirectoryServicesAndRouting.md#9-messaging-bridge-joining-two-integration-engines) takes this a scale further,
joining one system of systems to another.

### 12. Wire Tap: an audit record of every exchange

A [Wire Tap](https://www.enterpriseintegrationpatterns.com/patterns/messaging/WireTap.html) inspects the
messages on a channel without changing them. It is a simple
[Recipient List](https://www.enterpriseintegrationpatterns.com/patterns/messaging/RecipientList.html) on the
channel: each message carries on along the main channel, and a copy goes to a second channel.

The ROX uses a Wire Tap to populate the **Audit Record Repository**. Every message exchange and every API
query that passes the ROX is tapped. The copy goes to an audit creator, which records the exchange as a
FHIR `AuditEvent`, following [IHE Basic Audit Log Patterns (BALP)](https://profiles.ihe.net/ITI/BALP/volume-1.html),
and sends it to the Audit Record Repository with IHE Record Audit Event [ITI-20]. The original exchange
carries on to its destination unchanged.

![Wire Tap: every message exchange and API query recorded in the Audit Record Repository](images/rie-wiretap-audit.svg)

| What is tapped | Where | What the audit record says |
|---|---|---|
| Message exchanges: orders, reports, status updates and events (HL7 v2 and FHIR Messages) | The Order Switch and Results Switch, the [Messaging Bridge](09-DirectoryServicesAndRouting.md#9-messaging-bridge-joining-two-integration-engines) and the [Messaging Gateway](#4-messaging-gateway-one-way-to-reach-every-external-api) (for example to NHS England GOMS) | Who sent it, who received it, when, the message type (for example `OML_O21`, `ORU_R01`) and the patient it concerns |
| API queries: FHIR RESTful reads and searches | The ROX's FHIR server and the regional FHIR APIs in front of the FHIR Repository ([Chapter 13](13-GenomicClinicalRepository.md)) | Which client (and user, where known) asked, when, what was asked for, and the patient it concerns |

Audit consumers, such as information governance, search the repository with IHE Retrieve ATNA Audit
Event [ITI-81] (`GET /AuditEvent`). They can answer the questions that matter for accountability: who sent
which patient's order or report, to whom, and when; and who looked at which patient's data. See
[Chapter 15: Audit logging](15-SecurityConsiderations.md#audit-logging).

The clinical content itself reaches the
[FHIR Repository](#5-message-enrichment-narrative-and-structured-results-in-one-report) and the
[shared care records](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/RegionalSharedCareRecords.md) through the
[Message Dispatcher](09-DirectoryServicesAndRouting.md#7-message-dispatcher-one-message-many-systems). The Wire Tap records only that the
exchange happened.

**Beyond the ROX.** At present only the ROX taps its exchanges this way. The same approach could extend to
the other systems in the [system of systems](#8-system-of-systems-systems-built-from-systems):

- **NHS Trust TIEs** could tap the orders and reports they exchange with the ROX, and with their own EPR and
  EDMS.
- **Regional shared care records** built on IHE XDS already audit their transactions with
  [IHE ATNA](https://profiles.ihe.net/ITI/TF/Volume1/ch-9.html), which records each one with the same
  Record Audit Event [ITI-20].

If each system records to the same Audit Record Repository, or to repositories that can be searched
together, one patient's order or report could be followed from end to end: from the Trust, through the
ROX, to the laboratory and the shared care record.

## Use cases

### dWGS: decentralised whole genome sequencing

NHS England is moving whole genome sequencing for rare and inherited disease from one central laboratory
to a distributed model (dWGS). The Requesting Genomic Laboratory (RGL) sends the samples and a national
digital manifest to the Sequencing Genomic Laboratory (SGL), which may be in another region. For NE&Y
patients, Leeds GLH is the RGL and NW Genomics is the SGL.

![dWGS use case](images/rie-uc-dwgs.svg)

1. Leeds GLH sends the digital manifest, a CSV file defined by the NHS England RGL to SGL SOP v1.0, to the
   NW ROX.
2. A [Message Translator](#2-message-translator-any-format-in-the-regional-standard-out) converts each
   row into the canonical order, a FHIR Message `O21`.
3. A [Content-Based Router](09-DirectoryServicesAndRouting.md#3-content-based-router-one-inbound-channel-many-destinations) sends it to the SGL as a
   sub-order (`LAB-35`).
4. A second Message Translator converts it to HL7 v2 for the SGL's LIMS: first to the NW canonical
   `OML^O21`, then to the `ORM^O01` that the NW Genomics LIMS takes. Here it is the Secondary LIMS,
   doing work sub-contracted by Leeds.

Leeds doesn't need an interface to the NW Genomics LIMS, and that LIMS doesn't need to read the national manifest. See
[dWGS](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/dWGS.md) for the field mapping and the proposed design.

Ideally, the first Translator would run in the NE&Y region, in the NE&Y ROX at Leeds GLH. This could
also be a micro ROX, like the [integration adaptor](#integration-adaptor-a-micro-rox). The sub-order would
then cross the [Messaging Bridge](09-DirectoryServicesAndRouting.md#9-messaging-bridge-joining-two-integration-engines) as a FHIR Message,
the canonical model, and each region would translate only its own formats. The diagram above shows the
NW ROX doing both translations; the one below shows the first translation in the NE&Y region.

![dWGS with the first Translator in the NE&Y region](images/rie-uc-dwgs-ney.svg)

### GOMS: national order entry

In the North West, every order goes to one master LIMS at NW Genomics, the **Primary LIMS**. It then
sends sub-orders (`LAB-35`) to the laboratory that does the work, the **Secondary LIMS** (in IHE ILW
terms, the Requestor and the Subcontractor). The Secondary LIMS can be a local LIMS, for example for
pharmacogenomics or H&I, or a laboratory in another region, reached over the network.
[dWGS](#dwgs-decentralised-whole-genome-sequencing) shows the same exchange from the other side: Leeds
GLH's sub-order reaching the NW Genomics LIMS, which there acts as the Secondary LIMS.

The NHS England Genomic Order Management Service (GOMS) is a national order entry service. NHS Trusts
whose EPR can't place orders (they have no order comms) can choose to enter their orders in GOMS
instead. The ROX picks up the North West's orders from there. This is planned; there is no integration
with GOMS yet.

![GOMS use case](images/rie-uc-goms.svg)

1. Trusts with order comms send each order (`LAB-1`) from the EPR, through their TIE, to the Order
   Switch.
2. For orders entered in GOMS, the ROX's
   [Messaging Gateway](#4-messaging-gateway-one-way-to-reach-every-external-api) polls GOMS for new
   `Task`s (`GET /Task`), retrieves each order and converts it to HL7 v2. From then on it is handled like
   any other order.
3. The Order Switch sends every order to the Primary LIMS.
4. The Primary LIMS sends its sub-orders back through the ROX. The Router sends each one to a Secondary LIMS, to
   another region over a Messaging Bridge or, in future, through GOMS to another GLH.

To the Primary LIMS, an order from GOMS looks the same as one from a Trust EPR, so adding GOMS needs no change to
the LIMS. Polling could later be replaced by NHS England's
[MNS Genomic Order Event](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/MNSGenomicOrderEvent.md), an
[Event Message](08-EventNotifications.md#10-event-message-notify-dont-send-the-document). At present, orders taken from GOMS are
for the proband only. See [GOMS](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/GenomicOrderManagementService.md) for the detail.

### Single Patient Record (UGR)

Logically, the NHS England Single Patient Record (UGR), the Unified Genomic Record, is another shared
care record system. The ROX
sends it reports in the same way it sends them to the regional
[shared care records](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/RegionalSharedCareRecords.md). This is planned; there is no integration with the Single Patient Record (UGR) yet. Both phases start the same way:

1. The NW Genomics LIMS (the Primary LIMS and the Secondary LIMS) send each final report (`ORU_R01`) to the ROX.
   Its [Message Dispatcher](09-DirectoryServicesAndRouting.md#7-message-dispatcher-one-message-many-systems) sends the report to the
   regional shared care records, as a document (a `DocumentReference` with the PDF, the content of an
   IHE ITI-105), and to the Single Patient Record (UGR) route.
2. A [Message Filter](https://www.enterpriseintegrationpatterns.com/patterns/messaging/Filter.html) passes on only the report types the Single Patient Record (UGR) takes: ctDNA reports at
   first.

**Phase 1: the PDF.**

![Single Patient Record (UGR) phase 1: the PDF](images/rie-uc-ugr-phase1.svg)

3. A [Messaging Gateway](#4-messaging-gateway-one-way-to-reach-every-external-api) sends the PDF to the
   Single Patient Record (UGR), using NHS England's custom FHIR interaction (a `DiagnosticReport` with the PDF attached).
4. The Single Patient Record (UGR), through an interaction like ITI-105, registers a pointer to the report with the National
   Record Locator (NRL) and stores a copy of the PDF in a national document repository.

**Phase 2: a FHIR Document.**

![Single Patient Record (UGR) phase 2: the FHIR Document](images/rie-uc-ugr-phase2.svg)

3. From the same filter, a
   [Content Enricher](#5-message-enrichment-narrative-and-structured-results-in-one-report) adds the
   structured results held in the FHIR Repository, such as reportable variants, and builds a FHIR
   Document.
4. A Messaging Gateway sends the FHIR Document to the Single Patient Record (UGR), again by a custom FHIR interaction.
5. The Single Patient Record (UGR) persists it in the Patient Data Manager (PDM).

Because the report is the one the regional shared care records already get, the Single Patient Record (UGR) adds a filter, an
enricher and a gateway to the ROX, not a new feed from each LIMS. Widening either phase to more report
types means changing the filter. See [ctDNA UGR](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/ctDNAUGR.md) and [UGR Delivery](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/UGRDelivery.md).

> **Railway analogy:** [Chapter 1: Depots and yards: where the UGR fits](01-DiagnosticRailNetwork.md#depots-and-yards-where-the-ugr-fits)

### NHS England Pathology API

NHS England's
[Pathology and Laboratory Medicine Reporting FHIR API](https://digital.nhs.uk/developer/api-catalogue/pathology-laboratory-reporting)
sends structured pathology test results to the general practice that requested the test. It will replace
the Pathology Messaging EDIFACT API, and is in private beta, with onboarding by invite. It uses the same
push and pull as [MNS](08-EventNotifications.md#mns-push-the-notification-pull-the-data): the results are stored in the Patient
Data Manager (PDM), MNS tells the GP system, and the GP system pulls them.

The API takes discrete results, not reports, and may only be for results to general practice. So, as
for the [Single Patient Record (UGR)](#single-patient-record-ugr), a
[Message Filter](https://www.enterpriseintegrationpatterns.com/patterns/messaging/Filter.html) decides
what goes to it.

![NHS England Pathology API use case](images/rie-uc-pathology-api.svg)

> **Note: who is the "laboratory middleware"?** NHS England's diagram shows reports being sent by a
> "laboratory middleware system". In our terms that role is a
> [Messaging Gateway](#4-messaging-gateway-one-way-to-reach-every-external-api): the component that
> reaches an external API. In practice, for an NHS Trust or a regional diagnostic service, it is usually
> the order comms software, which created the order and gets the report back from the LIMS. The actual
> laboratory middleware is the ROX described in this chapter, which sits between the LIMS and every other
> system. See
> [Chapter 22, Appendix E](22-InformaticsIssues.md#how-it-works-from-an-nhs-trust-or-regional-diagnostic-service).

Sending the results (the numbered steps):

1. The LIMS sends its results (`ORU_R01`) to the
   [integration adaptor](#integration-adaptor-a-micro-rox). A Message Filter passes on only discrete results
   for tests requested by general practice. The Messaging Gateway converts them to a FHIR document
   `Bundle`, one patient and one `DiagnosticReport` each, following the NHS England Pathology FHIR
   Implementation Guide on UK Core, and sends it to the Pathology API.
2. The Pathology API stores the results in PDM.
3. It publishes a test report stored event to MNS.
4. MNS delivers the event to the requesting practice's GP system.
5. The GP system retrieves the results from PDM.

The acknowledgement comes back (the lettered steps):

- **a.** The GP system stores an acknowledgement in PDM, saying whether it processed the results.
- **b.** PDM publishes an acknowledgement event to MNS.
- **c.** MNS delivers the event to the adaptor's Messaging Gateway.
- **d and e.** The gateway retrieves the acknowledgement through the Pathology API, which reads it from
  PDM.

PDM is also where the [Single Patient Record (UGR)](#single-patient-record-ugr) keeps its phase 2 FHIR
Documents, so the same national store serves both. For the ROX it is one more filter and gateway: the
LIMS sends its results once, as it already does, and the gateway adds the NHS England interaction.

### Integration adaptor: a micro ROX

The integration adaptor is a micro version of the ROX for NHS Trusts. It does two jobs the Trust's own
systems can't: it translates the Trust's HL7 v2 to and from FHIR, and it handles the
[MNS](08-EventNotifications.md#mns-push-the-notification-pull-the-data) pattern, taking the notification and pulling the event
and the data. The Trust's EPR, EDMS and TIE carry on with HL7 v2.

In Domain Driven Design terms the adaptor is the Trust's
[Anti-Corruption Layer](#2-message-translator-any-format-in-the-regional-standard-out): the Trust's
systems keep their own model, and the adaptor alone translates between it and the network's.

![Integration adaptor use case](images/rie-uc-trust.svg)

1. The Trust's TIE converts its local HL7 v2 to and from NW standard HL7 v2. The Trust team does this
   with skills it already has.
2. The adaptor converts NW standard HL7 v2 to and from FHIR. It sends orders as FHIR Messages to NW
   Genomics, or to GOMS.
3. For reports, it takes the MNS notification, retrieves the `Task` from GOMS and pulls the report from
   the Single Patient Record (UGR), then converts it to HL7 v2 for the TIE (see [MNS](08-EventNotifications.md#mns-push-the-notification-pull-the-data)).

The adaptor can sit in the NHS Trust or in the region, serving several Trusts. In a Trust that already
runs Health Connect, it is one more production on the existing TIE. Trusts without Health Connect could
run it on
[InterSystems Health Connect Cloud](https://docs.intersystems.com/services/csp/docbook/DocBook.UI.Page.cls?KEY=HCC_intro),
or use a regional adaptor. Alder Hey and Liverpool Women's already use an adaptor for translation, built
on Apache Camel in a Docker container.

## Summary

| Need | How the ROX meets it |
|---|---|
| Connect many LIMS, analysers and partner GLHs | Message Translator per system, to one canonical model |
| Deliver to the right Trust, LIMS or GLH | Content-Based Router driven by rules held as FHIR `Endpoint`s and `ValueSet`s, not new interfaces; a Recipient List where one report goes to several places |
| Use NHS England GOMS, FHIR repositories, IHE XDS | Messaging Gateway, so the choice is configuration |
| Deliver outside the region | Forward to a partner ROX over a Messaging Bridge, using routing rules |
| Reports with narrative and structured results | Message enrichment: stored results from the FHIR Repository added to the attested report as it passes the Results Switch |
| Standards compliance (NHS, EU, international) | One shared model (the Canonical Data Model pattern), which this handbook calls the [Core Data Model](07-CoreDataModel.md): the NW Genomics FHIR IG |
| Placer and Filler kept in step without copying documents | Event Messages (Order Created, Accepted, Rejected, Completed), once orders and reports are held in a shared record |
| Accountability: who sent, received or viewed which patient's data | Wire Tap on every message exchange and API query, recorded as IHE BALP `AuditEvent`s in the Audit Record Repository |
| Each recipient gets only what it should (information governance, clinical safety) | Message Filter, for example only cancer reports for patients in the GMCR catchment |
| Find each destination's Endpoint when it is needed | Dynamic Discovery, ideally against a central IHE mCSD Care Services Directory |
| Every engine knows what the others reach, with no central register | Gossip: each ROX publishes its own signed Endpoint set, and every ROX pulls and passes on newer sets |
| Low cost of adoption for Trusts | Runs on Health Connect, on site or in the cloud |

The ROX gives North West Genomics, and potentially other GMSAs and NHS Trusts, one NHS owned,
standards based route for genomic orders and reports. It already works with today's HL7 v2
systems, and it is ready for NHS England's national genomic services.

## Worked examples

Notebooks that work through this chapter's ideas, shown with their saved outputs:

- [Notebook 04: Converting an HL7 v2 ORU_R01 laboratory report into a FHIR Message](notebooks/04-laboratory-report-fhir-from-hl7v2.ipynb)
- [Notebook 09: Genomic Order Management Service: FHIR to HL7 v2 for a LIMS](notebooks/09-genomic-order-management-fhir-to-hl7v2-for-lims.ipynb)
- [Pathology notebook 01: Converting NHS England's HL7 v2 ORU_R01 pathology examples into FHIR Messages](https://github.com/KevinMayfield/PathologyAndLaboratory/blob/main/notebooks/01-oru-r01-to-fhir-message.ipynb), from the [Pathology and Laboratory guide](https://kevinmayfield.github.io/PathologyAndLaboratory/): the same approach as notebook 04, for pathology

## Further reading

- [Chapter 11: API Implementation Patterns](11-APIImplementationPatterns.md): REST API, API Gateway and API Composition
- [Regional Orchestration Exchange (ROX)](https://nw-gmsa.github.io/en/overview.html)
- [Genomic Order Management Service](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/GenomicOrderManagementService.md)
- [dWGS](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/dWGS.md) and [BCR-ABL1 Monitoring (Cepheid)](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/BCRABLMonitoring.md)
- [Regional Shared Care Records](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/RegionalSharedCareRecords.md)
- [Data Security and Validation](https://nw-gmsa.github.io/en/DataSecurity.html)

*Diagrams are generated by `rie-pitch/generate.py`.*
