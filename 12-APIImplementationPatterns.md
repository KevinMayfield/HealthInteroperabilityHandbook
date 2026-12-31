# API Implementation Patterns

Status: draft, December 2026. Moved from [Chapter 6: Health Enterprise Integration Patterns](06-ImplementationPatterns.md), which
covers the messaging patterns for workflow.

Part 3 of the handbook is about **data and document sharing**: making what each organisation holds available to the
others, for direct care, through an API. Workflow moves orders and reports between systems by messaging
([Chapter 6](06-ImplementationPatterns.md)). Sharing leaves the data where it is persisted, and each consumer reads or
searches it when it needs it.

This chapter describes the patterns for that: the REST API itself, the API Gateway in front of it, and API
Composition across several systems. They use the same notation as Chapter 6: grey boxes are systems, yellow boxes
are patterns. Where a pattern relies on one of Chapter 6's, such as the
[Wire Tap](06-ImplementationPatterns.md#12-wire-tap-an-audit-record-of-every-exchange) or the
[Message Filter](09-DirectoryServicesAndRouting.md#13-message-filter-only-what-each-recipient-should-receive), it links
to it.

## How it works: three API patterns

### 1. REST API: share persisted data as resources

The [FHIR RESTful API](https://hl7.org/fhir/R4/http.html) is the main use of FHIR as an integration
pattern. In messaging, the sender pushes each message to its recipients. With a REST API, the data stays
where it is persisted, and each consumer reads or searches it when it needs it. The API is resource
based: each report, result and specimen is a resource (`DiagnosticReport`, `Observation`, `Specimen`)
with its own address.

At present we use the pattern to share persisted data, not to populate it. Orders and reports still reach
each system by messaging ([Chapter 6](06-ImplementationPatterns.md)). The REST API makes what has been stored available to others.

![REST API: persisted data shared as resources](images/rie-rest-api.svg)

- **What we mean.** EPRs and LIMS adopting the
  [HL7 Europe Health Data API](https://hl7.eu/fhir/health-data-api/1.0.0-ballot/en/) and the European
  Health Data Space (EHDS) data model. Any consumer, such as another EPR, a shared care record, decision
  support or the ROX's [Content Enricher](06-ImplementationPatterns.md#5-message-enrichment-narrative-and-structured-results-in-one-report),
  then reads the data in the same way, whoever the supplier is.
- **The alternative.** Adopting the [US Core](https://hl7.org/fhir/us/core/) APIs and their data model,
  instead of the EU standards. Some EPR suppliers already provide APIs of this kind.
- **Where NW Genomics is.** The NW LIMS don't have a FHIR API. The ROX populates a FHIR Repository from
  their messages, and the FHIR Repository provides the API for them. It follows the EU Health Data and
  Document API. Our FHIR resources, and our HL7 v2 segments, use EU Core and the EU Laboratory Report as
  the basis of our [Core Data Model](07-CoreDataModel.md#the-integration-pattern-why-the-other-patterns-stay-simple).

**Documents are resources too.** Reports shared as documents, such as PDFs and FHIR Documents, use the
same RESTful approach, following [IHE MHD](https://profiles.ihe.net/ITI/MHD/) and the EU Health Document
API. The consumer works in two steps:

![REST API for documents: DocumentReference and the document](images/rie-rest-api-documents.svg)

1. It searches a Document Registry for the patient's `DocumentReference`s (IHE Find Document References
   [ITI-67]). The registry can be national, the National Record Locator (NRL), or regional, such as an
   IHE XDS or MHD shared care record.
2. It follows the attachment URL in the chosen `DocumentReference` and retrieves the document from the
   Document Repository (IHE Retrieve Document [ITI-68]). The same API returns a PDF or a FHIR Document.

So one API covers both structured data and documents, and the consumer doesn't need a different
interface for each kind of report.

[Event Messages](08-EventNotifications.md#10-event-message-notify-dont-send-the-document) build on this pattern: an event says
what has changed, and the REST API is where the receiver reads it. The [GOMS](06-ImplementationPatterns.md#goms-national-order-entry)
and [Single Patient Record (UGR)](06-ImplementationPatterns.md#single-patient-record-ugr) use cases share their orders and reports in the same way.

### 2. API Gateway: one front door for the APIs behind it

An [API Gateway](https://microservices.io/patterns/apigateway.html) is the single entry point for the
APIs behind it. It does the work every API would otherwise repeat, before passing each request to the
API that serves it:

- **Authentication:** who is calling, for example OAuth2, IHE IUA or signed JWT.
- **Rate limiting:** how often each client may call.
- **Access restrictions:** what the caller may see, often with a
  [Message Filter](09-DirectoryServicesAndRouting.md#13-message-filter-only-what-each-recipient-should-receive) applying role-based access.
- **Audit:** a [Wire Tap](06-ImplementationPatterns.md#12-wire-tap-an-audit-record-of-every-exchange) recording each request.

![API Gateway: one front door for the APIs behind it](images/rie-api-gateway.svg)

It is the API counterpart of the
[Messaging Gateway](06-ImplementationPatterns.md#4-messaging-gateway-one-way-to-reach-every-external-api): the Messaging Gateway is
how the ROX reaches other systems' APIs, and the API Gateway is how other systems reach ours. Examples in
this guide are the gateway in front of the [National Imaging Registry](#radiology-national-imaging-registry),
and the NE&Y API Gateway, a FHIR facade that restricts access to the Genomic Archive and Communication
System (GACS). See [Chapter 16: the API gateway](16-SecurityConsiderations.md#the-api-gateway).

### 3. API Composition: one call, many systems, one result

[API Composition](https://microservices.io/patterns/data/api-composition.html) turns one API call into
calls to several systems, and aggregates their results into one result. It is the API form of the
[Scatter-Gather](https://www.enterpriseintegrationpatterns.com/patterns/messaging/BroadcastAggregate.html)
pattern.

![API Composition: one call, many systems, one result](images/rie-api-composition.svg)

The client makes one call and doesn't need to know which systems hold the data. Two examples:

- **The [National Imaging Registry](#radiology-national-imaging-registry):** one query to NIR is
  forwarded to each imaging network, and the results come back as one list.
- **The Yorkshire and Humber Care Record (YHCR, Interweave):** data providers publish `DocumentReference`
  metadata, and a regional FHIR Aggregator answers each query from all of them.

The results are only as complete as the systems that answer: if one is slow or unavailable, the
API either waits, or returns what it has and says so.

## Use cases

### Radiology: National Imaging Registry

NHS England's
[National Imaging Registry (NIR) API](https://digital.nhs.uk/developer/api-catalogue/national-imaging-registry-api)
lets authorised systems view a patient's imaging history, including examinations, diagnostic reports and
imaging studies, for direct care. It is federated: one query to NIR is forwarded to the imaging networks,
and the results come back as one list.

This is the [REST API](#1-rest-api-share-persisted-data-as-resources) pattern applied to imaging. At
present NIR's client interactions are XML based, and we use their REST equivalents. So an
[integration adaptor](09-DirectoryServicesAndRouting.md#integration-adaptor-a-micro-rox) sits in front of NIR. Its API Gateway, like a
[Messaging Gateway](06-ImplementationPatterns.md#4-messaging-gateway-one-way-to-reach-every-external-api), gives clients the EU Health Document and Data APIs over REST. Clients use the same API as for any other
document or data source, and don't need to know how the gateway reaches NIR. Behind the gateway, it calls
NIR's IHE interactions: Cross Gateway Query [ITI-38], Cross Gateway Retrieve [ITI-39] and Cross Gateway
Retrieve Imaging Document Set [RAD-75].

In the same adaptor, a [Wire Tap](06-ImplementationPatterns.md#12-wire-tap-an-audit-record-of-every-exchange) records each query in the Audit Record
Repository, so we can say who looked at which patient's imaging. NIR audits the same queries on its
own side.

![National Imaging Registry behind an API Gateway](images/rie-uc-nir.svg)

### Radiology consumer: imaging and genomic reports together

A radiology system, such as Sectra PACS, can show a patient's genomic reports alongside their imaging,
using IHE document sharing on both sides:

- **Radiology reports and images** come from NIR, through the IHE interactions it already supports:
  Cross Gateway Query [ITI-38] and Cross Gateway Retrieve [ITI-39] for reports, and Cross Gateway
  Retrieve Imaging Document Set [RAD-75] for images.
- **Genomic reports** come from the ROX, through its IHE MHD API, the EU Health Document API: Find
  Document References [ITI-67] and Retrieve Document [ITI-68]. The reports are held in the FHIR
  Repository (see [REST API](#1-rest-api-share-persisted-data-as-resources)).
  A [Wire Tap](06-ImplementationPatterns.md#12-wire-tap-an-audit-record-of-every-exchange) records each access as an IHE BALP
  `AuditEvent` in the Audit Record Repository, so we can say who looked at which patient's genomic
  report.

![A radiology consumer retrieving imaging and genomic reports](images/rie-uc-radiology-consumer.svg)

Both are standard IHE document sharing profiles, so the radiology supplier needs no new kind of
interface: it finds and retrieves documents in the same way, whichever service holds them.

## Summary

| Need | How the ROX meets it |
|---|---|
| Share stored orders, reports and results with any system | REST API: the HL7 Europe Health Data API and the EHDS model (or US Core); for the NW LIMS, provided by the FHIR Repository |
| One secure front door for many APIs | API Gateway: authentication, rate limiting, role-based access (Message Filter) and audit (Wire Tap) |
| One query across many systems | API Composition, for example NIR across the imaging networks |

## Worked examples

Notebooks that work through this chapter's ideas, shown with their saved outputs:

- [Notebook 01: FHIR search basics: querying a FHIR repository](notebooks/01-fhir-search-basics.ipynb)
- [Notebook 16: PractitionerRole: one resource built in five stacks](notebooks/16-practitionerrole-across-languages.ipynb)

## Further reading

- [Chapter 6: Health Enterprise Integration Patterns](06-ImplementationPatterns.md): the messaging patterns for workflow
- [Chapter 13: Regional Shared Care Records and the Single Patient Record](13-SharedCareRecordsAndSPR.md)
- [Chapter 14: A Genomic Clinical Repository](14-GenomicClinicalRepository.md): the FHIR Repository behind the REST API
- [Chapter 16: Security Considerations](16-SecurityConsiderations.md): authentication and authorisation for APIs
- [HL7 Europe Health Data API](https://hl7.eu/fhir/health-data-api/1.0.0-ballot/en/) and [IHE MHD](https://profiles.ihe.net/ITI/MHD/)

*Diagrams are generated by `rie-pitch/generate.py`.*
