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

![IHE XDS as a hexagonal architecture: an EDMS whose core is a Document Registry and a Document Repository, joined by ITI-42; feeds in for patient identity (ADT, PIX ITI-8) and documents (MDM_T02, or ITI-41 or MHD ITI-65); a standard API out for document consumers, find (ITI-18 or MHD ITI-67) and retrieve (ITI-43 or MHD ITI-68)](../images/xds_hexagonal.svg)

- **The core** is the Document Registry and the Document Repository. The dashed line between them is the logical
  split, which may also be a physical one.
- **The ports** are the patient identity feed, the document feed, and the find and retrieve API.
- **The adapters** connect each system: the TIE for `ADT` and `MDM_T02`, an XDS or FHIR system for ITI-41 or
  ITI-65, and each consumer through XDS or MHD.

Compared with the [Trust Integration Engine](01-TrustIntegrationEngine.md#structure-a-hexagonal-architecture), the
hexagon has turned around. The TIE's outbound ports **push** messages to systems; the XDS outbound ports are an API
that consumers **pull** from.

## Typical flows

| Flow | From, to | Transaction |
|---|---|---|
| Patient identity | PAS, through the TIE, to the registry | `ADT` as PIX ITI-8 |
| Document in | EPR, LIMS or RIS, through the TIE, to the repository | `MDM_T02` (generally accepted), or `ORU_R01` with an embedded PDF |
| Document in, IHE | XDS or FHIR document source to the repository | ITI-41, or MHD ITI-65 |
| Register | Repository to registry | ITI-42 |
| Find | Consumer to registry | ITI-18, or MHD ITI-67 |
| Retrieve | Consumer to repository | ITI-43, or MHD ITI-68 |
{:.grid}

## Consequences

**Benefits:**

- **One copy.** Each document is held once, and a correction replaces it in one place.
- **One place to ask.** The registry answers what documents exist for a patient, across every repository it
  indexes.
- **Consumers choose.** Systems fetch what they need when they need it, instead of receiving everything in advance.
- **It scales out.** With a physical split, each organisation keeps its own repository and a shared registry joins
  them; [Cross-Community Access (XCA)](https://profiles.ihe.net/ITI/TF/Volume1/ch-18.html) joins registries
  between communities.

**Costs:**

- **The registry depends on patient identity.** It is only as good as the PIX feed and the patient matching behind it.
- **Metadata must be agreed.** Document types, classes and codes have to be agreed between organisations, or
  consumers can't find what they need.
- **Documents, not data.** A document is read by a person. Structured results still need messages or APIs
  ([Handbook, Chapter 8: three kinds of message](../08-EventNotifications.md#three-kinds-of-message-command-event-and-document)).
- **Pull needs a prompt.** Consumers only fetch what they know to look for, so XDS is often paired with a
  notification: in England, the Multicast Notification Service (MNS) sends an anemic event, much like `MDM_T01`,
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
- [MHD](https://profiles.ihe.net/ITI/MHD/): the same actors and pattern with a FHIR REST API (`DocumentReference`,
  `Binary`).

## Further reading

- IHE, [Cross-Enterprise Document Sharing (XDS.b)](https://profiles.ihe.net/ITI/TF/Volume1/ch-10.html)
- IHE, [Mobile access to Health Documents (MHD)](https://profiles.ihe.net/ITI/MHD/)
- Alistair Cockburn, [Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/)
