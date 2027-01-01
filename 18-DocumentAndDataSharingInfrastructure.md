# Document and Data Sharing Infrastructure

*Health infrastructure patterns for sharing: documents and data between organisations and communities.*

The earlier chapters of Part 3 describe how documents and data are shared: document and data APIs
([Chapter 13](13-APIImplementationPatterns.md)), regional shared care records and the Single Patient Record
([Chapter 14](14-SharedCareRecordsAndSPR.md)), a clinical repository ([Chapter 15](15-GenomicClinicalRepository.md)),
and security ([Chapter 17](17-SecurityConsiderations.md)). This chapter brings them together as the infrastructure the
NHS builds, buys and runs to share them:

| Pattern | What it is |
|---|---|
| [Enterprise Document Sharing](#enterprise-document-sharing) | An EDMS logically split into a Document Registry and a Document Repository, with a document feed in (`MDM_T02`, ITI-41 or ITI-65) and a standard API out. Implemented with IHE XDS (SOAP), MHD (FHIR), or both |
| [Cross-Community Document Sharing](#cross-community-document-sharing) | Registries and repositories in different communities joined with Scatter-Gather, so a consumer asks once: IHE XCA (SOAP), MHD (FHIR), or both |
| [Health Information Exchange](#health-information-exchange) | Joining many organisations' records: the EHR and its APIs, a Master Patient Index, and either federated (Scatter-Gather over EHR APIs) or a Centralised Clinical Repository |
{:.grid}

These are three of the six health infrastructure patterns introduced in
[Chapter 2](02-DistributedIntegrationPatterns.md#the-hidden-infrastructure), which also shows how each grew from the
others ([the journey](02-DistributedIntegrationPatterns.md#the-journey-evolved-not-designed)) and which shared care
records adopted which. The other three, for workflow, are in
[Chapter 12](12-EnterpriseIntegrationInfrastructure.md).

Each pattern is described in the same way: **context** (where it is found), **problem** (what it solves),
**solution** (what it is, in terms of the [Enterprise Integration Patterns](https://www.enterpriseintegrationpatterns.com/)
and IHE profiles), **structure** (a [hexagonal architecture](https://alistair.cockburn.us/hexagonal-architecture/)
diagram: the core in the middle, and the ports and adapters that connect it to other systems), **typical flows**,
**consequences**, **known uses** and **related patterns**.

## Enterprise Document Sharing

**Enterprise Document Sharing shares documents across enterprises through an electronic document management system
(EDMS), logically split into a Document Registry and a Document Repository, with a document feed in and a standard
API out.** IHE defines it twice: [Cross-Enterprise Document Sharing (XDS)](https://profiles.ihe.net/ITI/TF/Volume1/ch-10.html)
with SOAP, and [Mobile access to Health Documents (MHD)](https://profiles.ihe.net/ITI/MHD/) with FHIR, and a region
may use either or both. The NHS England Interoperability Handbook (2015) calls it the *Registry repository* pattern. Documents are registered once and fetched when they
are needed, instead of being pushed as a copy to every system.

### Context

A Trust's systems produce documents: letters, discharge summaries, clinic notes, and laboratory and radiology
reports. A [Trust Integration Engine](12-EnterpriseIntegrationInfrastructure.md#trust-integration-engine-message-broker) delivers them as messages, usually `MDM_T02`
or `ORU_R01` with an embedded PDF, and most Trusts keep them in an EDMS. Clinicians in other organisations, such as
GP practices, other Trusts and the ICS shared care record, need to see them too.

### Problem

Pushing documents means copying them. Every system that receives a document keeps its own copy, corrections have to
chase every copy, and there is no single place to ask what documents exist for a patient. Across organisations it
gets worse: a TIE pushes within a Trust, but the other organisations don't know in advance which documents they will
need.

### Solution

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

### Structure: a hexagonal architecture

![IHE XDS as a hexagonal architecture: an EDMS whose core is a Document Registry and a Document Repository, joined by ITI-42; a Patient Identity Source sends ADT (PIX ITI-8); one Document Source actor sends the same document as HL7 v2 MDM_T02 or XDS ITI-41; one Document Consumer actor finds (ITI-18) and retrieves (ITI-43); the data model is the same in every format](images/xds_hexagonal.svg)

- **The core** is the Document Registry and the Document Repository. The dashed line between them is the logical
  split, which may also be a physical one.
- **The ports** are the patient identity feed, the document feed, and the find and retrieve API.
- **The adapters** connect each system: the TIE for `ADT` and `MDM_T02`, an XDS document source for ITI-41, and
  each consumer through the XDS API.

#### One actor, several formats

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

Compared with the [Trust Integration Engine](12-EnterpriseIntegrationInfrastructure.md#structure-a-hexagonal-architecture), the
hexagon has turned around. The TIE's outbound ports **push** messages to systems; the XDS outbound ports are an API
that consumers **pull** from.

### Typical flows

| Flow | From, to | Transaction |
|---|---|---|
| Patient identity | PAS, through the TIE, to the registry | `ADT` as PIX ITI-8 |
| Document in | EPR, LIMS or RIS, through the TIE, to the repository | `MDM_T02` (generally accepted), or `ORU_R01` with an embedded PDF |
| Document in, IHE | XDS document source to the repository | ITI-41, or MHD ITI-65 or ITI-105 ([below](#modernising-xds-mhd-adds-a-fhir-api)) |
| Register | Repository to registry | ITI-42 |
| Find | Consumer to registry | ITI-18, or MHD ITI-67 |
| Retrieve | Consumer to repository | ITI-43, or MHD ITI-68 |
{:.grid}

### Modernising XDS: MHD adds a FHIR API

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

![XDS modernised with IHE MHD: the same Document Registry and Document Repository over the EDMS's store and index; MHD ports go straight to them, ITI-65 or ITI-105 to the repository (which registers with ITI-42), ITI-67 to the registry and ITI-68 to the repository; one Document Source actor can now provide the same document as HL7 v2 MDM_T02, XDS ITI-41 or MHD ITI-65, and one Document Consumer actor can find and retrieve with XDS (ITI-18, ITI-43) or MHD (ITI-67, ITI-68)](images/xds_mhd_hexagonal.svg)

This is where the hexagonal architecture pays off. The core is the document store and index, whether they are XDS
actors or an EDMS's own; XDS and MHD are **ports and adapters** on it, and a facade is simply an adapter. However MHD
is added, the core doesn't change. MHD adds **new ports**: an ITI-65 and ITI-105 port in, and ITI-67 and ITI-68 ports out. The actors don't change either: the same
Document Source gains a third format, and the same Document Consumer a second. The XDS ports stay, so existing EPRs and the TIE carry on
as before, and systems move to FHIR one at a time. The patient identity feed can modernise the same way, with
[PIXm](https://profiles.ihe.net/ITI/PIXm/) or [PMIR](https://profiles.ihe.net/ITI/PMIR/) in FHIR alongside the HL7 v2
`ADT` feed.

### Consequences

**Benefits:**

- **One copy.** Each document is held once, and a correction replaces it in one place.
- **One place to ask.** The registry answers what documents exist for a patient, across every repository it
  indexes.
- **Consumers choose.** Systems fetch what they need when they need it, instead of receiving everything in advance.
- **It scales out.** With a physical split, each organisation keeps its own repository and a shared registry joins
  them; [Cross-Community Document Sharing](18-DocumentAndDataSharingInfrastructure.md#cross-community-document-sharing) joins communities, each with its
  own registry.

**Costs:**

- **The registry depends on patient identity.** It is only as good as the PIX feed and the patient matching behind it.
- **Metadata must be agreed.** Document types, classes and codes have to be agreed between organisations, or
  consumers can't find what they need.
- **Documents, not data.** A document is read by a person. Structured results still need messages or APIs
  ([Handbook, Chapter 9: three kinds of message](09-EventNotifications.md#three-kinds-of-message-command-event-and-document)).
- **Pull needs a prompt.** Consumers only fetch what they know to look for, so XDS is often paired with a
  [Topics Broker (Pub/Sub)](12-EnterpriseIntegrationInfrastructure.md#topics-broker-pubsub): in England, the Multicast Notification Service (MNS) sends an anemic event, much like `MDM_T01`,
  saying a document exists ([Handbook, Chapter 9: anemic events](09-EventNotifications.md#three-kinds-of-announcement-anemic-event-event-message-and-full-payload)).

### Known uses

- Trust EDMS products, which act as both registry and repository and take `MDM_T02` from the TIE.
- England's [National Record Locator](https://digital.nhs.uk/services/national-record-locator) follows the registry
  half of the pattern: it holds pointers to records, which stay with the organisations that hold them.
- Regional shared care records, which index or hold documents from many organisations
  ([Handbook, Chapter 14](14-SharedCareRecordsAndSPR.md)).

### Related patterns

- [Trust Integration Engine](12-EnterpriseIntegrationInfrastructure.md#trust-integration-engine-message-broker): the usual source of the patient identity feed and
  the `MDM_T02` document feed.
- [MHD](#modernising-xds-mhd-adds-a-fhir-api): the same pattern with a FHIR REST API (`DocumentReference`,
  `Binary`), added as a facade over XDS, directly to an EDMS, or natively.
- [Cross-Community Document Sharing](18-DocumentAndDataSharingInfrastructure.md#cross-community-document-sharing): registries and repositories across
  communities, using the EIP Scatter-Gather, with XCA or MHD.
- [Topics Broker (Pub/Sub)](12-EnterpriseIntegrationInfrastructure.md#topics-broker-pubsub): notifications with DSUB, DSUBm or `MDM_T01`, often an extension
  of the TIE.

### Further reading

- NHS England, [Interoperability Handbook](https://www.england.nhs.uk/wp-content/uploads/2017/03/interoperabilty-handbk.pdf) (2015), section 4: architecture patterns to support interoperability
- IHE, [Cross-Enterprise Document Sharing (XDS.b)](https://profiles.ihe.net/ITI/TF/Volume1/ch-10.html)
- IHE, [Mobile access to Health Documents (MHD)](https://profiles.ihe.net/ITI/MHD/)
- IHE, [PIXm](https://profiles.ihe.net/ITI/PIXm/) and [PMIR](https://profiles.ihe.net/ITI/PMIR/)
- Alistair Cockburn, [Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/)

## Cross-Community Document Sharing

**Cross-Community Document Sharing joins [Enterprise Document Sharing](18-DocumentAndDataSharingInfrastructure.md#enterprise-document-sharing) in
different communities, so a consumer asks once and finds documents held anywhere.** It uses the Enterprise
Integration Pattern Scatter-Gather. IHE defines it with SOAP, as
[Cross-Community Access (XCA)](https://profiles.ihe.net/ITI/TF/Volume1/ch-18.html), and with FHIR, as MHD across
communities; each community can use either or both.

### Context

Enterprise Document Sharing serves one **community**: a Trust, an ICS, a region or a country, with one
patient identity domain. Patients are treated in more than one, so the documents a clinician needs may be held in a
neighbouring community's registry.

### Problem

One registry for everyone would mean one patient identity domain and one set of agreements for the whole country.
Pushing copies between communities brings back the problems of copying. Each community needs to keep its own
registry, and still find documents held in the others.

### Solution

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

![IHE XCA as a hexagonal architecture: in community A, a document consumer asks once through ITI-18 and ITI-43; the Initiating Gateway scatters ITI-38 queries and ITI-39 retrieves to the Responding Gateways of communities B and C and gathers the answers](images/xca_hexagonal.svg)

In the hexagon, XCA adds a port on each side of the community: an outbound port for the Initiating Gateway, and an
inbound port for the Responding Gateway, which other communities' Initiating Gateways call. The core, the registry and
the repository, doesn't change.

Each community has its own patient identifiers, so the gateways must also agree which patient is meant. That is
[Cross-Community Patient Discovery (XCPD)](https://profiles.ihe.net/ITI/TF/Volume1/ch-27.html), the cross-community
counterpart of the PIX feed.

#### XCA with MHD: SOAP and RESTful side by side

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

![XCA with SOAP and RESTful side by side: the Document Consumer can use ITI-18/43 (SOAP) or ITI-67/68 (RESTful); the Initiating Gateway scatters to community B, which stays with SOAP (ITI-38, ITI-39), community C, which offers both, and community D, a new Responding Gateway that is RESTful only (ITI-67, ITI-68), and gathers the answers](images/xca_mhd_hexagonal.svg)

As with the document feed, the actors stay the same and the format varies: one consumer, one Initiating Gateway,
one Responding Gateway per community, each with SOAP ports, RESTful ports or both. This is how XCA can modernise one
community at a time.

### Consequences

**Benefits:**

- **Each community keeps its own registry,** its own patient identity domain and its own governance.
- **Consumers ask once.** The gateways hide the other communities behind the interface the consumer already uses.
- **Communities modernise one at a time,** choosing SOAP, RESTful or both.

**Costs:**

- **Only as fast as the slowest community.** The Initiating Gateway waits for every Responding Gateway, or returns
  what it has and says so.
- **Patient matching across communities** needs XCPD or an agreed identifier, such as the NHS Number.
- **Agreements between communities** are needed for access and for metadata.

### Known uses

- The [National Imaging Registry](13-APIImplementationPatterns.md#radiology-national-imaging-registry): one query
  is forwarded to each imaging network, and the results come back as one list.
- Regional shared care records joined to each other, such as London's, and the IHE XDS in Cheshire and Merseyside
  linked to Lancashire and South Cumbria's ([which shared care records adopted which pattern](02-DistributedIntegrationPatterns.md#which-shared-care-records-adopted-which-pattern)).

### Related patterns

- [Enterprise Document Sharing](18-DocumentAndDataSharingInfrastructure.md#enterprise-document-sharing): what each community runs.
- [Health Information Exchange](18-DocumentAndDataSharingInfrastructure.md#health-information-exchange): the federated HIE applies the same Scatter-Gather
  to each EHR's API.

### Further reading

- NHS England, [Interoperability Handbook](https://www.england.nhs.uk/wp-content/uploads/2017/03/interoperabilty-handbk.pdf) (2015), section 4: architecture patterns to support interoperability
- IHE, [Cross-Community Access (XCA)](https://profiles.ihe.net/ITI/TF/Volume1/ch-18.html) and [Cross-Community Patient Discovery (XCPD)](https://profiles.ihe.net/ITI/TF/Volume1/ch-27.html)
- IHE, [Mobile access to Health Documents (MHD)](https://profiles.ihe.net/ITI/MHD/)
- Gregor Hohpe and Bobby Woolf, [Scatter-Gather](https://www.enterpriseintegrationpatterns.com/patterns/messaging/BroadcastAggregate.html)
- Alistair Cockburn, [Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/)

## Health Information Exchange

**A Health Information Exchange (HIE) joins the records of many organisations, so that a clinician in one can see
and use what is held in the others.** It builds on the earlier patterns: the
[Trust Integration Engine](12-EnterpriseIntegrationInfrastructure.md#trust-integration-engine-message-broker) moves messages inside an organisation, and
[Enterprise Document Sharing](18-DocumentAndDataSharingInfrastructure.md#enterprise-document-sharing) shares documents between them. The pattern is related to IHE
[Mobile Health Document Sharing (MHDS)](https://profiles.ihe.net/ITI/MHDS/), but differs from it in places.

This pattern is built up in parts. The first part is the system every exchange starts from: the EHR.

### Part 1: the EHR

An electronic health record (EHR) system holds the patient record for one organisation. Drawn as a
[hexagonal architecture](https://alistair.cockburn.us/hexagonal-architecture/), it has two kinds of port:

- **Messages**, which move the workflow: patients arrive, orders go out, results come back. These are much the same
  messages as a [Trust Integration Engine's](12-EnterpriseIntegrationInfrastructure.md#typical-flows), seen from the other end.
- **APIs for data**, which expose the record to other organisations, to a shared care record and to apps.

Actual implementations differ by product, so the diagrams show the typical shape rather than any one system.

#### Secondary care

![A secondary care EHR as a hexagonal architecture: ADT, ORM_O01 or OML_O21 and MDM_T02 out to the Trust Integration Engine and ORU_R01 in; APIs for data: MHD ITI-67 and ITI-68 for documents, and IHE QEDm and HL7 IPA (or US Core) for resources](images/ehr_secondary_hexagonal.svg)

In an NHS Trust the EHR, often also the PAS, exchanges HL7 v2 with the TIE:

| Direction | Message | Carrying |
|---|---|---|
| Out | `ADT`, also the IHE PIX [Patient Identity Feed \[ITI-8\]](https://profiles.ihe.net/ITI/TF/Volume2/ITI-8.html) | Patients, admissions, discharges and transfers |
| Out | `ORM_O01` or `OML_O21` | Orders for laboratory and radiology |
| In | `ORU_R01` | Results and reports |
| Out | `MDM_T02` | Documents: letters, discharge summaries, clinic notes |
{:.grid}

Secondary care is the cleaner case: the messages are standard HL7 v2, varying mainly in version and local codes,
which the TIE translates.

#### Primary care in the NHS

![An NHS GP system as a hexagonal architecture: registration to NHS England only; pathology results and documents in through MESH, NHS England specified; referrals out through eRS and test orders through external order communications; GP Connect and IM1 APIs for other care providers and apps](images/ehr_primary_hexagonal.svg)

A GP system has the same shape, but most of its interfaces are specified by NHS England, delivered through the Spine
and MESH, and are a little bespoke:

| Secondary care | Primary care equivalent |
|---|---|
| `ADT` out to the TIE | Registration and demographic updates, **to NHS England only** (PDS, through the Spine), not to local systems |
| `ORM_O01` or `OML_O21` out | Referrals through the [NHS e-Referral Service (eRS)](https://digital.nhs.uk/services/e-referral-service); test orders through external order communications systems |
| `ORU_R01` in | Pathology results through MESH, in an NHS England specified message ([Handbook: NHS England Pathology API](07-ImplementationPatterns.md#nhs-england-pathology-api)) |
| `MDM_T02` in | Documents through MESH, in NHS England specified formats: Transfer of Care discharge summaries and letters, and [GP Connect Send Document](https://digital.nhs.uk/developer/api-catalogue/gp-connect-send-document-fhir) ([Handbook, Chapter 9](09-EventNotifications.md)) |
{:.grid}

#### APIs for data

The [HL7 Europe Health Data API](https://hl7.eu/fhir/health-data-api/1.0.0-ballot/en/) describes the two APIs an EHR
offers for its data:

| API | Standard | What it gives |
|---|---|---|
| [Document exchange](https://hl7.eu/fhir/health-data-api/1.0.0-ballot/en/document-exchange.html) | IHE [MHD](https://profiles.ihe.net/ITI/MHD/): [ITI-67](https://profiles.ihe.net/ITI/MHD/ITI-67.html) Find Document References and [ITI-68](https://profiles.ihe.net/ITI/MHD/ITI-68.html) Retrieve Document | The EHR as a Document Access Provider: find a patient's documents, then retrieve them |
| [Resource access](https://hl7.eu/fhir/health-data-api/1.0.0-ballot/en/resource-access.html) | HL7 [International Patient Access (IPA)](https://hl7.org/fhir/uv/ipa/) and IHE [QEDm](https://profiles.ihe.net/PCC/QEDm/) | The EHR as a Resource Access Provider: search and read individual resources, such as conditions, medications, allergies and results |
{:.grid}

These are the same document APIs as in [XDS modernised with MHD](18-DocumentAndDataSharingInfrastructure.md#modernising-xds-mhd-adds-a-fhir-api):
an EHR can be a document source for a shared registry, or answer ITI-67 and ITI-68 itself.

**In NHS primary care** the equivalents are national and supplier APIs:

- **[GP Connect](https://digital.nhs.uk/services/gp-connect)**, an NHS England FHIR API, bespoke to the NHS:
  [Access Record](https://digital.nhs.uk/developer/api-catalogue/gp-connect-access-record-structured-fhir) (HTML and
  structured), [Access Document](https://digital.nhs.uk/developer/api-catalogue/gp-connect-access-document-fhir) and
  Appointment Management.
- **[IM1](https://digital.nhs.uk/services/gp-it-futures-systems/im1-pairing-integration)** (Interface Mechanism 1),
  through which NHS England pairs third-party products with each GP system supplier's own interface.

**US EHRs.** Many EHRs in use in the UK come from US suppliers, and follow the
[US Core](https://hl7.org/fhir/us/core/) APIs: the US equivalent of IPA and QEDm, from which IPA was derived
([Handbook, Introduction](00-Introduction.md)).

### Part 2: the exchange

There are two ways to join the EHRs: leave the data where it is and ask each EHR when it is needed (**federated**),
or copy it into one place as it is created (**centralised**). Many exchanges use both.

#### Every HIE needs a Master Patient Index

Whichever way the records are joined, the exchange must know that a patient in one organisation is the same patient
in another. That is the job of a **Master Patient Index (MPI)**: one "golden" patient record, linked to each
organisation's own identifiers. IHE describes it in
[Patient Master Identity Registry (PMIR)](https://profiles.ihe.net/ITI/PMIR/volume-1.html#1491-pmir-actors-transactions-and-content-modules):

| PMIR actor | Role in the HIE | Transactions |
|---|---|---|
| **Patient Identity Source** | Each organisation's PAS or EHR, creating, updating and merging patients | [Mobile Patient Identity Feed \[ITI-93\]](https://profiles.ihe.net/ITI/PMIR/ITI-93.html); in HL7 v2, the PIX Patient Identity Feed [ITI-8] (`ADT`) |
| **Patient Identity Registry** | The MPI: holds the golden record and the links between identifiers | Receives ITI-93; answers queries and notifies subscribers |
| **Patient Identity Consumer** | The HIE's own components, and any system that needs to match a patient | PDQm Query [ITI-78], PIXm Query [ITI-83], and [Subscribe to Patient Updates \[ITI-94\]](https://profiles.ihe.net/ITI/PMIR/ITI-94.html) |
{:.grid}

In England, the national golden record is the NHS Number on the Personal Demographics Service (PDS). A regional
MPI links each organisation's local identifiers, such as hospital numbers, to it, and follows merges and updates,
so the HIE can ask each EHR for the patient by the identifier that EHR uses
([Annex A: Identifiers and Codes](AnnexA-IdentifiersAndCodes.md)).

#### Federated: the HIE version of XCA

![A federated Health Information Exchange: a consumer asks once with MHD ITI-67/68 or IPA and QEDm; the HIE matches the patient in its Master Patient Index (PMIR), finds which EHRs hold records, scatters the request to each EHR's API (MHD and IPA, US Core, or GP Connect) and gathers one answer](images/hie_federated_hexagonal.svg)

This is [XCA](18-DocumentAndDataSharingInfrastructure.md#cross-community-document-sharing) with the EHRs' own APIs in place of
Responding Gateways. The Enterprise Integration Pattern is the same,
[Scatter-Gather](https://www.enterpriseintegrationpatterns.com/patterns/messaging/BroadcastAggregate.html):

1. A consumer, such as a clinician's viewer or a shared care record, asks the HIE once: MHD ITI-67 and ITI-68 for
   documents, IPA or QEDm for resources.
2. The HIE's **Master Patient Index** matches the patient across every organisation's identifiers, fed by the
   PIX [Patient Identity Feed \[ITI-8\]](https://profiles.ihe.net/ITI/TF/Volume2/ITI-8.html) or PMIR ITI-93.
3. Its **record locator** finds which EHRs hold records for that patient.
4. It **scatters** the request to each of those EHRs, in the API each one offers: MHD and IPA, US Core for a US
   supplier's EHR, or GP Connect for a GP practice.
5. It **gathers** the replies into one answer.

The data is current and held once, at its source. The cost is that every EHR must be online, fast enough to answer
while the clinician waits, and matched to the patient; and the HIE has to speak each EHR's API.

#### Centralised: a Centralised Clinical Repository

![A Centralised Clinical Repository: a Data Producer feeds it with HL7 v2 MDM_T02, XDS ITI-41, MHD ITI-65 or ITI-105, or FHIR RESTful writes (shown with a caution); a registry and MPI, a document repository and a clinical data store at the core; consumers find and retrieve with XDS ITI-18/43, MHD ITI-67/68, or IPA and QEDm](images/hie_ccr_hexagonal.svg)

A Centralised Clinical Repository (CCR) is an **evolution of the
[XDS Document Repository](18-DocumentAndDataSharingInfrastructure.md#enterprise-document-sharing)**: as well as documents, it holds the structured
resources inside them, such as results, conditions and medications, so consumers can search the data and not only
read the documents. It keeps a copy of the record, kept current by feeds from each data producer:

| Feed | From the data producer | Into the CCR |
|---|---|---|
| HL7 v2 `MDM_T02` | An event feed, usually through the TIE | The document, and the data extracted from it |
| XDS [ITI-41](https://profiles.ihe.net/ITI/TF/Volume2/ITI-41.html) | A document feed | The document and its metadata |
| MHD [ITI-65](https://profiles.ihe.net/ITI/MHD/ITI-65.html) or [ITI-105](https://profiles.ihe.net/ITI/MHD/ITI-105.html) | A document feed, in FHIR | The document and its metadata |
| FHIR RESTful `PUT`, `POST`, `PATCH` | Writes to each resource | The resources themselves, with caution: see below |
{:.grid}

Consumers find and retrieve with XDS ITI-18 and ITI-43, MHD ITI-67 and ITI-68, or IPA and QEDm: one place to ask,
which answers even when the producer's own system is offline. The
[Genomic Clinical Repository](15-GenomicClinicalRepository.md) is built this way, from the network's event feeds.

**Caution: prefer event feeds to RESTful writes in enterprise systems.** A FHIR RESTful interface looks simpler, but
it is more complicated for a data producer. With an event feed, such as `MDM_T02`, an XDS or MHD document feed, or a
FHIR Message, the producer sends what happened and the repository works out what to store. With RESTful writes the
producer must keep the repository's copy of every resource right: create or update each one, in the right order,
with the right references, and repair it when a write fails. That is a system's internal job, and it belongs inside
a system rather than between systems ([Handbook, Chapter 9: Messaging, REST and FHIR](09-EventNotifications.md#messaging-rest-and-fhir-what-replaces-what),
[Chapter 20: SQL and FHIR REST](20-DataEngineeringPatterns.md#the-great-divide-of-data)).

#### Federated or centralised?

| | Federated | Centralised |
|---|---|---|
| Where the data is | In each EHR | A copy in the CCR, kept current |
| Freshness | Current, as held at source | As current as the feeds |
| Availability | Needs every EHR online | Answers when producers are offline |
| Work for producers | Offer an API | Send feeds: event feeds are simplest |
| Searching across organisations | Slow: ask every EHR | Fast: one store |
{:.grid}

### Related patterns

- [Trust Integration Engine](12-EnterpriseIntegrationInfrastructure.md#trust-integration-engine-message-broker): the other end of the EHR's messages.
- [Enterprise Document Sharing](18-DocumentAndDataSharingInfrastructure.md#enterprise-document-sharing): sharing documents between organisations,
  with XDS or MHD; the CCR is its evolution.
- [Cross-Community Document Sharing](18-DocumentAndDataSharingInfrastructure.md#cross-community-document-sharing): the federated HIE applies its
  Scatter-Gather to each EHR's API.

### Further reading

- NHS England, [Interoperability Handbook](https://www.england.nhs.uk/wp-content/uploads/2017/03/interoperabilty-handbk.pdf) (2015), section 4: architecture patterns to support interoperability
- HL7 Europe, [Health Data API](https://hl7.eu/fhir/health-data-api/1.0.0-ballot/en/)
- IHE, [Mobile Health Document Sharing (MHDS)](https://profiles.ihe.net/ITI/MHDS/)
- IHE, [Patient Master Identity Registry (PMIR)](https://profiles.ihe.net/ITI/PMIR/)
- HL7, [International Patient Access (IPA)](https://hl7.org/fhir/uv/ipa/), and IHE, [QEDm](https://profiles.ihe.net/PCC/QEDm/)
- NHS England, [GP Connect](https://digital.nhs.uk/services/gp-connect) and [IM1 pairing](https://digital.nhs.uk/services/gp-it-futures-systems/im1-pairing-integration)
