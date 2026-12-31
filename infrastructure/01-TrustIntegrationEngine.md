# 1. Trust Integration Engine

*Health Infrastructure Patterns, pattern 1*

**A Trust Integration Engine (TIE) is a [Message Broker](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageBroker.html)
with a [Message Store](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageStore.html), and with
routing and transformation in between.** Each of a Trust's systems connects to it once, in its own variant of HL7 v2,
and the TIE delivers each message to every system that needs it, in the variant that system expects.

## Context

An NHS Trust runs many systems: a Patient Administration System (PAS), an Electronic Patient Record (EPR) or order
communications system, laboratory and radiology systems (LIMS and RIS), an electronic document management system
(EDMS) and many departmental systems. Most of them exchange data as HL7 v2 messages, and most were bought at different
times, from different suppliers, against different versions of HL7 v2
([Handbook, Chapter 2: an NHS Trust](../02-DistributedIntegrationPatterns.md#nhs-trust)).

## Problem

Joined directly, every system would need an interface to every other, and each interface would have to cope with the
other system's variant of HL7 v2: its version (2.3, 2.4, 2.5.1), its optional segments and Z-segments, its local code
sets and its identifiers. The number of interfaces grows with the square of the number of systems, and changing one
system means changing every interface to it.

## Solution

Put a Message Broker at the centre. Each system has one point-to-point channel to the broker, and the broker decides
where each message goes and what it must look like when it gets there. Inside, the TIE combines four
[Enterprise Integration Patterns](https://www.enterpriseintegrationpatterns.com/):

| Pattern | In the TIE |
|---|---|
| [Message Broker](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageBroker.html) | The hub: senders and receivers know only the TIE, not each other |
| [Message Store](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageStore.html) | Every message is kept, as received and as sent. In a TIE the store also works as the **message queue**: a message waits there until its recipient accepts it, so a system that is down misses nothing, and any message can be viewed, audited and resent |
| [Message Router](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageRouter.html) | Decides who receives each message, usually by its type and content ([Handbook: Content-Based Router](../09-DirectoryServicesAndRouting.md#3-content-based-router-one-inbound-channel-many-destinations)) |
| [Message Translator](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageTranslator.html) | Transforms each message into the recipient's variant: version, segments, code sets and identifiers ([Handbook: Message Translator](../06-ImplementationPatterns.md#2-message-translator-any-format-in-the-regional-standard-out)) |
{:.grid}

The channels are [Point-to-Point Channels](https://www.enterpriseintegrationpatterns.com/patterns/messaging/PointToPointChannel.html),
usually HL7 v2 over MLLP, sometimes files or web services. Translating between variants of HL7 v2 on these channels is
the most common work a TIE does: a PAS sending HL7 v2.3 `ADT` to a LIMS that expects v2.5.1, or an order placed as
`ORM_O01` delivered to a laboratory system that takes `OML_O21`.

Products used as TIEs in the NHS include InterSystems Health Connect, Rhapsody and Mirth Connect.

## Structure: a hexagonal architecture

![The Trust Integration Engine as a hexagonal architecture: at the core a Message Store, a Message Router and a Message Translator; inbound adapters for the PAS (ADT, the PIX Patient Identity Feed), the EPR (ORM_O01, OML_O21), the LIMS (ORU_R01) and document sources; outbound adapters distributing ADT, orders, results and MDM_T02 documents](../images/tie_hexagonal.svg)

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

## Typical flows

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
([Handbook, Chapter 8: three kinds of message](../08-EventNotifications.md#three-kinds-of-message-command-event-and-document)).

## Consequences

**Benefits:**

- **Each system connects once.** A new system needs one interface, to the TIE, not one to every partner.
- **Variants stay at the edge.** Each system keeps its own variant of HL7 v2; the TIE translates.
- **Nothing is lost.** The Message Store queues messages for systems that are down, and keeps a record of every
  exchange for audit, support and resending ([Handbook: Wire Tap](../06-ImplementationPatterns.md#12-wire-tap-an-audit-record-of-every-exchange)).
- **Routing is configuration.** A new recipient for results is a new route, not a new project.

**Costs:**

- **A single point of failure.** Every exchange goes through the TIE, so it needs high availability and a team to
  run it.
- **Logic collects in the middle.** Business rules creep into routes and translations, where they are hard to see and
  to test.
- **Translations multiply.** Without a common model, each sender and receiver pair needs its own mapping. A Trust
  standard, or a regional one such as the [Core Data Model](../07-CoreDataModel.md), reduces this to one mapping per
  system.
- **Copies everywhere.** A TIE pushes messages. Every result and document is copied into every system that receives
  it, and there is no single place to ask what exists for a patient. That is the problem the next pattern solves.

## Known uses

- Most NHS Trusts run a TIE to join their PAS, EPR, LIMS, RIS and EDMS
  ([Handbook, Introduction](../00-Introduction.md)).
- The same middleware is used at regional level: the NW Genomics Regional Orchestration Exchange (ROX) runs on
  InterSystems Health Connect, and can run as one more production on a Trust's TIE
  ([Handbook, Chapter 6](../06-ImplementationPatterns.md#the-rox-is-an-intermediary)).

## Related patterns

- A TIE is often extended into a [Message/Topic Broker](02-XDSDocumentSharing.md#notifications-a-messagetopic-broker)
  for document notifications (DSUB, DSUBm or `MDM_T01`).
- The [Regional Orchestration Exchange](04-RegionalOrchestrationExchange.md) is the TIE's regional evolution.
- Two TIEs are joined with a [Messaging Bridge](../09-DirectoryServicesAndRouting.md#9-messaging-bridge-joining-two-integration-engines).
- **Next: [IHE XDS, Cross-Enterprise Document Sharing](02-XDSDocumentSharing.md).** Instead of pushing a copy of
  every document to every system, documents are registered once and fetched when needed.

## Further reading

- NHS England, [Interoperability Handbook](https://www.england.nhs.uk/wp-content/uploads/2017/03/interoperabilty-handbk.pdf) (2015), section 4: architecture patterns to support interoperability
- Gregor Hohpe and Bobby Woolf, [Enterprise Integration Patterns](https://www.enterpriseintegrationpatterns.com/)
- Alistair Cockburn, [Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/)
- IHE, [Patient Identifier Cross-referencing (PIX)](https://profiles.ihe.net/ITI/TF/Volume1/ch-5.html)

See [the journey](index.md#the-journey-evolved-not-designed) for how this pattern fits with the others, and what comes next.
