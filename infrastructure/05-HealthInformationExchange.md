# 5. Health Information Exchange

*Health Infrastructure Patterns, pattern 5*

**A Health Information Exchange (HIE) joins the records of many organisations, so that a clinician in one can see
and use what is held in the others.** It builds on the earlier patterns: the
[Trust Integration Engine](01-TrustIntegrationEngine.md) moves messages inside an organisation, and
the [Document Registry and Repository](02-DocumentRegistryAndRepository.md) shares documents between them. The pattern is related to IHE
[Mobile Health Document Sharing (MHDS)](https://profiles.ihe.net/ITI/MHDS/), but differs from it in places.

This pattern is built up in parts. The first part is the system every exchange starts from: the EHR.

## Part 1: the EHR

An electronic health record (EHR) system holds the patient record for one organisation. Drawn as a
[hexagonal architecture](https://alistair.cockburn.us/hexagonal-architecture/), it has two kinds of port:

- **Messages**, which move the workflow: patients arrive, orders go out, results come back. These are much the same
  messages as a [Trust Integration Engine's](01-TrustIntegrationEngine.md#typical-flows), seen from the other end.
- **APIs for data**, which expose the record to other organisations, to a shared care record and to apps.

Actual implementations differ by product, so the diagrams show the typical shape rather than any one system.

### Secondary care

![A secondary care EHR as a hexagonal architecture: ADT, ORM_O01 or OML_O21 and MDM_T02 out to the Trust Integration Engine and ORU_R01 in; APIs for data: MHD ITI-67 and ITI-68 for documents, and IHE QEDm and HL7 IPA (or US Core) for resources](../images/ehr_secondary_hexagonal.svg)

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

### Primary care in the NHS

![An NHS GP system as a hexagonal architecture: registration to NHS England only; pathology results and documents in through MESH, NHS England specified; referrals out through eRS and test orders through external order communications; GP Connect and IM1 APIs for other care providers and apps](../images/ehr_primary_hexagonal.svg)

A GP system has the same shape, but most of its interfaces are specified by NHS England, delivered through the Spine
and MESH, and are a little bespoke:

| Secondary care | Primary care equivalent |
|---|---|
| `ADT` out to the TIE | Registration and demographic updates, **to NHS England only** (PDS, through the Spine), not to local systems |
| `ORM_O01` or `OML_O21` out | Referrals through the [NHS e-Referral Service (eRS)](https://digital.nhs.uk/services/e-referral-service); test orders through external order communications systems |
| `ORU_R01` in | Pathology results through MESH, in an NHS England specified message ([Handbook: NHS England Pathology API](../06-ImplementationPatterns.md#nhs-england-pathology-api)) |
| `MDM_T02` in | Documents through MESH, in NHS England specified formats: Transfer of Care discharge summaries and letters, and [GP Connect Send Document](https://digital.nhs.uk/developer/api-catalogue/gp-connect-send-document-fhir) ([Handbook, Chapter 8](../08-EventNotifications.md)) |
{:.grid}

### APIs for data

The [HL7 Europe Health Data API](https://hl7.eu/fhir/health-data-api/1.0.0-ballot/en/) describes the two APIs an EHR
offers for its data:

| API | Standard | What it gives |
|---|---|---|
| [Document exchange](https://hl7.eu/fhir/health-data-api/1.0.0-ballot/en/document-exchange.html) | IHE [MHD](https://profiles.ihe.net/ITI/MHD/): [ITI-67](https://profiles.ihe.net/ITI/MHD/ITI-67.html) Find Document References and [ITI-68](https://profiles.ihe.net/ITI/MHD/ITI-68.html) Retrieve Document | The EHR as a Document Access Provider: find a patient's documents, then retrieve them |
| [Resource access](https://hl7.eu/fhir/health-data-api/1.0.0-ballot/en/resource-access.html) | HL7 [International Patient Access (IPA)](https://hl7.org/fhir/uv/ipa/) and IHE [QEDm](https://profiles.ihe.net/PCC/QEDm/) | The EHR as a Resource Access Provider: search and read individual resources, such as conditions, medications, allergies and results |
{:.grid}

These are the same document APIs as in [XDS modernised with MHD](02-DocumentRegistryAndRepository.md#modernising-xds-mhd-adds-a-fhir-api):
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
([Handbook, Introduction](../00-Introduction.md)).

## Part 2: the exchange

There are two ways to join the EHRs: leave the data where it is and ask each EHR when it is needed (**federated**),
or copy it into one place as it is created (**centralised**). Many exchanges use both.

### Every HIE needs a Master Patient Index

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
([Annex A: Identifiers and Codes](../AnnexA-IdentifiersAndCodes.md)).

### Federated: the HIE version of XCA

![A federated Health Information Exchange: a consumer asks once with MHD ITI-67/68 or IPA and QEDm; the HIE matches the patient in its Master Patient Index (PMIR), finds which EHRs hold records, scatters the request to each EHR's API (MHD and IPA, US Core, or GP Connect) and gathers one answer](../images/hie_federated_hexagonal.svg)

This is [XCA](03-CrossCommunityDocumentSharing.md) with the EHRs' own APIs in place of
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

### Centralised: a Centralised Clinical Repository

![A Centralised Clinical Repository: a Data Producer feeds it with HL7 v2 MDM_T02, XDS ITI-41, MHD ITI-65 or ITI-105, or FHIR RESTful writes (shown with a caution); a registry and MPI, a document repository and a clinical data store at the core; consumers find and retrieve with XDS ITI-18/43, MHD ITI-67/68, or IPA and QEDm](../images/hie_ccr_hexagonal.svg)

A Centralised Clinical Repository (CCR) is an **evolution of the
[XDS Document Repository](02-DocumentRegistryAndRepository.md#solution)**: as well as documents, it holds the structured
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
[Genomic Clinical Repository](../13-GenomicClinicalRepository.md) is built this way, from the network's event feeds.

**Caution: prefer event feeds to RESTful writes in enterprise systems.** A FHIR RESTful interface looks simpler, but
it is more complicated for a data producer. With an event feed, such as `MDM_T02`, an XDS or MHD document feed, or a
FHIR Message, the producer sends what happened and the repository works out what to store. With RESTful writes the
producer must keep the repository's copy of every resource right: create or update each one, in the right order,
with the right references, and repair it when a write fails. That is a system's internal job, and it belongs inside
a system rather than between systems ([Handbook, Chapter 8: Messaging, REST and FHIR](../08-EventNotifications.md#messaging-rest-and-fhir-what-replaces-what),
[Chapter 17: SQL and FHIR REST](../17-DataEngineeringPatterns.md#the-great-divide-of-data)).

### Federated or centralised?

| | Federated | Centralised |
|---|---|---|
| Where the data is | In each EHR | A copy in the CCR, kept current |
| Freshness | Current, as held at source | As current as the feeds |
| Availability | Needs every EHR online | Answers when producers are offline |
| Work for producers | Offer an API | Send feeds: event feeds are simplest |
| Searching across organisations | Slow: ask every EHR | Fast: one store |
{:.grid}

## Related patterns

- [Trust Integration Engine](01-TrustIntegrationEngine.md): the other end of the EHR's messages.
- [Document Registry and Repository](02-DocumentRegistryAndRepository.md): sharing documents between organisations,
  with XDS or MHD; the CCR is its evolution.
- [Cross-Community Document Sharing](03-CrossCommunityDocumentSharing.md): the federated HIE applies its
  Scatter-Gather to each EHR's API.

- **Next: [Regional Orchestration Exchange](06-RegionalOrchestrationExchange.md).**

## Further reading

- NHS England, [Interoperability Handbook](https://www.england.nhs.uk/wp-content/uploads/2017/03/interoperabilty-handbk.pdf) (2015), section 4: architecture patterns to support interoperability
- HL7 Europe, [Health Data API](https://hl7.eu/fhir/health-data-api/1.0.0-ballot/en/)
- IHE, [Mobile Health Document Sharing (MHDS)](https://profiles.ihe.net/ITI/MHDS/)
- IHE, [Patient Master Identity Registry (PMIR)](https://profiles.ihe.net/ITI/PMIR/)
- HL7, [International Patient Access (IPA)](https://hl7.org/fhir/uv/ipa/), and IHE, [QEDm](https://profiles.ihe.net/PCC/QEDm/)
- NHS England, [GP Connect](https://digital.nhs.uk/services/gp-connect) and [IM1 pairing](https://digital.nhs.uk/services/gp-it-futures-systems/im1-pairing-integration)

See [the journey](index.md#the-journey-evolved-not-designed) for how this pattern fits with the others, and what comes next.
