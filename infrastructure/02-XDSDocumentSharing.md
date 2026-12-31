# 2. IHE XDS: Cross-Enterprise Document Sharing

*Health Infrastructure Patterns, pattern 2*

**IHE [Cross-Enterprise Document Sharing (XDS)](https://profiles.ihe.net/ITI/TF/Volume1/ch-10.html) can be thought
of as an electronic document management system (EDMS), logically split into a Document Registry and a Document
Repository, with a document feed in and a standard API out.** Documents are registered once and fetched when they
are needed, instead of being pushed as a copy to every system.

## Context

A Trust's systems produce documents: letters, discharge summaries, clinic notes, and laboratory and radiology
reports. A [Trust Integration Engine](01-TrustIntegrationEngine.md) delivers them as messages, usually `MDM_T02`
or `ORU_R01` with an embedded PDF, and most Trusts keep them in an EDMS. Clinicians in other organisations, such as
GP practices, other Trusts and the ICS shared care record, need to see them too.

## Problem

Pushing documents means copying them. Every system that receives a document keeps its own copy, corrections have to
chase every copy, and there is no single place to ask what documents exist for a patient. Across organisations it
gets worse: a TIE pushes within a Trust, but the other organisations don't know in advance which documents they will
need.

## Solution

Keep each document in one place, register what it is, and let consumers find it and fetch it when they need it.
XDS does this with two core actors, which are the two halves of an EDMS:

| Actor | What it holds | In an EDMS |
|---|---|---|
| **Document Registry** | Metadata about each document: the patient, the type, the author, the date, where it is held | The index |
| **Document Repository** | The documents themselves | The store |
{:.grid}

The split is **logical**. One EDMS product can play both actors, or they can be **physically split**: one registry
for a region or a country, indexing documents held in many repositories, one per organisation. Either way, the
repository registers each document's metadata with the registry through
[Register Document Set-b \[ITI-42\]](https://profiles.ihe.net/ITI/TF/Volume2/ITI-42.html).

**XDS may itself be a facade.** The registry and repository are IHE actors, defined by what they do at their
interfaces, not by how they store anything. Many EDMS products keep documents in their own store and index, and
added XDS later as a **facade** in front of them, translating XDS transactions and metadata to and from their own.
Others implement the actors natively. To the systems around it, the difference doesn't show.

Around the core are two feeds in and a standard API out:

- **Patient identity feed.** The registry needs to know the patient. The PAS sends it, usually through the TIE, as
  HL7 v2 `ADT`: the IHE PIX [Patient Identity Feed \[ITI-8\]](https://profiles.ihe.net/ITI/TF/Volume2/ITI-8.html).
- **Document feed.** The official IHE feed is
  [Provide and Register Document Set-b \[ITI-41\]](https://profiles.ihe.net/ITI/TF/Volume2/ITI-41.html), or its FHIR
  equivalent in [MHD](https://profiles.ihe.net/ITI/MHD/),
  [Provide Document Bundle \[ITI-65\]](https://profiles.ihe.net/ITI/MHD/ITI-65.html). In practice, **HL7 v2 `MDM_T02`
  is generally accepted** as the document feed: it is what most EPRs, LIMS and TIEs already send, and the EDMS maps it
  to the same metadata.
- **Standard API.** Document consumers find documents in the registry and retrieve them from the repository, with
  [Registry Stored Query \[ITI-18\]](https://profiles.ihe.net/ITI/TF/Volume2/ITI-18.html) and
  [Retrieve Document Set \[ITI-43\]](https://profiles.ihe.net/ITI/TF/Volume2/ITI-43.html) (SOAP), or with MHD's
  [Find Document References \[ITI-67\]](https://profiles.ihe.net/ITI/MHD/ITI-67.html) and
  [Retrieve Document \[ITI-68\]](https://profiles.ihe.net/ITI/MHD/ITI-68.html) (FHIR REST).

## Structure: a hexagonal architecture

![IHE XDS as a hexagonal architecture: an EDMS whose core is a Document Registry and a Document Repository, joined by ITI-42; a Patient Identity Source sends ADT (PIX ITI-8); one Document Source actor sends the same document as HL7 v2 MDM_T02 or XDS ITI-41; one Document Consumer actor finds (ITI-18) and retrieves (ITI-43); the data model is the same in every format](../images/xds_hexagonal.svg)

- **The core** is the Document Registry and the Document Repository. The dashed line between them is the logical
  split, which may also be a physical one.
- **The ports** are the patient identity feed, the document feed, and the find and retrieve API.
- **The adapters** connect each system: the TIE for `ADT` and `MDM_T02`, an XDS document source for ITI-41, and
  each consumer through the XDS API.

### One actor, several formats

The diagram draws each **actor** once. A Document Source, the document producer, is one actor whether it is an
EPR, a LIMS, a RIS or an app; what varies is the **format** it uses to provide the document: HL7 v2 `MDM_T02`
through the TIE, or XDS ITI-41. The choice is not binary, and it is not a choice of data. The document and its
metadata are effectively the same data model in every format:

| Metadata | HL7 v2 `MDM_T02` | XDS DocumentEntry | FHIR `DocumentReference` (MHD) |
|---|---|---|---|
| Patient | `PID-3` | `patientId` | `subject` |
| Unique document id | `TXA-12` Unique Document Number | `uniqueId` | `masterIdentifier` |
| Document type | `TXA-2` Document Type | `typeCode` | `type` |
| Author | `TXA-9` Originator Code/Name | `author` | `author` |
| The document | `OBX-5`, encapsulated data | the document, in the repository | `content.attachment`, or a `Binary` |
{:.grid}

So a producer can start with the format it already has, usually `MDM_T02`, and move to another without changing what
it says. The same holds for the Document Consumer: one actor, the same query and the same metadata, in SOAP or, with
[MHD](#modernising-xds-mhd-adds-a-fhir-api), in FHIR.

Compared with the [Trust Integration Engine](01-TrustIntegrationEngine.md#structure-a-hexagonal-architecture), the
hexagon has turned around. The TIE's outbound ports **push** messages to systems; the XDS outbound ports are an API
that consumers **pull** from.

## Typical flows

| Flow | From, to | Transaction |
|---|---|---|
| Patient identity | PAS, through the TIE, to the registry | `ADT` as PIX ITI-8 |
| Document in | EPR, LIMS or RIS, through the TIE, to the repository | `MDM_T02` (generally accepted), or `ORU_R01` with an embedded PDF |
| Document in, IHE | XDS document source to the repository | ITI-41, or MHD ITI-65 or ITI-105 ([below](#modernising-xds-mhd-adds-a-fhir-api)) |
| Register | Repository to registry | ITI-42 |
| Find | Consumer to registry | ITI-18, or MHD ITI-67 |
| Retrieve | Consumer to repository | ITI-43, or MHD ITI-68 |
{:.grid}

## Modernising XDS: MHD adds a FHIR API

XDS's API is SOAP web services, which suits an EPR or a shared care record platform but not a web or mobile app.
IHE [Mobile access to Health Documents (MHD)](https://profiles.ihe.net/ITI/MHD/) offers the same document sharing
through FHIR REST: a document's metadata is a `DocumentReference`, the document is a `Binary` (or an attachment), and
submission sets and folders are `List` resources.

| Interaction | XDS (SOAP) | MHD (FHIR REST) |
|---|---|---|
| Provide a document | [ITI-41](https://profiles.ihe.net/ITI/TF/Volume2/ITI-41.html) Provide and Register Document Set-b | [ITI-65](https://profiles.ihe.net/ITI/MHD/ITI-65.html) Provide Document Bundle: a FHIR transaction `POST`; or [ITI-105](https://profiles.ihe.net/ITI/MHD/ITI-105.html) Simplified Publish: one `DocumentReference`, `POST`ed with the document in it |
| Find documents | [ITI-18](https://profiles.ihe.net/ITI/TF/Volume2/ITI-18.html) Registry Stored Query | [ITI-67](https://profiles.ihe.net/ITI/MHD/ITI-67.html) Find Document References: `GET DocumentReference?patient=...`; and [ITI-66](https://profiles.ihe.net/ITI/MHD/ITI-66.html) Find Document Lists |
| Retrieve a document | [ITI-43](https://profiles.ihe.net/ITI/TF/Volume2/ITI-43.html) Retrieve Document Set | [ITI-68](https://profiles.ihe.net/ITI/MHD/ITI-68.html) Retrieve Document: `GET` the document's URL |
{:.grid}

**Modernising doesn't mean replacing.** There are several ways to add MHD:

- **MHD directly on the registry and repository**, shown below. ITI-65, or the simpler ITI-105, goes straight to
  the Document Repository, which also acts as the MHD Document Recipient and registers the document with ITI-42,
  just as it does for ITI-41. The registry answers ITI-67 and the repository ITI-68.
- **An MHD facade in front of XDS.** The MHD Document Recipient is grouped with an XDS Document Source, so an ITI-65
  is passed on as ITI-41, and the MHD Document Responder with an XDS Document Consumer, so ITI-67 and ITI-68 are
  answered with ITI-18 and ITI-43. The facade is a
  [Message Translator](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageTranslator.html),
  mapping FHIR `DocumentReference` to and from XDS metadata. Where XDS is itself a facade over an EDMS, this adds a
  second layer of translation.
- **MHD added to the EDMS directly**, alongside its XDS interface, so both translate to and from the EDMS's own
  store and index.
- **A native FHIR document server**, holding `DocumentReference` and `Binary` resources, with an XDS facade kept for
  the systems that still need it.

![XDS modernised with IHE MHD: the same Document Registry and Document Repository over the EDMS's store and index; MHD ports go straight to them, ITI-65 or ITI-105 to the repository (which registers with ITI-42), ITI-67 to the registry and ITI-68 to the repository; one Document Source actor can now provide the same document as HL7 v2 MDM_T02, XDS ITI-41 or MHD ITI-65, and one Document Consumer actor can find and retrieve with XDS (ITI-18, ITI-43) or MHD (ITI-67, ITI-68)](../images/xds_mhd_hexagonal.svg)

This is where the hexagonal architecture pays off. The core is the document store and index, whether they are XDS
actors or an EDMS's own; XDS and MHD are **ports and adapters** on it, and a facade is simply an adapter. However MHD
is added, the core doesn't change. MHD adds **new ports**: an ITI-65 and ITI-105 port in, and ITI-67 and ITI-68 ports out. The actors don't change either: the same
Document Source gains a third format, and the same Document Consumer a second. The XDS ports stay, so existing EPRs and the TIE carry on
as before, and systems move to FHIR one at a time. The patient identity feed can modernise the same way, with
[PIXm](https://profiles.ihe.net/ITI/PIXm/) or [PMIR](https://profiles.ihe.net/ITI/PMIR/) in FHIR alongside the HL7 v2
`ADT` feed.

## Across communities: XCA and Scatter-Gather

An XDS registry serves one **community**: a Trust, a region or a country, with one patient identity domain. To find
documents held in other communities, IHE adds
[Cross-Community Access (XCA)](https://profiles.ihe.net/ITI/TF/Volume1/ch-18.html). Each community gets two gateways:

| Actor | Role | Transactions |
|---|---|---|
| **Initiating Gateway** | Takes a local consumer's query or retrieve, sends it to every other community, and combines the answers | Receives ITI-18 and ITI-43 locally; sends ITI-38 and ITI-39 |
| **Responding Gateway** | Answers other communities' queries and retrieves from its own registry and repositories | Receives [Cross Gateway Query \[ITI-38\]](https://profiles.ihe.net/ITI/TF/Volume2/ITI-38.html) and [Cross Gateway Retrieve \[ITI-39\]](https://profiles.ihe.net/ITI/TF/Volume2/ITI-39.html) |
{:.grid}

**The Enterprise Integration Pattern is [Scatter-Gather](https://www.enterpriseintegrationpatterns.com/patterns/messaging/BroadcastAggregate.html).**
The Initiating Gateway broadcasts each query to every Responding Gateway (the scatter), then an
[Aggregator](https://www.enterpriseintegrationpatterns.com/patterns/messaging/Aggregator.html) combines the replies into
one answer for the consumer (the gather). Each gateway is also a
[Messaging Gateway](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessagingGateway.html): it hides
the other communities behind the interface the consumer already uses, so the consumer asks once, with ITI-18 and
ITI-43, for local and remote documents alike.

![IHE XCA as a hexagonal architecture: in community A, a document consumer asks once through ITI-18 and ITI-43; the Initiating Gateway scatters ITI-38 queries and ITI-39 retrieves to the Responding Gateways of communities B and C and gathers the answers](../images/xca_hexagonal.svg)

In the hexagon, XCA adds a port on each side of the community: an outbound port for the Initiating Gateway, and an
inbound port for the Responding Gateway, which other communities' Initiating Gateways call. The core, the registry and
the repository, doesn't change.

Each community has its own patient identifiers, so the gateways must also agree which patient is meant. That is
[Cross-Community Patient Discovery (XCPD)](https://profiles.ihe.net/ITI/TF/Volume1/ch-27.html), the cross-community
counterpart of the PIX feed.

### XCA with MHD: SOAP and RESTful side by side

The same Scatter-Gather works with FHIR, and it isn't a choice between SOAP and REST. Each party decides for itself:

- **The document consumer** can find and retrieve with ITI-18 and ITI-43 (SOAP), or with MHD
  [ITI-67](https://profiles.ihe.net/ITI/MHD/ITI-67.html) and [ITI-68](https://profiles.ihe.net/ITI/MHD/ITI-68.html)
  (RESTful). The Initiating Gateway can offer both, so an EPR can keep its SOAP interface while a new app uses FHIR.
- **The Initiating Gateway** scatters each request to every community in the interface that community offers, and
  gathers the answers into one reply, whichever interface the consumer used.
- **Each Responding Gateway** chooses too. An existing one can stick with SOAP (ITI-38 and ITI-39), one can offer
  both, and a new one may decide to offer only RESTful MHD (ITI-67 and ITI-68).

MHD's [Target Communities Option](https://profiles.ihe.net/ITI/MHD/1332_actor_options.html) adds the
`homeCommunityId`, so each RESTful result says which community holds the document, as XCA's results do.

![XCA with SOAP and RESTful side by side: the Document Consumer can use ITI-18/43 (SOAP) or ITI-67/68 (RESTful); the Initiating Gateway scatters to community B, which stays with SOAP (ITI-38, ITI-39), community C, which offers both, and community D, a new Responding Gateway that is RESTful only (ITI-67, ITI-68), and gathers the answers](../images/xca_mhd_hexagonal.svg)

As with the document feed, the actors stay the same and the format varies: one consumer, one Initiating Gateway,
one Responding Gateway per community, each with SOAP ports, RESTful ports or both. This is how XCA can modernise one
community at a time.

## Notifications: a Message/Topic Broker

XDS is pull: consumers fetch what they know to look for. To know that a new document exists, they need a
notification, and that needs a **Message/Topic Broker**: a
[Message Broker](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageBroker.html) with a
[Publish-Subscribe Channel](https://www.enterpriseintegrationpatterns.com/patterns/messaging/PublishSubscribeChannel.html).
A publisher announces each document once, and every subscriber interested in it is told. The broker is often
implemented as an **extension of the [Trust Integration Engine](01-TrustIntegrationEngine.md)**, which already sees
every `MDM_T02` and already routes to every system.

| Style | Subscribe | Notify | Publish to the broker |
|---|---|---|---|
| **Topics, SOAP:** IHE [Document Metadata Subscription (DSUB)](https://profiles.ihe.net/ITI/TF/Volume1/ch-26.html) | [ITI-52](https://profiles.ihe.net/ITI/TF/Volume2/ITI-52.html) Document Metadata Subscribe | [ITI-53](https://profiles.ihe.net/ITI/TF/Volume2/ITI-53.html) Document Metadata Notify | [ITI-54](https://profiles.ihe.net/ITI/TF/Volume2/ITI-54.html) Document Metadata Publish |
| **Topics, FHIR:** IHE [Document Subscription for Mobile (DSUBm)](https://profiles.ihe.net/ITI/DSUBm/) | [ITI-110](https://profiles.ihe.net/ITI/DSUBm/ITI-110.html) Resource Subscription | [ITI-112](https://profiles.ihe.net/ITI/DSUBm/ITI-112.html) Resource Notify | [ITI-111](https://profiles.ihe.net/ITI/DSUBm/ITI-111.html) Resource Publish |
| **Messages:** HL7 v2 | Configured as a route in the TIE | `MDM_T01`, the document notification without the document | `MDM_T02`, the document feed itself |
{:.grid}

![A Message/Topic Broker for document notifications, often an extension of the TIE: a Publisher actor publishes with DSUB ITI-54, DSUBm ITI-111 or HL7 v2 MDM_T02; a Subscriber and Notification Recipient actor subscribes with DSUB ITI-52 or DSUBm ITI-110, is notified with DSUB ITI-53, DSUBm ITI-112 or HL7 v2 MDM_T01, then fetches with ITI-18/43 or ITI-67/68](../images/broker_hexagonal.svg)

As with the document feed, the actors stay the same and the format varies: one publisher, one subscriber, and topics
in SOAP or FHIR or messages in HL7 v2. Every style sends an **anemic event**: it says a document exists, and the
recipient then fetches it from the registry and repository with ITI-18 and ITI-43, or ITI-67 and ITI-68. NHS
England's Multicast Notification Service (MNS) works the same way, with an event much like `MDM_T01`
([Handbook, Chapter 8: anemic events](../08-EventNotifications.md#three-kinds-of-announcement-anemic-event-event-message-and-full-payload)).

## Consequences

**Benefits:**

- **One copy.** Each document is held once, and a correction replaces it in one place.
- **One place to ask.** The registry answers what documents exist for a patient, across every repository it
  indexes.
- **Consumers choose.** Systems fetch what they need when they need it, instead of receiving everything in advance.
- **It scales out.** With a physical split, each organisation keeps its own repository and a shared registry joins
  them; [XCA](#across-communities-xca-and-scatter-gather) joins communities, each with its own registry.

**Costs:**

- **The registry depends on patient identity.** It is only as good as the PIX feed and the patient matching behind it.
- **Metadata must be agreed.** Document types, classes and codes have to be agreed between organisations, or
  consumers can't find what they need.
- **Documents, not data.** A document is read by a person. Structured results still need messages or APIs
  ([Handbook, Chapter 8: three kinds of message](../08-EventNotifications.md#three-kinds-of-message-command-event-and-document)).
- **Pull needs a prompt.** Consumers only fetch what they know to look for, so XDS is often paired with a
  [Message/Topic Broker](#notifications-a-messagetopic-broker): in England, the Multicast Notification Service (MNS) sends an anemic event, much like `MDM_T01`,
  saying a document exists ([Handbook, Chapter 8: anemic events](../08-EventNotifications.md#three-kinds-of-announcement-anemic-event-event-message-and-full-payload)).

## Known uses

- Trust EDMS products, which act as both registry and repository and take `MDM_T02` from the TIE.
- England's [National Record Locator](https://digital.nhs.uk/services/national-record-locator) follows the registry
  half of the pattern: it holds pointers to records, which stay with the organisations that hold them.
- Regional shared care records, which index or hold documents from many organisations
  ([Handbook, Chapter 12](../12-SharedCareRecordsAndSPR.md)).

## Related patterns

- [Trust Integration Engine](01-TrustIntegrationEngine.md): the usual source of the patient identity feed and
  the `MDM_T02` document feed.
- [MHD](#modernising-xds-mhd-adds-a-fhir-api): the same pattern with a FHIR REST API (`DocumentReference`,
  `Binary`), added as a facade over XDS, directly to an EDMS, or natively.
- [XCA](#across-communities-xca-and-scatter-gather): XDS across communities, using the EIP Scatter-Gather, with
  ITI-38 and ITI-39 or MHD's ITI-67 and ITI-68.
- [Message/Topic Broker](#notifications-a-messagetopic-broker): notifications with DSUB, DSUBm or `MDM_T01`, often
  an extension of the TIE.

- **Next: [Health Information Exchange](03-HealthInformationExchange.md).**

## Further reading

- NHS England, [Interoperability Handbook](https://www.england.nhs.uk/wp-content/uploads/2017/03/interoperabilty-handbk.pdf) (2015), section 4: architecture patterns to support interoperability
- IHE, [Cross-Enterprise Document Sharing (XDS.b)](https://profiles.ihe.net/ITI/TF/Volume1/ch-10.html)
- IHE, [Mobile access to Health Documents (MHD)](https://profiles.ihe.net/ITI/MHD/)
- IHE, [PIXm](https://profiles.ihe.net/ITI/PIXm/) and [PMIR](https://profiles.ihe.net/ITI/PMIR/)
- IHE, [Cross-Community Access (XCA)](https://profiles.ihe.net/ITI/TF/Volume1/ch-18.html)
- IHE, [DSUB](https://profiles.ihe.net/ITI/TF/Volume1/ch-26.html) and [DSUBm](https://profiles.ihe.net/ITI/DSUBm/)
- Gregor Hohpe and Bobby Woolf, [Scatter-Gather](https://www.enterpriseintegrationpatterns.com/patterns/messaging/BroadcastAggregate.html)
- Alistair Cockburn, [Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/)

See [the journey](index.md#the-journey-evolved-not-designed) for how this pattern fits with the others, and what comes next.
