# 4. Regional Orchestration Exchange

*Health Infrastructure Patterns, pattern 4*

**A Regional Orchestration Exchange (ROX) is an evolution of the [Trust Integration Engine](01-TrustIntegrationEngine.md)
and the [Message/Topic Broker](02-XDSDocumentSharing.md#notifications-a-messagetopic-broker), at regional scale.**
Trusts, GP practices, laboratories and national services each connect to it once; it orchestrates the regional
workflow from order to result, and tells every interested party what has happened.

## Context

A region has many organisations, each with its own TIE or EHR, and shared services such as laboratories, imaging
networks and national services. Orders cross organisational boundaries: a Trust orders a test from a laboratory in
another organisation, and the result must come back to whoever asked, and to anyone else caring for the patient
([Handbook, Chapter 6](../06-ImplementationPatterns.md)).

## Problem

A TIE joins the systems of one organisation. A Message/Topic Broker tells subscribers that something has happened,
but doesn't run a workflow. Between organisations, someone has to route each order to the right laboratory, translate
it into the form that laboratory needs, follow it until the result is back, and announce each step along the way.

## Solution

Combine the two earlier patterns, and add orchestration:

| From | Enterprise Integration Patterns | In the ROX |
|---|---|---|
| **The Trust Integration Engine** | [Message Broker](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageBroker.html), [Message Store](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageStore.html), [Message Router](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageRouter.html), [Message Translator](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageTranslator.html) | Each participant connects once; orders and results are routed, and translated between formats (HL7 v2 and FHIR) on one regional [Core Data Model](../07-CoreDataModel.md) |
| **The Message/Topic Broker** | [Publish-Subscribe Channel](https://www.enterpriseintegrationpatterns.com/patterns/messaging/PublishSubscribeChannel.html) | Topics and subscriptions: every interested party is told about each event ([Handbook: Publish-Subscribe Channel](../08-EventNotifications.md#11-publish-subscribe-channel-every-subscriber-gets-the-event)) |
| **New** | [Process Manager](https://www.enterpriseintegrationpatterns.com/patterns/messaging/ProcessManager.html) | Follows each order to its result: routes the order on to the laboratory, tracks its status, and returns the result to the order placer |
{:.grid}

### Stricter than a TIE

A TIE accepts each system's own variant of HL7 v2 and translates **within** the format, variant to variant, which is
what most TIE work is ([pattern 1](01-TrustIntegrationEngine.md#solution)). The ROX is stricter. Participants send
messages that conform to the HL7 v2, FHIR and IHE models agreed for the region, and the ROX translates **between**
formats, for example from an HL7 v2 `OML_O21` to a FHIR Message and back, ideally not within them. Any local variant
is fixed at the edge, by the participant's own TIE, before it reaches the region. This keeps the regional
translations to one per format, rather than one per system.

## Structure: a hexagonal architecture

![The Regional Orchestration Exchange as a hexagonal architecture: participants send ADT and PIX, OML_O21 orders and event notifications and streams in; at the core a Process Manager, a Router and Translator (between formats, not within them), and topics and subscriptions; recipients receive ORU_R01 results, event notifications and topic event notifications](../images/rox_hexagonal.svg)

- **The core** is the Process Manager, the Router and Translator (from the TIE) and the topics and subscriptions
  (from the broker).
- **The ports in** take patients (`ADT`, the PIX Patient Identity Feed), orders (`OML_O21`), and event notifications
  and streams.
- **The ports out** send results (`ORU_R01`), event notifications to a named recipient, and topic event
  notifications to every subscriber.
- **The adapters** connect each participant through its own TIE or API, in a conformant HL7 v2 or FHIR format;
  the TIE, not the ROX, deals with local variants.

## Typical flows

| Direction | Flow | Examples |
|---|---|---|
| In | Patients | `ADT`, as the PIX [Patient Identity Feed \[ITI-8\]](https://profiles.ihe.net/ITI/TF/Volume2/ITI-8.html) |
| In | Orders | `OML_O21`, from each Trust's order communications, through its TIE |
| In | Event notifications and streams | Order status, specimen events and other events raised by participants ([Handbook, Chapter 8](../08-EventNotifications.md)) |
| Out | Results | `ORU_R01`, or its FHIR equivalent, to the order placer |
| Out | Event notifications | To a named recipient: an [Event Message](../08-EventNotifications.md#10-event-message-notify-dont-send-the-document), such as an order status change |
| Out | Topic event notifications | To every subscriber to a topic ([Handbook, Chapter 9: Subscriptions](../09-DirectoryServicesAndRouting.md#subscriptions-the-receiver-decides)) |
{:.grid}

## A mesh of ROXes

ROXes can be connected together to form a **mesh**, where each ROX handles **local delivery** to its own
participants. An order from a Trust in region A to a laboratory in region C goes to ROX A, across to ROX C, and is
delivered by ROX C; neither the Trust nor the laboratory needs to know the other's region.

![A mesh of Regional Orchestration Exchanges: four ROXes joined by Messaging Bridges, each delivering locally to its own Trusts, laboratories and GP practices inside its own information governance boundary; an order from Trust A1 reaches Laboratory C1 through ROX A and ROX C](../images/rox_mesh_hexagonal.svg)

- **Joining ROXes.** Each pair is joined by a
  [Messaging Bridge](../09-DirectoryServicesAndRouting.md#9-messaging-bridge-joining-two-integration-engines), and
  each ROX learns where every destination is by
  [Dynamic Discovery](../09-DirectoryServicesAndRouting.md#14-dynamic-discovery-find-each-destination-when-it-is-needed)
  or [Gossip](../09-DirectoryServicesAndRouting.md#15-gossip-every-engine-learns-every-route). The mesh is a
  [System of Systems](../09-DirectoryServicesAndRouting.md#8-system-of-systems-systems-built-from-systems).
- **Conway's law, to a certain extent.** [Conway's law](https://www.melconway.com/Home/Conways_Law.html) says
  systems mirror the communication structures of the organisations that build them
  ([Handbook, Chapter 7](../07-CoreDataModel.md#from-a-local-standard-to-a-shared-one)). A mesh uses this rather than
  fighting it: each region owns and runs its own ROX, and regions agree only how their ROXes talk to each other.
- **Information governance and data sharing.** Each ROX sits inside its own information governance (IG) boundary,
  under its own region's data sharing agreements. Local traffic stays local; only what must cross a boundary
  crosses, under an agreement between the regions, rather than one between every pair of organisations in the
  network.

## Consequences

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

## Known uses

- The NW Genomics ROX, built on InterSystems Health Connect, which connects laboratories, NHS Trusts, other Genomic
  Laboratory Hubs, NHS England national services and shared care records
  ([Handbook, Chapter 6](../06-ImplementationPatterns.md)). Every order and result that passes through it is also
  copied into a [Genomic Clinical Repository](../13-GenomicClinicalRepository.md), a Centralised Clinical Repository
  fed by events.

## Related patterns

- [Trust Integration Engine](01-TrustIntegrationEngine.md): the ROX is its regional evolution, and each Trust's TIE
  is how it connects.
- [Message/Topic Broker](02-XDSDocumentSharing.md#notifications-a-messagetopic-broker): the source of its topics and
  subscriptions.
- [XCA](02-XDSDocumentSharing.md#across-communities-xca-and-scatter-gather): another way of joining communities, for
  queries rather than workflow.
- [Health Information Exchange](03-HealthInformationExchange.md): the ROX's events can feed a
  [Centralised Clinical Repository](03-HealthInformationExchange.md#centralised-a-centralised-clinical-repository).

## Further reading

- NHS England, [Interoperability Handbook](https://www.england.nhs.uk/wp-content/uploads/2017/03/interoperabilty-handbk.pdf) (2015), section 4: architecture patterns to support interoperability
- Melvin Conway, [Conway's Law](https://www.melconway.com/Home/Conways_Law.html)
- Gregor Hohpe and Bobby Woolf, [Process Manager](https://www.enterpriseintegrationpatterns.com/patterns/messaging/ProcessManager.html)
- Alistair Cockburn, [Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/)

See [the journey](index.md#the-journey-evolved-not-designed) for how this pattern fits with the others, and what comes next.
