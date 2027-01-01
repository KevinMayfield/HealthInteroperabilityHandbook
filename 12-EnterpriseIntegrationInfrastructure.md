# Enterprise Integration Infrastructure

*Health infrastructure patterns for workflow: moving messages, events and orders between systems and organisations.*

The earlier chapters of Part 2 describe the patterns of enterprise integration: the Enterprise Integration Patterns
([Chapter 7](07-ImplementationPatterns.md)), the Core Data Model ([Chapter 8](08-CoreDataModel.md)), events and
messages ([Chapter 9](09-EventNotifications.md)), and directories, routing and subscriptions
([Chapter 10](10-DirectoryServicesAndRouting.md)). This chapter brings them together as the infrastructure the NHS
builds, buys and runs to carry the workflow:

| Pattern | What it is |
|---|---|
| [Trust Integration Engine (Message Broker)](#trust-integration-engine-message-broker) | A Message Broker with a Message Store, routing and translation, joining a Trust's systems over HL7 v2 point-to-point channels |
| [Topics Broker (Pub/Sub)](#topics-broker-pubsub) | Tells every interested system that something has happened: topics (DSUB, DSUBm) or messages (`MDM_T01`); often an extension of the TIE |
| [Regional Orchestration Exchange](#regional-orchestration-exchange) | An evolution of the TIE and the Topics Broker for a region, with a Process Manager: ADT/PIX, `OML_O21` and events in; `ORU_R01`, events and topic events out. ROXes join into a mesh, each delivering locally |
{:.grid}

These are three of the six health infrastructure patterns introduced in
[Chapter 2](02-DistributedIntegrationPatterns.md#the-hidden-infrastructure), which also shows how each grew from the
others ([the journey](02-DistributedIntegrationPatterns.md#the-journey-evolved-not-designed)). The other three, for
sharing documents and data, are in [Chapter 18](18-DocumentAndDataSharingInfrastructure.md).

Each pattern is described in the same way: **context** (where it is found), **problem** (what it solves),
**solution** (what it is, in terms of the [Enterprise Integration Patterns](https://www.enterpriseintegrationpatterns.com/)
and IHE profiles), **structure** (a [hexagonal architecture](https://alistair.cockburn.us/hexagonal-architecture/)
diagram: the core in the middle, and the ports and adapters that connect it to other systems), **typical flows**,
**consequences**, **known uses** and **related patterns**.

## Trust Integration Engine (Message Broker)

**A Trust Integration Engine (TIE) is a [Message Broker](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageBroker.html)
with a [Message Store](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageStore.html), and with
routing and transformation in between.** Each of a Trust's systems connects to it once, in its own variant of HL7 v2,
and the TIE delivers each message to every system that needs it, in the variant that system expects.

### Context

An NHS Trust runs many systems: a Patient Administration System (PAS), an Electronic Patient Record (EPR) or order
communications system, laboratory and radiology systems (LIMS and RIS), an electronic document management system
(EDMS) and many departmental systems. Most of them exchange data as HL7 v2 messages, and most were bought at different
times, from different suppliers, against different versions of HL7 v2
([Handbook, Chapter 2: an NHS Trust](02-DistributedIntegrationPatterns.md#nhs-trust)).

### Problem

Joined directly, every system would need an interface to every other, and each interface would have to cope with the
other system's variant of HL7 v2: its version (2.3, 2.4, 2.5.1), its optional segments and Z-segments, its local code
sets and its identifiers. The number of interfaces grows with the square of the number of systems, and changing one
system means changing every interface to it.

### Solution

Put a Message Broker at the centre. Each system has one point-to-point channel to the broker, and the broker decides
where each message goes and what it must look like when it gets there. Inside, the TIE combines four
[Enterprise Integration Patterns](https://www.enterpriseintegrationpatterns.com/):

| Pattern | In the TIE |
|---|---|
| [Message Broker](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageBroker.html) | The hub: senders and receivers know only the TIE, not each other |
| [Message Store](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageStore.html) | Every message is kept, as received and as sent. In a TIE the store also works as the **message queue**: a message waits there until its recipient accepts it, so a system that is down misses nothing, and any message can be viewed, audited and resent |
| [Message Router](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageRouter.html) | Decides who receives each message, usually by its type and content ([Handbook: Content-Based Router](10-DirectoryServicesAndRouting.md#3-content-based-router-one-inbound-channel-many-destinations)) |
| [Message Translator](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageTranslator.html) | Transforms each message into the recipient's variant: version, segments, code sets and identifiers ([Handbook: Message Translator](07-ImplementationPatterns.md#2-message-translator-any-format-in-the-regional-standard-out)) |
{:.grid}

The channels are [Point-to-Point Channels](https://www.enterpriseintegrationpatterns.com/patterns/messaging/PointToPointChannel.html),
usually HL7 v2 over MLLP, sometimes files or web services. Translating between variants of HL7 v2 on these channels is
the most common work a TIE does: a PAS sending HL7 v2.3 `ADT` to a LIMS that expects v2.5.1, or an order placed as
`ORM_O01` delivered to a laboratory system that takes `OML_O21`.

Products used as TIEs in the NHS include InterSystems Health Connect, Rhapsody and Mirth Connect.

### Structure: a hexagonal architecture

![The Trust Integration Engine as a hexagonal architecture: at the core a Message Store, a Message Router and a Message Translator; inbound adapters for the PAS (ADT, the PIX Patient Identity Feed), the EPR (ORM_O01, OML_O21), the LIMS (ORU_R01) and document sources; outbound adapters distributing ADT, orders, results and MDM_T02 documents](images/tie_hexagonal.svg)

A [hexagonal architecture](https://alistair.cockburn.us/hexagonal-architecture/) (ports and adapters) puts the
application's core in the middle and everything it talks to outside, connected through **ports** and **adapters**.
A TIE fits the picture well:

- **The core** is the Message Store, the Message Router and the Message Translator. It knows message types and rules,
  but not how any one system connects.
- **The ports** are the kinds of exchange the TIE offers: patient identity in, orders in, results in, documents in,
  and the same out.
- **The adapters** are the connections to each system: an MLLP listener for the PAS, a file drop for a legacy system,
  each configured for that system's variant of HL7 v2.

Replacing a system means replacing its adapter. The core, and every other system, stays as it is.

### Typical flows

**In:**

| From | Message | Carrying |
|---|---|---|
| PAS | `ADT^A01`, `A04`, `A08`, `A40` and others: also the IHE PIX [Patient Identity Feed \[ITI-8\]](https://profiles.ihe.net/ITI/TF/Volume2/ITI-8.html) | Patient identity, admissions, discharges, transfers and merges |
| EPR or order communications | `ORM_O01` (HL7 v2.3 and 2.4) or `OML_O21` (HL7 v2.5 onwards) | Orders for laboratory and radiology |
| LIMS | `ORU_R01` | Results and reports |
| Document sources, a mix of systems | `MDM_T02`, or `ORU_R01` carrying an embedded PDF | Letters, discharge summaries, clinic and diagnostic reports |
{:.grid}

**Out:**

| To | Message | Carrying |
|---|---|---|
| EPR, LIMS, RIS, EDMS and departmental systems | `ADT`, as the PIX Patient Identity Feed | The same patient, in each system's variant |
| LIMS, RIS | `ORM_O01` or `OML_O21` | Orders, in the variant each one takes |
| EPR, and onward to GP systems and the ICS shared care record | `ORU_R01` | Results and reports |
| EPR, EDMS | `MDM_T02` | Documents, with their metadata |
{:.grid}

These are the same three kinds of message as in the handbook: `ADT` is an event message, the order is a command
message, and the result and the document are document messages
([Handbook, Chapter 9: three kinds of message](09-EventNotifications.md#three-kinds-of-message-command-event-and-document)).

### Consequences

**Benefits:**

- **Each system connects once.** A new system needs one interface, to the TIE, not one to every partner.
- **Variants stay at the edge.** Each system keeps its own variant of HL7 v2; the TIE translates.
- **Nothing is lost.** The Message Store queues messages for systems that are down, and keeps a record of every
  exchange for audit, support and resending ([Handbook: Wire Tap](07-ImplementationPatterns.md#12-wire-tap-an-audit-record-of-every-exchange)).
- **Routing is configuration.** A new recipient for results is a new route, not a new project.

**Costs:**

- **A single point of failure.** Every exchange goes through the TIE, so it needs high availability and a team to
  run it.
- **Logic collects in the middle.** Business rules creep into routes and translations, where they are hard to see and
  to test.
- **Translations multiply.** Without a common model, each sender and receiver pair needs its own mapping. A Trust
  standard, or a regional one such as the [Core Data Model](08-CoreDataModel.md), reduces this to one mapping per
  system.
- **Copies everywhere.** A TIE pushes messages. Every result and document is copied into every system that receives
  it, and there is no single place to ask what exists for a patient. That is the problem the next pattern solves.

### Known uses

- Most NHS Trusts run a TIE to join their PAS, EPR, LIMS, RIS and EDMS
  ([Handbook, Introduction](00-Introduction.md)).
- The same middleware is used at regional level: the NW Genomics Regional Orchestration Exchange (ROX) runs on
  InterSystems Health Connect, and can run as one more production on a Trust's TIE
  ([Handbook, Chapter 7](07-ImplementationPatterns.md#the-rox-is-an-intermediary)).

### Related patterns

- A TIE is often extended into a [Topics Broker (Pub/Sub)](12-EnterpriseIntegrationInfrastructure.md#topics-broker-pubsub)
  for document notifications (DSUB, DSUBm or `MDM_T01`).
- The [Regional Orchestration Exchange](12-EnterpriseIntegrationInfrastructure.md#regional-orchestration-exchange) is the TIE's regional evolution.
- Two TIEs are joined with a [Messaging Bridge](10-DirectoryServicesAndRouting.md#9-messaging-bridge-joining-two-integration-engines).

### Further reading

- NHS England, [Interoperability Handbook](https://www.england.nhs.uk/wp-content/uploads/2017/03/interoperabilty-handbk.pdf) (2015), section 4: architecture patterns to support interoperability
- Gregor Hohpe and Bobby Woolf, [Enterprise Integration Patterns](https://www.enterpriseintegrationpatterns.com/)
- Alistair Cockburn, [Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/)
- IHE, [Patient Identifier Cross-referencing (PIX)](https://profiles.ihe.net/ITI/TF/Volume1/ch-5.html)

## Topics Broker (Pub/Sub)

**A Topics Broker (Pub/Sub) tells every interested system that something has happened: a publisher announces each
event once, and every subscriber is told.** It is often implemented as an extension of the
[Trust Integration Engine](12-EnterpriseIntegrationInfrastructure.md#trust-integration-engine-message-broker), and is most often first used for document notifications
alongside [Enterprise Document Sharing](18-DocumentAndDataSharingInfrastructure.md#enterprise-document-sharing). The NHS England
Interoperability Handbook (2015) calls this *Store and notify*.

### Context

Systems that share documents and data need to know when something new exists: a new report, a changed record, a
patient admitted. A TIE routes messages to the systems it knows about; Enterprise Document Sharing waits to be
asked.

### Problem

Enterprise Document Sharing is pull: consumers fetch only what they know to look for. Without a prompt, a new
report can sit unseen, and pushing a copy to everyone brings back the problems of copying.

### Solution

Use a **Topics Broker (Pub/Sub)**: a
[Message Broker](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageBroker.html) with a
[Publish-Subscribe Channel](https://www.enterpriseintegrationpatterns.com/patterns/messaging/PublishSubscribeChannel.html).
A publisher announces each document once, and every subscriber interested in it is told. The broker is often
implemented as an **extension of the [Trust Integration Engine](12-EnterpriseIntegrationInfrastructure.md#trust-integration-engine-message-broker)**, which already sees
every `MDM_T02` and already routes to every system.

| Style | Subscribe | Notify | Publish to the broker |
|---|---|---|---|
| **Topics, SOAP:** IHE [Document Metadata Subscription (DSUB)](https://profiles.ihe.net/ITI/TF/Volume1/ch-26.html) | [ITI-52](https://profiles.ihe.net/ITI/TF/Volume2/ITI-52.html) Document Metadata Subscribe | [ITI-53](https://profiles.ihe.net/ITI/TF/Volume2/ITI-53.html) Document Metadata Notify | [ITI-54](https://profiles.ihe.net/ITI/TF/Volume2/ITI-54.html) Document Metadata Publish |
| **Topics, FHIR:** IHE [Document Subscription for Mobile (DSUBm)](https://profiles.ihe.net/ITI/DSUBm/) | [ITI-110](https://profiles.ihe.net/ITI/DSUBm/ITI-110.html) Resource Subscription | [ITI-112](https://profiles.ihe.net/ITI/DSUBm/ITI-112.html) Resource Notify | [ITI-111](https://profiles.ihe.net/ITI/DSUBm/ITI-111.html) Resource Publish |
| **Messages:** HL7 v2 | Configured as a route in the TIE | `MDM_T01`, the document notification without the document | `MDM_T02`, the document feed itself |
{:.grid}
![A Topics Broker (Pub/Sub) for document notifications, often an extension of the TIE: a Publisher actor publishes with DSUB ITI-54, DSUBm ITI-111 or HL7 v2 MDM_T02; a Subscriber and Notification Recipient actor subscribes with DSUB ITI-52 or DSUBm ITI-110, is notified with DSUB ITI-53, DSUBm ITI-112 or HL7 v2 MDM_T01, then fetches with ITI-18/43 or ITI-67/68](images/broker_hexagonal.svg)
As with the document feed, the actors stay the same and the format varies: one publisher, one subscriber, and topics
in SOAP or FHIR or messages in HL7 v2. Every style sends an **anemic event**: it says a document exists, and the
recipient then fetches it from the registry and repository with ITI-18 and ITI-43, or ITI-67 and ITI-68. NHS
England's Multicast Notification Service (MNS) works the same way, with an event much like `MDM_T01`
([Handbook, Chapter 9: anemic events](09-EventNotifications.md#three-kinds-of-announcement-anemic-event-event-message-and-full-payload)).

### Consequences

**Benefits:**

- **Publishers announce once.** They don't need to know who is interested.
- **Subscribers choose** which topics, patients or document types they want.
- **It grows from what exists.** A TIE already sees every `MDM_T02` and routes to every system.

**Costs:**

- **Subscriptions must be managed:** who may subscribe to what, and what happens when a subscriber is unavailable.
- **An anemic event is only a prompt.** The recipient still has to fetch the document or data.

### Known uses

- NHS England's Multicast Notification Service (MNS), a national broker for events such as new documents and
  patient changes.
- TIEs extended to send `MDM_T01` notifications to EPRs and shared care records.
- The topics and subscriptions of the [Regional Orchestration Exchange](12-EnterpriseIntegrationInfrastructure.md#regional-orchestration-exchange).

### Related patterns

- [Trust Integration Engine](12-EnterpriseIntegrationInfrastructure.md#trust-integration-engine-message-broker): the broker is often an extension of it.
- [Enterprise Document Sharing](18-DocumentAndDataSharingInfrastructure.md#enterprise-document-sharing): where the recipient fetches the document.
- [Regional Orchestration Exchange](12-EnterpriseIntegrationInfrastructure.md#regional-orchestration-exchange): grows from the TIE and the broker.
- Handbook: [Chapter 9, Publish-Subscribe Channel](09-EventNotifications.md#11-publish-subscribe-channel-every-subscriber-gets-the-event)
  and [Chapter 10, Subscriptions](10-DirectoryServicesAndRouting.md#subscriptions-the-receiver-decides).

### Further reading

- NHS England, [Interoperability Handbook](https://www.england.nhs.uk/wp-content/uploads/2017/03/interoperabilty-handbk.pdf) (2015), section 4: architecture patterns to support interoperability
- IHE, [DSUB](https://profiles.ihe.net/ITI/TF/Volume1/ch-26.html) and [DSUBm](https://profiles.ihe.net/ITI/DSUBm/)
- Gregor Hohpe and Bobby Woolf, [Publish-Subscribe Channel](https://www.enterpriseintegrationpatterns.com/patterns/messaging/PublishSubscribeChannel.html)
- Alistair Cockburn, [Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/)

## Regional Orchestration Exchange

**A Regional Orchestration Exchange (ROX) is an evolution of the [Trust Integration Engine](12-EnterpriseIntegrationInfrastructure.md#trust-integration-engine-message-broker)
and the [Topics Broker (Pub/Sub)](12-EnterpriseIntegrationInfrastructure.md#topics-broker-pubsub), at regional scale.**
Trusts, GP practices, laboratories and national services each connect to it once; it orchestrates the regional
workflow from order to result, and tells every interested party what has happened.

### Context

A region has many organisations, each with its own TIE or EHR, and shared services such as laboratories, imaging
networks and national services. Orders cross organisational boundaries: a Trust orders a test from a laboratory in
another organisation, and the result must come back to whoever asked, and to anyone else caring for the patient
([Handbook, Chapter 7](07-ImplementationPatterns.md)).

### Problem

A TIE joins the systems of one organisation. A Topics Broker (Pub/Sub) tells subscribers that something has happened,
but doesn't run a workflow. Between organisations, someone has to route each order to the right laboratory, translate
it into the form that laboratory needs, follow it until the result is back, and announce each step along the way.

### Solution

Combine the two earlier patterns, and add orchestration:

| From | Enterprise Integration Patterns | In the ROX |
|---|---|---|
| **The Trust Integration Engine** | [Message Broker](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageBroker.html), [Message Store](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageStore.html), [Message Router](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageRouter.html), [Message Translator](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageTranslator.html) | Each participant connects once; orders and results are routed, and translated between formats (HL7 v2 and FHIR) on one regional [Core Data Model](08-CoreDataModel.md) |
| **The Topics Broker (Pub/Sub)** | [Publish-Subscribe Channel](https://www.enterpriseintegrationpatterns.com/patterns/messaging/PublishSubscribeChannel.html) | Topics and subscriptions: every interested party is told about each event ([Handbook: Publish-Subscribe Channel](09-EventNotifications.md#11-publish-subscribe-channel-every-subscriber-gets-the-event)) |
| **New** | [Process Manager](https://www.enterpriseintegrationpatterns.com/patterns/messaging/ProcessManager.html) | Follows each order to its result: routes the order on to the laboratory, tracks its status, and returns the result to the order placer |
{:.grid}

#### Stricter than a TIE

A TIE accepts each system's own variant of HL7 v2 and translates **within** the format, variant to variant, which is
what most TIE work is (see [the Trust Integration Engine](#trust-integration-engine-message-broker)). The ROX is stricter. Participants send
messages that conform to the HL7 v2, FHIR and IHE models agreed for the region, and the ROX translates **between**
formats, for example from an HL7 v2 `OML_O21` to a FHIR Message and back, ideally not within them. Any local variant
is fixed at the edge, by the participant's own TIE, before it reaches the region. This keeps the regional
translations to one per format, rather than one per system.

### Structure: a hexagonal architecture

![The Regional Orchestration Exchange as a hexagonal architecture: participants send ADT and PIX, OML_O21 orders and event notifications and streams in; at the core a Process Manager, a Router and Translator (between formats, not within them), and topics and subscriptions; recipients receive ORU_R01 results, event notifications and topic event notifications](images/rox_hexagonal.svg)

- **The core** is the Process Manager, the Router and Translator (from the TIE) and the topics and subscriptions
  (from the broker).
- **The ports in** take patients (`ADT`, the PIX Patient Identity Feed), orders (`OML_O21`), and event notifications
  and streams.
- **The ports out** send results (`ORU_R01`), event notifications to a named recipient, and topic event
  notifications to every subscriber.
- **The adapters** connect each participant through its own TIE or API, in a conformant HL7 v2 or FHIR format;
  the TIE, not the ROX, deals with local variants.

### Typical flows

| Direction | Flow | Examples |
|---|---|---|
| In | Patients | `ADT`, as the PIX [Patient Identity Feed \[ITI-8\]](https://profiles.ihe.net/ITI/TF/Volume2/ITI-8.html) |
| In | Orders | `OML_O21`, from each Trust's order communications, through its TIE |
| In | Event notifications and streams | Order status, specimen events and other events raised by participants ([Handbook, Chapter 9](09-EventNotifications.md)) |
| Out | Results | `ORU_R01`, or its FHIR equivalent, to the order placer |
| Out | Event notifications | To a named recipient: an [Event Message](09-EventNotifications.md#10-event-message-notify-dont-send-the-document), such as an order status change |
| Out | Topic event notifications | To every subscriber to a topic ([Handbook, Chapter 10: Subscriptions](10-DirectoryServicesAndRouting.md#subscriptions-the-receiver-decides)) |
{:.grid}

### A mesh of ROXes

ROXes can be connected together to form a **mesh**, where each ROX handles **local delivery** to its own
participants. An order from a Trust in region A to a laboratory in region C goes to ROX A, across to ROX C, and is
delivered by ROX C; neither the Trust nor the laboratory needs to know the other's region.

![A mesh of Regional Orchestration Exchanges: four ROXes joined by Messaging Bridges, each delivering locally to its own Trusts, laboratories and GP practices inside its own information governance boundary; an order from Trust A1 reaches Laboratory C1 through ROX A and ROX C](images/rox_mesh_hexagonal.svg)

- **Joining ROXes.** Each pair is joined by a
  [Messaging Bridge](10-DirectoryServicesAndRouting.md#9-messaging-bridge-joining-two-integration-engines), and
  each ROX learns where every destination is by
  [Dynamic Discovery](10-DirectoryServicesAndRouting.md#14-dynamic-discovery-find-each-destination-when-it-is-needed)
  or [Gossip](10-DirectoryServicesAndRouting.md#15-gossip-every-engine-learns-every-route). The mesh is a
  [System of Systems](10-DirectoryServicesAndRouting.md#8-system-of-systems-systems-built-from-systems).
- **Conway's law, to a certain extent.** [Conway's law](https://www.melconway.com/Home/Conways_Law.html) says
  systems mirror the communication structures of the organisations that build them
  ([Handbook, Chapter 8](08-CoreDataModel.md#from-a-local-standard-to-a-shared-one)). A mesh uses this rather than
  fighting it: each region owns and runs its own ROX, and regions agree only how their ROXes talk to each other.
- **Information governance and data sharing.** Each ROX sits inside its own information governance (IG) boundary,
  under its own region's data sharing agreements. Local traffic stays local; only what must cross a boundary
  crosses, under an agreement between the regions, rather than one between every pair of organisations in the
  network.

### Consequences

**Benefits:**

- **Each organisation connects once** to the region, not to every partner.
- **One regional model.** Participants conform to it, and translation between formats happens in one place.
- **The workflow is visible.** The Process Manager knows where every order is, so delays can be seen and chased.
- **Everyone who needs to know is told,** through events and topics, without the order placer having to tell them.

**Costs:**

- **A regional single point of failure,** which needs high availability, and a team and governance across
  organisations.
- **Workflow state lives in the middle.** The Process Manager holds the state of every order, so its rules must be
  agreed and kept visible.
- **It depends on agreement and conformance.** The Core Data Model, the topics and the events must be agreed, and
  every participant must send conformant messages, which may mean work in its own TIE.

### Known uses

- The NW Genomics ROX, built on InterSystems Health Connect, which connects laboratories, NHS Trusts, other Genomic
  Laboratory Hubs, NHS England national services and shared care records
  ([Handbook, Chapter 7](07-ImplementationPatterns.md)). Every order and result that passes through it is also
  copied into a [Genomic Clinical Repository](15-GenomicClinicalRepository.md), a Centralised Clinical Repository
  fed by events.

### Related patterns

- [Trust Integration Engine](12-EnterpriseIntegrationInfrastructure.md#trust-integration-engine-message-broker): the ROX is its regional evolution, and each Trust's TIE
  is how it connects.
- [Topics Broker (Pub/Sub)](12-EnterpriseIntegrationInfrastructure.md#topics-broker-pubsub): the source of its topics and
  subscriptions.
- [Cross-Community Document Sharing](18-DocumentAndDataSharingInfrastructure.md#cross-community-document-sharing): another way of joining communities, for
  queries rather than workflow.
- [Health Information Exchange](18-DocumentAndDataSharingInfrastructure.md#health-information-exchange): the ROX's events can feed a
  [Centralised Clinical Repository](18-DocumentAndDataSharingInfrastructure.md#centralised-a-centralised-clinical-repository).

### Further reading

- NHS England, [Interoperability Handbook](https://www.england.nhs.uk/wp-content/uploads/2017/03/interoperabilty-handbk.pdf) (2015), section 4: architecture patterns to support interoperability
- Melvin Conway, [Conway's Law](https://www.melconway.com/Home/Conways_Law.html)
- Gregor Hohpe and Bobby Woolf, [Process Manager](https://www.enterpriseintegrationpatterns.com/patterns/messaging/ProcessManager.html)
- Alistair Cockburn, [Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/)
